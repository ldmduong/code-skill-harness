from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from context_pack import context_pack
from harness_cli import main, render_handoff, sync_handoff
from review_gate import project_context


class ReviewPreflightTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        self.command = [sys.executable, "-B", script, "review-preflight", "--workspace", self.root]

    def test_snapshot_runs_checks_and_rejects_a_changed_candidate(self):
        candidate = self.root / "candidate.py"
        candidate.write_bytes(b"VALUE = 1\n")
        manifest = self.root / "manifest.json"
        raw = json.dumps({"workspace": str(self.root), "files": [{
            "path": "candidate.py", "before": {"kind": "absent"},
            "after": {"kind": "file", "sha256": sha256(candidate.read_bytes()).hexdigest()},
        }]}).encode()
        manifest.write_bytes(raw)
        command = [*self.command, "--snapshot-manifest", manifest, "--snapshot-id", f"sha256:{sha256(raw).hexdigest()}"]
        result = subprocess.run([*command, "--check", "pytest", 'python -c "print(5)"',
                                 "--check", "coverage", 'python -c "raise SystemExit(2)"'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertEqual(report["file_count"], 1)
        self.assertEqual([(check["kind"], check["exit_code"]) for check in report["checks"]],
                         [("pytest", 0), ("coverage", 2)])
        self.assertEqual(report["checks"][0]["command"], 'python -c "print(5)"')

        mutated = subprocess.run([*command, "--check", "lint",
                                  """python -c "from pathlib import Path; Path('candidate.py').write_text('changed')" """],
                                 capture_output=True, text=True)
        self.assertEqual(mutated.returncode, 1)
        self.assertIn("Snapshot state changed", mutated.stderr)

    def test_clean_commit_range_counts_changed_paths(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], text=True).strip()

        git("init", "--template=")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.org")
        git("commit", "--allow-empty", "-m", "base")
        base = git("rev-parse", "HEAD")
        (self.root / "source.py").write_text("pass\n", encoding="utf-8")
        git("add", "source.py")
        git("commit", "-m", "candidate")
        commit_range = f"{base}..{git('rev-parse', 'HEAD')}"
        template_dir = Path(".agents/skills/implement-task/templates")
        for directory in (template_dir, Path(".skill-harness") / template_dir):
            template = self.root / directory / "memory.md"
            template.parent.mkdir(parents=True)
            template.write_text("# Project Memory\n", encoding="utf-8")

        pack = context_pack(self.root / "projects" / "example", self.root, [], profile="lite")
        self.assertIn("Git status: clean", pack)
        result = subprocess.run([*self.command, "--commit-range", commit_range],
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout), {"candidate": commit_range, "file_count": 1, "checks": []})

        for path in ("templates/memory.md", ".skill-harness/projects/example/memory.md"):
            with self.subTest(path=path):
                record = self.root / path
                record.parent.mkdir(parents=True)
                record.write_text("# Project Memory\n", encoding="utf-8")
                blocked = subprocess.run([*self.command, "--commit-range", commit_range],
                                         capture_output=True, text=True)
                self.assertEqual(blocked.returncode, 1)
                self.assertIn("clean checkout", blocked.stderr)
                record.unlink()

        template_path = (template_dir / "memory.md").as_posix()
        git("add", template_path)
        blocked = subprocess.run([*self.command, "--commit-range", commit_range], capture_output=True, text=True)
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("clean checkout", blocked.stderr)
        git("restore", "--staged", "--", template_path)

        git("update-index", "--assume-unchanged", "source.py")
        source = self.root / "source.py"
        source.write_text("changed = True\n", encoding="utf-8")
        blocked = subprocess.run([*self.command, "--commit-range", commit_range], capture_output=True, text=True)
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("assume-unchanged", blocked.stderr)

        manifest = self.root / "manifest.json"
        raw = json.dumps({"workspace": str(self.root), "files": [{
            "path": "source.py",
            "before": {"kind": "symlink", "revision": commit_range.split("..")[1], "target": "pass\n"},
            "after": {"kind": "file", "sha256": sha256(source.read_bytes()).hexdigest()},
        }]}).encode()
        manifest.write_bytes(raw)
        blocked = subprocess.run(
            [*self.command, "--snapshot-manifest", manifest, "--snapshot-id", f"sha256:{sha256(raw).hexdigest()}"],
            capture_output=True, text=True,
        )
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("baseline file kind changed", blocked.stderr)
        absent = raw.replace(b'"symlink"', b'"absent"')
        manifest.write_bytes(absent)
        blocked = subprocess.run(
            [*self.command, "--snapshot-manifest", manifest, "--snapshot-id", f"sha256:{sha256(absent).hexdigest()}"],
            capture_output=True, text=True,
        )
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("baseline path exists in the supplied revision", blocked.stderr)


class SourceInspectionTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()
        script = Path(__file__).resolve().parents[1] / "scripts/harness_cli.py"
        self.command = [sys.executable, "-B", script, "inspect", "--workspace", str(self.workspace)]

    def test_find_caps_discovery_and_preserves_git_errors(self):
        def find(*args):
            return subprocess.run([*self.command, "--find", *args], capture_output=True, text=True)

        self.assertNotEqual(find("target").returncode, 0)
        subprocess.run(["git", "init", "--quiet", "--template="], cwd=self.workspace, check=True)
        folder = self.workspace / "module"
        folder.mkdir()
        for index in range(112):
            (folder / (str(index) + "x" * 82)).write_text("literal[*]needle", encoding="utf-8")
        subprocess.run(["git", "add", "--", "module"], cwd=self.workspace, check=True)
        (self.workspace / "untracked").write_text("untracked-only", encoding="utf-8")
        untracked = find("untracked-only")
        self.assertEqual(untracked.returncode, 0)
        self.assertIn("No matching tracked files", untracked.stdout)
        for query in ("literal[*]needle\nabsent", "literal[*]needle\r\n"):
            rejected = find(query)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("single-line", rejected.stderr)
            self.assertEqual(rejected.stdout, "")
        result = find("literal[*]needle", "module")
        self.assertEqual(result.returncode, 0)
        self.assertLessEqual(len(result.stdout), 4000)
        self.assertIn("[Output truncated.", result.stdout)
        self.assertIn("module/", result.stdout)
        single = next(folder.iterdir()).relative_to(self.workspace).as_posix()
        self.assertEqual(find("literal[*]needle", single).stdout.strip(), single)
        located = subprocess.run([*self.command, "--locate", "literal[*]needle", "module"],
                                 capture_output=True, text=True, check=True).stdout
        self.assertLessEqual(len(located), 2000)
        self.assertIn(":1:literal[*]needle", located)
        self.assertIn("[Output truncated.", located)
        (self.workspace / single).write_text("a    b", encoding="utf-8")
        self.assertEqual(find("    ", single).stdout.strip(), single)
        self.assertIn("No matching tracked files", find("missing").stdout)
        self.assertNotEqual(find("needle", "../outside").returncode, 0)

    def test_literal_matches_have_numbered_context_and_respect_ranges(self):
        help_text = subprocess.run([*self.command, "--help"], capture_output=True, text=True, check=True).stdout
        self.assertIn("--find", help_text)
        self.assertIn("--range", help_text)
        for legacy in ("--locate", "--pattern", "--start", "--end", "--workspace"):
            self.assertNotIn(legacy, help_text)
        (self.workspace / "source.py").write_text(
            "before\none\ndef target():\n    return 1\nafter\nlast\n", encoding="utf-8",
        )
        result = subprocess.run([*self.command, "source.py", "--pattern", "target()"],
                                capture_output=True, text=True, check=True)
        self.assertIn("source.py:3: def target():", result.stdout)
        self.assertIn("source.py:5: after", result.stdout)
        self.assertNotIn("last", result.stdout)
        bounded = subprocess.run([*self.command, "source.py", "--start", "3", "--end", "4"],
                                 capture_output=True, text=True, check=True)
        self.assertEqual(bounded.stdout.splitlines(), ["source.py:3: def target():", "source.py:4:     return 1"])
        missing = subprocess.run([*self.command, "source.py", "--pattern", "absent"],
                                 capture_output=True, text=True, check=True)
        self.assertIn("No matching lines", missing.stdout)

    def test_shared_budget_caps_unicode_and_single_long_lines(self):
        (self.workspace / "first.py").write_text("repeat = 'é'\n" * 2000, encoding="utf-8")
        (self.workspace / "second.py").write_text("x" * 30000, encoding="utf-8")
        for files in (("first.py", "second.py"), ("second.py",)):
            with self.subTest(files=files):
                result = subprocess.run([*self.command, *files], capture_output=True, text=True, check=True)
                self.assertLessEqual(len(result.stdout), 4000)
                self.assertIn("[Output truncated.", result.stdout)

    def test_file_specific_ranges_share_one_output_budget(self):
        (self.workspace / "first.py").write_text("a\nb\nc\nd\n", encoding="utf-8")
        (self.workspace / "second.py").write_text("x\ny\nz\n", encoding="utf-8")
        command = [*self.command, "--range", "first.py", "2", "3",
                   "--range", "second.py", "1", "2"]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.splitlines(), ["first.py:2: b", "first.py:3: c",
                                                     "second.py:1: x", "second.py:2: y"])
        mixed = subprocess.run([*self.command, "first.py", "second.py", "--range", "first.py", "2", "3",
                                "--range", "second.py", "1", "2"],
                               capture_output=True, text=True, check=True)
        self.assertEqual(mixed.stdout, result.stdout)
        shorthand = subprocess.run([*self.command, "first.py", "--range", "2", "3",
                                    "--range", "second.py", "1", "2"],
                                   capture_output=True, text=True, check=True)
        self.assertEqual(shorthand.stdout, result.stdout)
        for name in ("first.py", "second.py"):
            (self.workspace / name).write_text("long_line = 'abcdef'\n" * 1000, encoding="utf-8")
        capped = subprocess.run([*self.command, "--range", "first.py", "1", "45",
                                 "--range", "second.py", "1", "300"],
                                capture_output=True, text=True, check=True)
        self.assertLessEqual(len(capped.stdout), 4000)
        self.assertIn("second.py:1:", capped.stdout)
        self.assertIn("[Output truncated.", capped.stdout)

    def test_rejects_unsafe_paths_and_invalid_ranges(self):
        (self.workspace / "source.py").write_text("value = 1\n", encoding="utf-8")
        (self.workspace / ".env").write_text("PRIVATE=value\n", encoding="utf-8")
        (self.workspace / "binary.py").write_bytes(b"a\0b")
        for flags in (("../source.py",), (str(self.workspace / "source.py"),), (".env",),
                      ("binary.py",), ("source.py", "--start", "0"),
                      ("source.py", "--start", "4", "--end", "2"),
                      ("source.py", "--pattern", ""), (),
                      ("--range", "source.py", "x", "3"),
                      ("--range", "source.py", "3", "2"),
                      ("--range", "../source.py", "1", "2")):
            with self.subTest(flags=flags):
                result = subprocess.run([*self.command, *flags], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
        link = self.workspace / "linked.py"
        try:
            link.symlink_to(self.workspace / "source.py")
        except OSError:
            return
        result = subprocess.run([*self.command, "linked.py"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")


class ReviewGateTests(unittest.TestCase):
    def test_auto_start_returns_context_only_when_tracked(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project = root / "projects/example"
            project.mkdir(parents=True)
            (project / "handoff.md").write_bytes(
                render_handoff("TASK-1", "in_progress", "Started.", "src/app.py", "Run focused checks.")
            )
            command = [sys.executable, "-B", script, f"--runtime-root={root}", "gate", "src/app.py",
                       "--kind", "bug", "--self-check", "--project", "example", "--auto-start"]
            untracked = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertNotIn("startup", json.loads(untracked.stdout))
            tracked = subprocess.run([*command, "--task", "TASK-1"], capture_output=True, text=True, check=True)
            data = json.loads(tracked.stdout)
            self.assertEqual(Path(data["startup"]["handoff_path"]), project / "handoff.md")
            self.assertEqual(data["startup"]["handoff"]["Next"], "Run focused checks.")
            self.assertEqual(data["memory_context"], "")
            full = subprocess.run([*command, "--task", "TASK-1", "--require-review"],
                                  capture_output=True, text=True, check=True)
            startup = json.loads(full.stdout)["startup"]
            self.assertIn("Use review for final required checks", startup["checklist"][0])
            instructions = startup["checklist"][1]
            self.assertIn(str(root / "scripts/harness_cli.py"), instructions)
            self.assertIn("--project example --task TASK-1", instructions)
            self.assertIn("finish example", instructions)
            self.assertIn("Poll a running command", instructions)
            self.assertLess(len(full.stdout), 2000)

    def test_bug_aliases_preserve_logic_review_requirements(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "review_gate.py"
        for flags, expected in (
            (["--require-review"], "review"),
            (["--self-check"], "lightweight"),
            (["--self-check", "--kind", "schema"], "review"),
        ):
            with self.subTest(flags=flags):
                outcomes = []
                for kind in ("logic", "bug", "bugfix", "bug/logic"):
                    result = subprocess.run(
                        [sys.executable, "-B", script, "--profile", "lite", "--kind", kind, "src/app.py", *flags],
                        capture_output=True, text=True, check=True,
                    )
                    outcomes.append(json.loads(result.stdout))
                for outcome in outcomes[1:]:
                    self.assertEqual(outcomes[0], outcome)
                self.assertEqual(outcomes[0]["decision"], expected)

    def test_missing_self_check_requests_evidence_without_loading_records(self):
        script = Path(__file__).resolve().parents[1] / "scripts/harness_cli.py"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project = root / "projects/example"
            project.mkdir(parents=True)
            (project / "memory.md").write_bytes(b"\xff")
            command = [sys.executable, "-B", script, f"--runtime-root={root}", "gate", "src/app.py",
                       "--profile", "lite", "--project", "example", "--kind", "bug", "--auto-start"]
            pending = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(pending.returncode, 2, pending.stderr)
            result = json.loads(pending.stdout)
            self.assertEqual(result["decision"], "needs_self_check")
            self.assertFalse(result["track_records"])
            self.assertFalse(result["memory_checked"])
            self.assertNotIn("startup", result)
            (project / "memory.md").unlink()
            checked = subprocess.run([*command, "--self-check"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(checked.stdout)["decision"], "lightweight")
            required = subprocess.run([*command, "--require-review"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(required.stdout)["decision"], "review")

    def test_missing_kind_requests_classification_before_reading_records(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project = root / "projects/example"
            project.mkdir(parents=True)
            memory = project / "memory.md"
            memory.write_bytes(b"\xff")
            gate = [sys.executable, "-B", script, f"--runtime-root={root}", "gate"]
            result = subprocess.run(
                [*gate, "src/app.py", "--project", "example", "--auto-start", "--self-check"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["decision"], "needs_kind")
            self.assertFalse(data["memory_checked"])
            self.assertFalse(data["track_records"])
            self.assertNotIn("startup", data)
            self.assertEqual(list(project.iterdir()), [memory])
            for paths, flags in (([], []), (["src/app.py"], ["--require-review"]),
                                 (["src/app.py"], ["--profile", "full"]),
                                 ([f"src/{index}.py" for index in range(21)], [])):
                with self.subTest(paths=paths, flags=flags):
                    formal = subprocess.run([*gate, *paths, *flags], capture_output=True, text=True, check=True)
                    self.assertEqual(json.loads(formal.stdout)["decision"], "review")

    def test_first_memory_lookup_falls_back_to_entry_scope(self):
        with TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "memory.md").write_text(
                "# Project Memory\n\n"
                "## Pitfall | Warehouse delivery queue redelivers messages\n"
                "- Takeaway: Repeated deliveries must be a no-op.\n"
                "- **Applies when:** Editing inventory.py.\n\n"
                "## Pitfall | Obsolete guidance [superseded]\n"
                "- Applies when: Editing inventory.py.\n"
                "- Takeaway: Obsolete advice.\n\n"
                "## Discovery | Pricing policy\n"
                "- Takeaway: Inventory depends on upstream pricing.\n"
                "- Applies when: Editing pricing.py.\n",
                encoding="utf-8",
            )
            tracking, gate_memory = project_context(project, {PurePosixPath("src/inventory.py")}, [], False, "")
            pack = context_pack(project, None, ["inventory.py"], profile="lite")
        self.assertEqual(tracking, [])
        for output in (gate_memory, pack):
            self.assertIn("Repeated deliveries must be a no-op.", output)
            self.assertNotIn("Obsolete advice", output)
            self.assertNotIn("Pricing policy", output)

    def test_memory_requires_a_module_path_or_specific_identifier(self):
        with TemporaryDirectory() as directory:
            project = Path(directory).resolve() / "sympy-array"
            project.mkdir()
            (project / "memory.md").write_text(
                "# Project Memory\n\n"
                "## Discovery | SymPy array dimensions\n"
                "- Takeaway: Rank equals the number of extents.\n"
                "- Applies when: Editing dimensions in SymPy arrays.\n"
                "- Evidence: `sympy/tensor/array/ndim_array.py`, `_scan_iterable_shape`, `Array.shape`, and "
                "`sympy/tensor/array/__init__.py`.\n",
                encoding="utf-8",
            )
            for query, expected in (
                ("sympy/printing/pretty/pretty.py", False),
                ("sympy/tensor/other/array/tool.py", False),
                ("sympy/printing/pretty/__init__.py", False),
                ("SymPy array dimensions", False),
                ("sympy/tensor/array/expressions/tool.py", True),
                ("ndim_array.py", True),
                ("_scan_iterable_shape", True),
                ("Array.shape", True),
            ):
                with self.subTest(query=query):
                    _, gate_memory = project_context(project, set(), [query], False, "")
                    pack = context_pack(project, None, [query], profile="lite")
                    for output in (gate_memory, pack):
                        self.assertEqual("Rank equals the number of extents." in output, expected)
            _, from_paths = project_context(
                project, {PurePosixPath("sympy/printing/pretty/pretty.py")}, [], False, "",
            )
            self.assertEqual(from_paths, "")

    def test_gate_reports_tracking_and_memory_status_without_project(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        for count, tracking, limit in ((1, False, 8), (8, False, 8), (9, True, 20), (19, True, 20), (20, True, 20)):
            with self.subTest(count=count):
                paths = [f"docs/page{index}.md" for index in range(count)]
                result = subprocess.run(
                    [sys.executable, "-B", script, "gate", *paths, "--profile", "lite", "--kind", "docs"],
                    capture_output=True, text=True, check=True,
                )
                gate = json.loads(result.stdout)
                self.assertEqual(gate["decision"], "lightweight")
                self.assertEqual(gate["workflow"], "lite")
                self.assertEqual(gate["reuse_policy"], f"VALID_DO_NOT_RERUN_UNLESS_FILES_GT_{limit}_OR_NEW_MODULE")
                self.assertIs(gate["track_records"], tracking)
                self.assertFalse(gate["memory_checked"])
                self.assertEqual(gate["memory_context"], "")

    def test_verified_changes_without_trusted_classification_require_review(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        paths = [f"src/file {index}.py" for index in range(21)]
        result = subprocess.run(
            [sys.executable, "-B", script, "review-gate", "example", "--verified"],
            input=json.dumps(paths), capture_output=True, text=True, check=True,
        )
        gate = json.loads(result.stdout)
        self.assertEqual(gate["decision"], "review")
        self.assertNotIn("reuse_policy", gate)
        self.assertEqual(gate["file_count"], 21)
        self.assertIn("multiple_files", gate["reasons"])

    def test_runtime_gate_is_hidden_and_explains_invalid_input(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        command = [sys.executable, "-B", script]
        help_result = subprocess.run([*command, "--help"], capture_output=True, text=True, check=True)
        self.assertNotIn("review-gate", help_result.stdout)
        self.assertIn("Route a task by paths", help_result.stdout)
        for payload in ("", "not JSON", '{"path": "src/app.py"}'):
            with self.subTest(payload=payload):
                result = subprocess.run(
                    [*command, "review-gate", "example", "--verified"],
                    input=payload, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertIn("JSON array of candidate file paths on stdin", result.stderr)
                self.assertIn("scripts/harness_cli.py gate <paths>", result.stderr)

    def test_registered_runtime_uses_the_installed_project_profile(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "profile").write_text("full\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-B", script, f"--runtime-root={root}", "review-gate", "example"],
                input='["src/app.py"]', capture_output=True, text=True, check=True,
            )
        self.assertIn("formal_review_required", json.loads(result.stdout)["reasons"])


class RollingHandoffTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name) / "project"
        self.handoff = self.project / "handoff.md"

    def test_handoff_updates_only_supplied_fields_and_skips_identical_writes(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        root = self.project.parent.resolve()
        handoff = root / "projects" / "example" / "handoff.md"
        base = [sys.executable, "-B", script, f"--runtime-root={root}", "handoff", "example"]
        task = [*base, "--task", "TASK-1"]
        subprocess.run([
            *task, "--goal", "Restore load behavior.", "--constraints", "Keep the schema.",
            "--state", "blocked", "--files", "src/app.py:load", "--target", "tests/test_app.py:test_load",
            "--status", "Test environment unavailable.", "--next", "Restore the test environment.",
        ], capture_output=True, text=True, check=True)

        update = [*task, "--status", "pytest tests/test_app.py -> 1", "--next", "Inspect the assertion."]
        subprocess.run(update, capture_output=True, text=True, check=True)
        saved = handoff.read_bytes()
        for value in (b"Restore load behavior.", b"Keep the schema.", b"State: blocked", b"src/app.py:load",
                      b"tests/test_app.py:test_load", b"pytest tests/test_app.py -> 1", b"Inspect the assertion."):
            self.assertIn(value, saved)
        self.assertNotIn(b"Test environment unavailable.", saved)

        os.utime(handoff, (1_600_000_000, 1_600_000_000))
        modified = handoff.stat().st_mtime_ns
        subprocess.run(update, capture_output=True, text=True, check=True)
        self.assertEqual(handoff.stat().st_mtime_ns, modified)
        subprocess.run([
            *base[:4], "finish", "example", "--records-only", "--require-handoff", "--handoff", saved.decode("utf-8"),
        ], capture_output=True, text=True, check=True)
        self.assertEqual(handoff.stat().st_mtime_ns, modified)
        result = subprocess.run([*base, "--task", "TASK-2", "--next", "Run new checks."],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("A new handoff task needs", result.stderr)
        self.assertEqual(handoff.read_bytes(), saved)

    def test_structured_handoff_survives_sync_and_summary(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        root = self.project.parent.resolve()
        project = root / "projects" / "example"
        base = [sys.executable, "-B", script, f"--runtime-root={root}"]
        roll = [
            *base, "handoff", "example", "--task", "TASK-1", "--files", "src/app.py:load",
            "--note", "pytest tests/test_app.py -> 1", "--target", "tests/test_app.py:test_load",
            "--next", "Reproduce the load failure.",
        ]
        subprocess.run([
            *roll, "--goal", "Restore load behavior.", "--constraints", "Keep the schema.",
            "--dead-end", "Retried the write -> duplicate rows.",
            "--hypothesis", "The loader may skip initialization.",
        ], capture_output=True, text=True, check=True)
        handoff = project / "handoff.md"
        before = handoff.read_bytes()
        rejected = subprocess.run([*roll, "--goal", "Change unrelated behavior."], capture_output=True, text=True)
        self.assertEqual(rejected.returncode, 1)
        self.assertIn("Keep the same goal", rejected.stderr)
        self.assertEqual(handoff.read_bytes(), before)

        sync_handoff(project, "TASK-1", "tests/test_app.py:test_load", None)
        subprocess.run([
            *base, "finish", "example", "--records-only", "--require-handoff", "--summary", "Regression added.",
        ], capture_output=True, text=True, check=True)
        updated = handoff.read_text(encoding="utf-8")
        for value in ("Restore load behavior.", "Keep the schema.", "pytest tests/test_app.py -> 1",
                      "[X] Retried the write", "may skip initialization", "Regression added.",
                      "src/app.py:load | tests/test_app.py:test_load"):
            self.assertIn(value, updated)
        pack = context_pack(project, None, [], handoff_task="TASK-1", profile="lite")
        self.assertIn("Next: tests/test_app.py:test_load", pack)
        self.assertNotIn("may skip initialization", pack)

    def test_lite_handoff_accepts_1400_characters_and_preserves_previous_on_failure(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        root = self.project.parent.resolve()
        handoff = root / "projects" / "example" / "handoff.md"
        base = [sys.executable, "-B", script, f"--runtime-root={root}"]
        command = [*base, "handoff", "example", "--task", "Run 1", "--files", "src/app.py",
                   "--next", "Run the focused checks."]
        overhead = len(render_handoff("Run 1", "in_progress", "x", "src/app.py", "Run the focused checks.").decode()) - 1
        note = "Đã xác minh. " + "ế" * (1400 - overhead - len("Đã xác minh. "))
        subprocess.run([*command, "--note", note], capture_output=True, text=True, check=True)
        saved = handoff.read_bytes()
        self.assertEqual(len(saved.decode()), 1400)
        self.assertGreater(len(saved), 1400)
        paused = [*base, "finish", "example", "--records-only", "--require-handoff"]
        subprocess.run(paused, capture_output=True, text=True, check=True)
        result = subprocess.run([*command, "--note", note + "ế"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("maximum of 1400", result.stderr)
        self.assertEqual(handoff.read_bytes(), saved)

    def test_full_handoff_enforces_the_character_boundary(self):
        details = {"goal": "Restore load behavior.", "target": "tests/test_app.py:test_load"}

        def render(note):
            return render_handoff("TASK-1", "in_progress", note, "src/app.py:load", "Rerun the check.",
                                  full=True, details=details)

        note = "ế" * (2000 - len(render("x").decode("utf-8")) + 1)
        saved = render(note)
        self.assertEqual(len(saved.decode("utf-8")), 2000)
        self.assertGreater(len(saved), 2000)
        with self.assertRaisesRegex(ValueError, "maximum of 2000"):
            render(note + "ế")

    def test_sync_preserves_notes_and_refuses_to_overwrite_another_run(self):
        sync_handoff(self.project, "Run 1", None, "completed")
        self.assertFalse(self.project.exists())
        sync_handoff(self.project, "Run 1", "src/lock.py", None)
        self.handoff.write_bytes(render_handoff(
            "Run 1", "in_progress", "Fixed lock order.", "src/lock.py", "Run the concurrency test.",
        ))
        sync_handoff(self.project, "Run 1", "tests/test_lock.py", None)
        sync_handoff(self.project, "Run 1", "tests/test_lock.py", None)
        sync_handoff(self.project, "Run 1", None, "tests_failed")
        saved = self.handoff.read_bytes()
        self.assertIn(b"src/lock.py | tests/test_lock.py\n", saved)
        self.assertIn(b"Run the concurrency test.", saved)
        with self.assertRaisesRegex(ValueError, "different task"):
            sync_handoff(self.project, "Run 2", "other.py", None)
        with self.assertRaisesRegex(ValueError, "maximum of 1400"):
            sync_handoff(self.project, "Run 1", "ạ" * 1400 + ".py", None)
        self.assertEqual(self.handoff.read_bytes(), saved)

        memory = self.project / "memory.md"
        lesson = (b"# Project Memory\n\n## Pitfall | Lock acquisition\n- Takeaway: Sort keys before acquiring locks.\n"
                  b"- Applies when: Editing src/lock.py.\n")
        memory.write_bytes(lesson)
        matched = context_pack(self.project, self.project, [], handoff_task="Run 1", profile="lite")
        unrelated = context_pack(self.project, self.project, ["src/lock.py"], handoff_task="Run 2", profile="lite")
        self.assertIn("Run the concurrency test.", matched)
        self.assertNotIn("Run the concurrency test.", unrelated)
        self.assertIn("Sort keys before acquiring locks.", unrelated)
        sync_handoff(self.project, "Run 1", None, "verified")
        self.assertIn(b"State: done", self.handoff.read_bytes())
        self.assertIn(b"Fixed lock order.", self.handoff.read_bytes())
        self.assertEqual(memory.read_bytes(), lesson)
        self.assertFalse((self.project / "code-review.md").exists())


class FullCloseoutTests(unittest.TestCase):
    def test_review_replaces_history_and_archives_previous_record(self):
        from review_task import record_verdict
        with TemporaryDirectory() as directory:
            root = Path(directory)
            review = ('# Code review\n\n## Active findings\n\n#### CR-001 · High · open\n'
                      '- **Task:** TASK-1\n- **File:** app.py:1\n- **Issue:** Empty input fails.\n'
                      '## Review rounds\n\n### Review TASK-1 · Round 1 · 2026-12-07\n')
            original = review.encode()
            (root / 'code-review.md').write_bytes(original)
            trace = root / 'trace.jsonl'
            trace.write_text('{}')
            (root / 'verdict.json').write_text('{}')
            result = dict(task='TASK-1', round=2, candidate='snapshot', verdict='APPROVED',
                          summary='Fixed.', findings=[], verified_findings=['CR-001'])
            record_verdict(root, original, review, 'TASK-1', 2, result, root / 'manifest.json',
                           'snapshot', ['app.py'], [], trace)
            current = (root / 'code-review.md').read_text()
            self.assertNotIn('Round 1', current)
            self.assertNotIn('#### CR-001', current)
            self.assertIn('Round 2', current)
            self.assertEqual((root / 'previous-review.md').read_bytes(), original)
            self.assertTrue(list(root.glob('*-review.md')))

    def test_automated_review_checks_candidate_and_transcript_before_closeout(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            workspace = root / "workspace"
            workspace.mkdir()
            for arguments in (("init", "--template="), ("config", "user.name", "Test"),
                              ("config", "user.email", "test@example.org"), ("config", "core.autocrlf", "true")):
                subprocess.run(["git", "-C", workspace, *arguments], check=True, capture_output=True)
            app = workspace / "app.py"
            app.write_bytes(b"value = 1\n")
            subprocess.run(["git", "-C", workspace, "add", "app.py"], check=True, capture_output=True)
            subprocess.run(["git", "-C", workspace, "commit", "-m", "Base"], check=True, capture_output=True)
            app.write_bytes(b"value = 2\r\n")
            (workspace / "test_app.py").write_bytes(b"from app import value\nassert value == 2\n")
            skill = root / ".agents/skills/workflow-review/assets/review-checklist.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("# Test review instructions\n", encoding="utf-8")
            cli = [sys.executable, "-B", Path(__file__).resolve().parents[1] / "scripts/harness_cli.py",
                   f"--runtime-root={root}"]
            review_args = ["review", "--workspace", str(workspace), "--project", "example", "--task", "TASK-1",
                           "--path", "app.py", "--path", "test_app.py", "--request", "Set the value to 2."]

            with patch("sys.argv", [str(cli[2]), *cli[3:], *review_args, "--check", "test", 'python -c "raise SystemExit(1)"']), \
                    patch("review_task.request_review") as reviewer, redirect_stdout(StringIO()) as output:
                self.assertEqual(main(), 1)
                reviewer.assert_not_called()
                self.assertEqual(json.loads(output.getvalue())["status"], "checks_failed")

            def reviewer_stub(target, bundle, prompt):
                self.assertEqual(target, workspace)
                self.assertIn("# Test review instructions", prompt)
                self.assertIn("Line endings changed from LF to CRLF", prompt)
                self.assertIn("+value = 2", prompt)
                self.assertIn("+assert value == 2", prompt)
                duplicate = subprocess.run(
                    [*cli, *review_args, "--check", "test", 'python -c "raise SystemExit(1)"'],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(duplicate.returncode, 1)
                busy = json.loads(duplicate.stdout)
                self.assertEqual(busy["status"], "review_locked")
                self.assertIn("Poll the original", busy["next"])
                self.assertFalse(duplicate.stderr)
                trace = bundle / "records/reviewer-trace.jsonl"
                trace.parent.mkdir()
                trace.write_text('{"type":"turn.completed"}\n', encoding="utf-8")
                snapshot = "sha256:" + sha256((bundle / "manifest.json").read_bytes()).hexdigest()
                result = {"task": "TASK-1", "round": 1, "candidate": snapshot, "verdict": "APPROVED",
                          "summary": "The change matches the request.", "findings": [], "verified_findings": []}
                (bundle / "verdict.json").write_bytes(json.dumps(result).encode())
                return result, trace

            with patch("sys.argv", [str(cli[2]), *cli[3:], *review_args, "--check", "test", "python test_app.py"]), \
                    patch("review_task.request_review", side_effect=reviewer_stub), redirect_stdout(StringIO()) as output:
                self.assertEqual(main(), 0)
                result = json.loads(output.getvalue())
            self.assertEqual(result["verdict"], "APPROVED")
            handoff = root / "projects/example/handoff.md"
            self.assertIn(b"State: in_review", handoff.read_bytes())
            finish = [*cli, "finish", "example"]
            trace = Path(result["transcript"])
            retry = [*cli, *review_args, "--check", "test", "python test_app.py"]
            bundles = list(trace.parents[2].glob("round-*"))
            replay = subprocess.run(retry, capture_output=True, text=True, check=True, timeout=10)
            self.assertEqual(json.loads(replay.stdout), result)
            self.assertEqual(list(trace.parents[2].glob("round-*")), bundles)
            different = subprocess.run([*retry, "--check", "test", 'python -c "raise SystemExit(1)"'],
                                       capture_output=True, text=True, timeout=10)
            self.assertEqual(different.returncode, 1)
            self.assertEqual(json.loads(different.stdout)["status"], "checks_failed")
            previous = trace.read_bytes()
            trace.unlink()
            replay = subprocess.run(retry, capture_output=True, text=True, timeout=10)
            self.assertEqual(replay.returncode, 1)
            self.assertIn("Reviewer transcript", replay.stderr)
            blocked = subprocess.run(finish, capture_output=True, text=True)
            self.assertEqual(blocked.returncode, 1)
            self.assertIn("Reviewer transcript", blocked.stderr)
            trace.write_bytes(previous)

            app.write_bytes(b"value = 3\n")
            blocked = subprocess.run(finish, capture_output=True, text=True)
            self.assertEqual(blocked.returncode, 1)
            self.assertIn("Snapshot state changed", blocked.stderr)
            app.write_bytes(b"value = 2\r\n")

            subprocess.run(finish, capture_output=True, text=True, check=True)
            self.assertIn(b"State: done", handoff.read_bytes())
            replay = subprocess.run(retry, capture_output=True, text=True, check=True, timeout=10)
            self.assertEqual(json.loads(replay.stdout), result)

    def test_full_requires_current_approval_and_allows_pause(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name).resolve()
        (root / "profile").write_text("full\n", encoding="utf-8")
        project = root / "projects" / "example"
        sync_handoff(project, "TASK-1", "src/app.py", None)
        handoff = project / "handoff.md"
        saved = handoff.read_bytes()
        base = [sys.executable, "-B", script, f"--runtime-root={root}"]
        finish = [*base, "finish", "example", "--mode", "lite", "--profile", "lite",
                  "--records-only", "--summary", "Checks passed."]
        blocked = subprocess.run(finish, capture_output=True, text=True)
        self.assertEqual(blocked.returncode, 1)
        self.assertIn("Full closeout requires a review record", blocked.stderr)
        self.assertEqual(handoff.read_bytes(), saved)

        sync = subprocess.run([*base, "sync-handoff", "example", "--task", "TASK-1", "--result", "verified"],
                              capture_output=True, text=True)
        self.assertEqual(sync.returncode, 1)
        self.assertEqual(handoff.read_bytes(), saved)
        subprocess.run([*finish, "--require-handoff"], capture_output=True, text=True, check=True)
        self.assertNotIn(b"State: done", handoff.read_bytes())

        approved = ("# Code Review\n\n## Active findings\n\n## Review rounds\n"
                    "### Review TASK-1 · Round 1 · 2026-12-03\n"
                    f"- **Snapshot ID:** sha256:{'a' * 64}\n"
                    "- **Review mode:** independent\n"
                    "- **Test evidence:** 5 passing\n- **Verdict:** APPROVED\n")
        review = project / "code-review.md"
        for record in (
            approved.replace("TASK-1", "OTHER"),
            approved + "### Review TASK-1 · Round 2 · 2026-12-03\n- **Verdict:** CHANGES_REQUESTED\n",
        ):
            review.write_text(record, encoding="utf-8")
            failed = subprocess.run(finish, capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            self.assertIn("latest review round", failed.stderr)
        review.write_text(approved.replace("independent", "self-review"), encoding="utf-8")
        failed = subprocess.run(finish, capture_output=True, text=True)
        self.assertEqual(failed.returncode, 1)
        self.assertIn("requires an independent review", failed.stderr)
        review.unlink()
        subprocess.run([*finish, "--review", approved], capture_output=True, text=True, check=True)
        self.assertIn(b"State: done", handoff.read_bytes())
        self.assertEqual(review.read_text(encoding="utf-8"), approved)

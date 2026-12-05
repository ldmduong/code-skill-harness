import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


INSTALLER = Path(__file__).resolve().parents[1] / "scripts" / "install.py"


class InstallerTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.project = Path(directory.name) / "fixture with spaces"
        self.project.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        self.installed = self.project / ".skill-harness"
        self.hook = self.project / ".git" / "hooks" / "pre-commit"
        self.run_command("git", "init", "--template=", check=True)

    def run_command(self, *args, check=False):
        return subprocess.run(args, cwd=self.project, env=self.env, capture_output=True, text=True, check=check)

    def test_installed_cli_manages_records(self):
        self.run_command(sys.executable, INSTALLER, self.project, check=True)
        cli = (sys.executable, self.installed / "scripts" / "harness_cli.py")
        self.run_command(*cli, "init", "example", "--only", "memory", check=True)
        memory = self.installed / "projects" / "example" / "memory.md"
        with memory.open("a", encoding="utf-8") as record:
            record.write(
                "\n## Decision | Old behavior [superseded]\n"
                "- Takeaway: Preserve the old format.\n"
                "- Applies when: Reading legacy fixtures.\n"
                "- Evidence: tests/test_format.py\n"
            )
        self.run_command(*cli, "prune", "example", "--max-lines", "1", check=True)
        self.assertNotIn("Old behavior", memory.read_text(encoding="utf-8"))
        self.assertIn("Old behavior", memory.with_name("memory-archive.md").read_text(encoding="utf-8"))
        pack = self.run_command(*cli, "start", "example", check=True)
        self.assertIn("Task:", pack.stdout)
        verified = self.run_command(*cli, "verify", "example", check=True)
        self.assertIn("Records verified for example", verified.stdout)

    def test_install_with_hook_checks_staged_records_and_can_be_repeated(self):
        (self.project / "app.py").write_text("def start(): pass\n", encoding="utf-8")
        command = (sys.executable, INSTALLER, self.project, "--profile", "full", "--hook")
        self.run_command(*command, check=True)
        self.assertEqual((self.installed / "profile").read_text().strip(), "full")
        self.assertTrue((self.project / ".claude" / "skills" / "implement-task" / "SKILL.md").is_file())
        self.assertFalse((self.installed / "scripts" / "install_record_hook.py").exists())
        self.assertNotIn("Repo map (Python)", (self.project / "AGENTS.md").read_text(encoding="utf-8"))
        registered = self.run_command("git", "config", "--local", "--get", "skillharness.source", check=True)
        self.assertEqual(Path(registered.stdout.strip()), INSTALLER.parents[1])
        installed_hook = self.hook.read_bytes()
        self.run_command(*command, check=True)
        self.assertEqual(self.hook.read_bytes(), installed_hook)
        self.run_command("git", "hook", "run", "pre-commit", check=True)

        record = self.installed / "projects" / "example" / "handoff.md"
        record.parent.mkdir(parents=True)
        record.write_text("Incomplete record\n", encoding="utf-8")
        self.run_command("git", "add", str(record), check=True)
        failed = self.run_command("git", "hook", "run", "pre-commit")
        self.assertEqual(failed.returncode, 1)
        self.assertIn("handoff.md: missing Current task", failed.stderr)

    def test_lite_reinstall_leaves_user_instructions_unchanged_after_code_edits(self):
        instructions = self.project / "AGENTS.md"
        instructions.write_bytes(b"# User instructions\r\n")
        source = self.project / "app.py"
        source.write_text("def before(): pass\n", encoding="utf-8")
        command = (sys.executable, INSTALLER, self.project)
        self.run_command(*command, check=True)
        initial = instructions.read_bytes()
        self.assertTrue(initial.startswith(b"# User instructions\r\n"))
        self.assertNotIn(b"Repo map (Python)", initial)
        source.write_text("def after(): pass\n", encoding="utf-8")
        self.run_command(*command, check=True)
        self.assertEqual(instructions.read_bytes(), initial)

    def test_install_removes_only_the_legacy_map_block(self):
        instructions = self.project / "AGENTS.md"
        instructions.write_bytes(
            b"# User instructions\r\n"
            b"<!-- skill-harness:repo-map:begin -->\r\n"
            b"```text\r\nRepo map (Python)\r\n- old.py\r\n```\r\n"
            b"<!-- skill-harness:repo-map:end -->\r\n"
            b"More user instructions.\r\n"
        )
        self.run_command(sys.executable, INSTALLER, self.project, check=True)
        updated = instructions.read_bytes()
        self.assertTrue(updated.startswith(b"# User instructions\r\nMore user instructions.\r\n"))
        self.assertNotIn(b"skill-harness:repo-map:", updated)
        self.assertNotIn(b"old.py", updated)

    def test_existing_hook_is_preserved_and_hook_can_be_added_later(self):
        self.hook.parent.mkdir(parents=True, exist_ok=True)
        existing = b"#!/bin/sh\nexit 0\n"
        self.hook.write_bytes(existing)
        command = (sys.executable, INSTALLER, self.project)
        failed = self.run_command(*command, "--hook")
        self.assertEqual(failed.returncode, 1)
        self.assertIn("Existing pre-commit hook kept", failed.stderr)
        self.assertFalse(self.installed.exists())
        self.assertEqual(self.hook.read_bytes(), existing)

        self.hook.unlink()
        self.run_command(*command, check=True)
        self.assertFalse(self.hook.exists())
        self.run_command(sys.executable, self.installed / "scripts" / "install.py", "--hook", check=True)
        self.run_command("git", "hook", "run", "pre-commit", check=True)

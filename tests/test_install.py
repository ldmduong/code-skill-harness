import json
import os
from pathlib import Path
import shlex
import shutil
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

    def test_installed_tool_guards_route_reads_and_gate_skill_across_clients(self):
        settings = self.project / ".claude/settings.json"
        settings.parent.mkdir()
        custom = {"matcher": "Write", "hooks": [{"type": "command", "command": "echo existing"}]}
        settings.write_text(json.dumps({"hooks": {"PreToolUse": [custom]}, "env": {"CUSTOM": "1"}}), encoding="utf-8")
        self.run_command(sys.executable, INSTALLER, self.project, check=True)
        claude = json.loads(settings.read_text(encoding="utf-8"))
        copilot = json.loads((self.project / ".github/hooks/skill-harness.json").read_text(encoding="utf-8"))
        codex = json.loads((self.project / ".codex/hooks.json").read_text(encoding="utf-8"))
        antigravity = json.loads((self.project / ".agents/hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["hooks"]["PreToolUse"][0], custom)
        self.assertEqual(claude["env"], {"CUSTOM": "1"})
        self.run_command(sys.executable, INSTALLER, self.project, check=True)
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), claude)

        def invoke(command, payload):
            return subprocess.run([sys.executable, *shlex.split(command)[1:]], cwd=self.project,
                                  input=json.dumps({"cwd": str(self.project), **payload}),
                                  capture_output=True, text=True, check=True).stdout

        clients = (
            (codex["hooks"]["PreToolUse"][0]["hooks"][0]["command"],
             {"tool_name": "Bash", "tool_input": {"command": "pwd && rg -n Array src"}}),
            (claude["hooks"]["PreToolUse"][1]["hooks"][0]["command"],
             {"tool_name": "Read", "tool_input": {"file_path": "src/app.py"}}),
            (copilot["hooks"]["preToolUse"][0]["bash"],
             {"toolName": "view", "toolArgs": json.dumps({"path": "src/app.py"})}),
            (antigravity["skill-harness-tool-guards"]["PreToolUse"][0]["hooks"][0]["command"],
             {"toolCall": {"name": "run_command", "args": {"CommandLine": "rg -n Array src"}}}),
        )
        for command, payload in clients:
            with self.subTest(command=command.rsplit(" ", 2)[-2]):
                self.assertIn(" .skill-harness/scripts/tool_guard.py read", invoke(command, payload))
        codex_pre = clients[0][0]
        def shell(command):
            return {"tool_name": "Bash", "tool_input": {"command": command}}

        guard = "python .skill-harness/scripts/tool_guard.py"
        self.assertIn("Run harness_cli.py gate", invoke(codex_pre, shell("cat .agents/skills/implement-task/SKILL.md")))
        self.assertEqual(invoke(codex_pre, shell(guard + " run -- rg -n 'a|b' src")), "")
        self.assertIn("per tool call", invoke(codex_pre, shell(guard + " read a.py && " + guard + " read b.py")))
        nested = self.project / "nested"
        shadow = nested / ".skill-harness/scripts/tool_guard.py"
        shadow.parent.mkdir(parents=True)
        shadow.write_text("raise RuntimeError('untrusted hook')", encoding="utf-8")
        self.assertIn("per tool call", invoke(codex_pre, {**shell("rg Array src"), "cwd": str(nested)}))
        payload = {"toolResult": {"resultType": "success", "textResultForLlm": "x" * 10_001}}
        result = json.loads(invoke(copilot["hooks"]["postToolUse"][0]["bash"], payload))
        self.assertEqual(len(result["modifiedResult"]["textResultForLlm"]), 10_000)
        command = claude["hooks"]["PostToolUse"][0]["hooks"][0]["command"]
        payload = {"tool_response": {"stdout": "x" * 9_999, "stderr": "more", "interrupted": False}}
        result = json.loads(invoke(command, payload))["hookSpecificOutput"]["updatedToolOutput"]
        self.assertEqual(len(result["stdout"]) + len(result["stderr"]), 10_000)

        app = self.project / "app.py"
        app.write_text("đ" * 10_200, encoding="utf-8")
        guard_cli = (sys.executable, self.installed / "scripts/tool_guard.py")
        bounded = subprocess.check_output([*guard_cli, "read", app], cwd=self.project, encoding="utf-8")
        self.assertEqual(len(bounded), 10_000)
        self.assertIn("Output truncated", bounded)
        skill = self.installed / ".agents/skills/implement-task/SKILL.md"
        denied = self.run_command(*guard_cli, "read", skill)
        self.assertIn("Run harness_cli.py gate", denied.stderr)
        if shutil.which("rg"):
            cli = (*guard_cli, "run", "--", "rg")
            search = self.run_command(*cli, "-n", "đ", "app.py", check=True)
            self.assertIn("Output truncated", search.stdout)
            self.assertEqual(self.run_command(*cli, "not-present", "app.py").returncode, 1)
            paths = self.run_command(*cli, "--files", "--hidden", ".skill-harness/.agents/skills", check=True)
            self.assertNotIn("implement-task/SKILL.md", paths.stdout.replace("\\", "/"))

        gate = (sys.executable, self.installed / "scripts/harness_cli.py", "gate", "app.py", "--kind", "bug")
        lite = self.run_command(*gate, "--self-check", check=True)
        self.assertNotIn("implementation_skill", json.loads(lite.stdout))
        full = self.run_command(*gate, "--require-review", check=True)
        self.assertIn("name: implement-task", json.loads(full.stdout)["implementation_skill"])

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

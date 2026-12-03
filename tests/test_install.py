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

    def test_install_with_hook_checks_staged_records_and_can_be_repeated(self):
        command = (sys.executable, INSTALLER, self.project, "--profile", "full", "--hook")
        self.run_command(*command, check=True)
        self.assertEqual((self.installed / "profile").read_text().strip(), "full")
        self.assertTrue((self.project / ".claude" / "skills" / "implement-task" / "SKILL.md").is_file())
        self.assertFalse((self.installed / "scripts" / "install_record_hook.py").exists())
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

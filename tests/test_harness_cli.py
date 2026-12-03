import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from context_pack import context_pack
from harness_cli import render_handoff, sync_handoff


class ReviewGateTests(unittest.TestCase):
    def test_verified_changes_without_trusted_classification_require_review(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "harness_cli.py"
        paths = [f"src/file {index}.py" for index in range(6)]
        result = subprocess.run(
            [sys.executable, "-B", script, "review-gate", "example", "--verified"],
            input=json.dumps(paths), capture_output=True, text=True, check=True,
        )
        gate = json.loads(result.stdout)
        self.assertEqual(gate["decision"], "review")
        self.assertEqual(gate["file_count"], 6)
        self.assertIn("multiple_files", gate["reasons"])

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
        with self.assertRaisesRegex(ValueError, "UTF-8 bytes"):
            sync_handoff(self.project, "Run 1", "ạ" * 160 + ".py", None)
        self.assertEqual(self.handoff.read_bytes(), saved)

        memory = self.project / "memory.md"
        lesson = b"# Project Memory\n\n## Pitfall | Lock acquisition\n- Takeaway: Sort keys before acquiring locks.\n"
        memory.write_bytes(lesson)
        matched = context_pack(self.project, self.project, ["lock"], handoff_task="Run 1", profile="lite")
        unrelated = context_pack(self.project, self.project, ["lock"], handoff_task="Run 2", profile="lite")
        self.assertIn("Run the concurrency test.", matched)
        self.assertNotIn("Run the concurrency test.", unrelated)
        self.assertIn("Sort keys before acquiring locks.", unrelated)
        sync_handoff(self.project, "Run 1", None, "verified")
        self.assertIn(b"State: done", self.handoff.read_bytes())
        self.assertIn(b"Fixed lock order.", self.handoff.read_bytes())
        self.assertEqual(memory.read_bytes(), lesson)
        self.assertFalse((self.project / "code-review.md").exists())

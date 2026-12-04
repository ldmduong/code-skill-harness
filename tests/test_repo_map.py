from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from repo_map import repo_map


class RepoMapTests(unittest.TestCase):
    def test_symbols_and_exclusions_without_importing_source(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "service.py").write_text(
                "raise RuntimeError('must not import')\n"
                "class Service:\n    async def load(self): pass\n"
                "async def start():\n    def nested(): pass\n",
                encoding="utf-8",
            )
            (root / "broken.py").write_text("def broken(\n", encoding="utf-8")
            (root / "encoded.py").write_bytes(b"# coding: latin-1\ndef caf\xe9(): pass\n")
            for folder in (".venv", ".skill-harness", "build", "node_modules"):
                hidden = root / folder
                hidden.mkdir()
                (hidden / "ignore.py").write_text("def excluded(): pass\n", encoding="utf-8")
            mapping = repo_map(root)
        self.assertIn("service.py: class Service(load()), start()", mapping)
        self.assertIn("encoded.py: café()", mapping)
        self.assertIn("broken.py", mapping)
        self.assertNotIn("nested", mapping)
        self.assertNotIn("ignore.py", mapping)

    def test_output_is_deterministic_and_bounded(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(repo_map(root), "")
            (root / "src").mkdir()
            (root / "benchmarks").mkdir()
            (root / "benchmarks" / "sample.py").write_text("def sample(): pass\n", encoding="utf-8")
            for number in reversed(range(180)):
                (root / "src" / f"feature_{number:03d}.py").write_text(
                    "def compute_result(): pass\n", encoding="utf-8"
                )
            first = repo_map(root)
            self.assertEqual(first, repo_map(root))
        self.assertLessEqual(len(first), 1_400)
        self.assertIn("src/feature_000.py", first)
        self.assertNotIn("benchmarks/", first)
        self.assertTrue(first.endswith("...\n"))

    def test_redirected_files_and_directories_are_skipped(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root / "outside"
            outside.mkdir()
            (outside / "private.py").write_text("def private(): pass\n", encoding="utf-8")
            target = root / "target"
            target.mkdir()
            try:
                (target / "foreign.py").symlink_to(outside / "private.py")
                (target / "foreign").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("symlink creation is unavailable")
            self.assertEqual(repo_map(target), "")

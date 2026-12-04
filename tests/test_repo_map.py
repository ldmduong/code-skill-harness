from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from repo_map import estimated_tokens, full_repo_map, repo_map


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
        self.assertGreater(len(first), 1_400)
        self.assertLessEqual(len(first), 5_000)
        self.assertIn("src/feature_000.py", first)
        self.assertNotIn("benchmarks/", first)
        self.assertTrue(first.endswith("...\n"))

    def test_full_ranks_ast_symbols_and_only_lists_unrelated_directories(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "app").mkdir()
            (root / "unrelated").mkdir()
            (root / "app" / "handlers.py").write_text(
                'class InventoryService:\n'
                '    async def reserve(self, sku: str, units: int = 2) -> bool: pass\n'
                'def cancel(batch: str = "private-default"): pass\n',
                encoding="utf-8",
            )
            (root / "unrelated" / "debug.py").write_text("def debug(): pass\n", encoding="utf-8")
            mapping = full_repo_map(root, "InventoryService", [])
        self.assertIn("app/handlers.py", mapping)
        self.assertIn("class InventoryService", mapping)
        self.assertIn("async def reserve(self, sku: str, units: int=...) -> bool", mapping)
        self.assertIn("unrelated/", mapping)
        self.assertNotIn("debug.py", mapping)
        self.assertNotIn("private-default", mapping)

    def test_full_honors_distinct_estimated_budgets(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "stock.py"
            source.write_text(
                "\n".join(
                    f"def reserve_inventory_for_request_{index}(sku: str, quantity: int, warehouse: str) -> bool: pass"
                    for index in range(220)
                ),
                encoding="utf-8",
            )
            compact = full_repo_map(root, "", ["stock.py"], 2_000)
            expanded = full_repo_map(root, "", ["stock.py"], 4_000)
        self.assertTrue(compact.endswith("...\n"))
        self.assertLessEqual(estimated_tokens(compact), 2_000)
        self.assertGreater(estimated_tokens(expanded), 2_000)
        self.assertLessEqual(estimated_tokens(expanded), 4_000)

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

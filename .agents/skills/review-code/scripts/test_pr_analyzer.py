"""Exercise the analyzer against real Git output."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ANALYZER = Path(__file__).with_name("pr-analyzer.py")


class AnalyzerTest(unittest.TestCase):
    def test_committed_range_handles_renames_binary_files_and_dirty_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)

            def git(*args):
                return subprocess.check_output(
                    [
                        "git", "-c", "user.name=Reviewer", "-c", "user.email=review@example.test",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=.git/hooks",
                        "-c", "core.autocrlf=false", *args,
                    ],
                    cwd=repo,
                ).decode().strip()

            git("init", "-q", "--template=")
            (repo / "old name.py").write_text("value = 1\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")

            renamed = "new\u00e9 name.py"
            (repo / "old name.py").rename(repo / renamed)
            (repo / "asset.bin").write_bytes(b"\0binary")
            (repo / "test_example.py").write_text("+++ new content\n", encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", "candidate")
            commit_range = base + ".." + git("rev-parse", "HEAD")
            (repo / "staged-only.py").touch()
            git("add", "staged-only.py")

            report = json.loads(subprocess.check_output(
                [sys.executable, str(ANALYZER), "--repo", str(repo), "--range", commit_range],
            ))
            files = {file["path"]: file for file in report["files"]}
            self.assertEqual(set(files), {renamed, "asset.bin", "test_example.py"})
            self.assertEqual(report["commit_range"], commit_range)
            self.assertEqual(report["text_additions"], 1)
            self.assertEqual(report["text_deletions"], 0)
            self.assertEqual(files[renamed]["previous_path"], "old name.py")
            self.assertIsNone(files["asset.bin"]["additions"])
            self.assertTrue(files["test_example.py"]["test_like"])

    def test_ref_names_are_rejected(self):
        result = subprocess.run(
            [sys.executable, str(ANALYZER), "--repo", ".", "--range", "main..HEAD"],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"two full commit SHAs", result.stderr)
        self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks"))
from swe_eval import DATASETS, EVALUATOR, evaluate, load_predictions


CASE = "sympy__sympy-20590"
SECOND = "sympy__sympy-20916"


class SWEbenchTests(unittest.TestCase):
    def test_different_instance_sets_are_rejected_before_starting_the_evaluator(self):
        with TemporaryDirectory() as directory:
            direct, harness = (Path(directory) / f"{arm}.jsonl" for arm in ("direct", "harness"))
            direct.write_text(json.dumps({"instance_id": CASE, "model_patch": ""}), encoding="utf-8")
            harness.write_text(json.dumps({"instance_id": SECOND, "model_patch": ""}), encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", Path(__file__).resolve().parents[1] /
                                     "benchmarks/swe_eval.py", "compare", direct, harness],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("exactly the same instance IDs", result.stderr)

            direct.write_text((direct.read_text() + "\n") * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                load_predictions(direct)

    def test_only_official_reports_mark_a_patch_resolved(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)

            def official(command, *, cwd, **kwargs):
                self.assertEqual(command[3], EVALUATOR)
                self.assertEqual(command[command.index("--dataset_name") + 1], DATASETS["lite"])
                self.assertEqual(command[command.index("--instance_ids") + 1:], [CASE, SECOND])
                predictions = Path(command[command.index("--predictions_path") + 1])
                self.assertEqual(load_predictions(predictions), {CASE: "patch", SECOND: "patch"})
                run_id = command[command.index("--run_id") + 1]
                result = cwd / "logs" / "run_evaluation" / run_id / "direct" / CASE / "report.json"
                result.parent.mkdir(parents=True)
                result.write_text(json.dumps({CASE: {"resolved": True}}), encoding="utf-8")
                return subprocess.CompletedProcess(command, 0)

            with patch("swe_eval.subprocess.run", side_effect=official):
                run = evaluate(root, DATASETS["lite"], "direct", [CASE, SECOND], 1,
                               {CASE: "patch", SECOND: "patch"})
            self.assertEqual(run["instances"], {CASE: "resolved", SECOND: "error"})

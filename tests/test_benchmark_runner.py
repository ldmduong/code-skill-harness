import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


RUNNER = Path(__file__).resolve().parents[1] / "benchmarks" / "run.py"


class BenchmarkRunnerTests(unittest.TestCase):
    def test_known_controls_have_the_expected_verdicts(self):
        result = subprocess.run([sys.executable, "-B", RUNNER, "self-check"],
                                capture_output=True, text=True, check=True)
        report = json.loads(result.stdout)
        self.assertEqual(len(report["runs"]), 5)
        self.assertEqual({row["status"] for row in report["runs"]}, {"pass", "fail"})

    def test_paired_run_grades_both_arms_and_reports_agent_usage(self):
        with TemporaryDirectory() as directory:
            adapter = Path(directory) / "agent.py"
            repair = (
                "def reserve(stock: dict[str, int], lines: list[tuple[str, int]]) -> bool:\n"
                "    totals = {}\n"
                "    for sku, quantity in lines:\n"
                "        if quantity <= 0 or sku not in stock:\n"
                "            return False\n"
                "        totals[sku] = totals.get(sku, 0) + quantity\n"
                "        if totals[sku] > stock[sku]:\n"
                "            return False\n"
                "    for sku, quantity in totals.items():\n"
                "        stock[sku] -= quantity\n"
                "    return True\n"
            )
            adapter.write_text(
                "import json, sys\n"
                "from pathlib import Path\n"
                "assert 'Fix inventory.reserve' in sys.stdin.read()\n"
                "assert not Path('.skill-harness/benchmarks').exists()\n"
                f"Path('inventory.py').write_text({repair!r}, encoding='utf-8')\n"
                "print(json.dumps({'type': 'turn.completed', 'usage': "
                "{'input_tokens': 30, 'cached_input_tokens': 12, 'output_tokens': 5}}))\n",
                encoding="utf-8",
            )
            output = Path(directory) / "report.json"
            result = subprocess.run(
                [sys.executable, "-B", RUNNER, "compare", "stock-reservation", "--output", output,
                 "--agent", sys.executable, adapter],
                capture_output=True, text=True, check=True,
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report, json.loads(result.stdout))
            full = subprocess.run(
                [sys.executable, "-B", RUNNER, "compare", "stock-reservation", "--profile", "full",
                 "--agent", sys.executable, adapter],
                capture_output=True, text=True,
            )
            _, full_harness = json.loads(full.stdout)["runs"]
            self.assertEqual(full.returncode, 1)
            self.assertEqual(full_harness["grade_status"], "pass")
            self.assertEqual(full_harness["status"], "closeout_blocked")
            self.assertTrue(any("code-review.md" in error for error in full_harness["closeout_errors"]))
        direct, harness = report["runs"]
        self.assertEqual((direct["variant"], harness["variant"]), ("direct", "harness"))
        self.assertIsNone(direct["harness_sha256"])
        self.assertTrue(harness["harness_sha256"])
        self.assertEqual(harness["evidence"]["independent_failures"], [])
        self.assertEqual(report["summary"]["harness"]["reported_tokens"], 35)

    def test_grading_a_seed_regression_returns_failure_with_evidence(self):
        target = RUNNER.parent / "fixtures" / "stock-reservation"
        result = subprocess.run([sys.executable, "-B", RUNNER, "grade", "stock-reservation", f"seed={target}"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        row, = json.loads(result.stdout)["runs"]
        self.assertEqual(row["status"], "fail")
        self.assertTrue(row["evidence"]["independent_failures"])

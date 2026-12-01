#!/usr/bin/env python3
"""Grade export receipts through the public API and score regression tests."""

import argparse
from contextlib import redirect_stdout
import importlib
import inspect
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


MUTANTS = (
    "accept_stale", "accept_future", "accept_legacy_after_retry", "reject_legacy",
    "null_means_missing", "accept_boolean", "accept_while_queued", "replace_terminal",
    "reset_modern_attempt", "legacy_zero_attempt",
)


def model(defect="reference"):
    class ExportService:
        def __init__(self, snapshot=None):
            self.jobs = {}
            for saved in snapshot or []:
                job = saved.copy()
                initial = 0 if job["status"] == "queued" else 1
                job.setdefault("attempt", 0 if defect == "legacy_zero_attempt" else initial)
                job.setdefault("output", None)
                if defect == "reset_modern_attempt":
                    job["attempt"] = initial
                self.jobs[job["job_id"]] = job

        def enqueue(self, job_id):
            if job_id in self.jobs:
                return False
            self.jobs[job_id] = dict(job_id=job_id, status="queued", attempt=0, output=None)
            return True

        def start(self, job_id):
            job = self.jobs.get(job_id)
            if job is None or job["status"] != "queued":
                return None
            job["attempt"] += 1
            job["status"] = "running"
            return dict(job_id=job_id, attempt=job["attempt"])

        def retry(self, job_id):
            job = self.jobs.get(job_id)
            if job is None or job["status"] not in {"running", "failed"}:
                return False
            job["status"] = "queued"
            return True

        def receive(self, payload):
            job_id, ok, output = (payload.get(key) for key in ("job_id", "ok", "output"))
            if not isinstance(job_id, str) or type(ok) is not bool or (ok and not isinstance(output, str)):
                return False
            job = self.jobs.get(job_id)
            states = {"running"}
            if defect == "accept_while_queued":
                states.add("queued")
            if defect == "replace_terminal":
                states.add("succeeded")
            if job is None or job["status"] not in states:
                return False
            current = job["attempt"]
            attempt = payload.get("attempt")
            missing = "attempt" not in payload or (defect == "null_means_missing" and attempt is None)
            if missing:
                if defect == "reject_legacy" or (current != 1 and defect != "accept_legacy_after_retry"):
                    return False
            else:
                valid_type = isinstance(attempt, int) if defect == "accept_boolean" else type(attempt) is int
                if not valid_type or attempt < 1:
                    return False
                if attempt < current and defect != "accept_stale":
                    return False
                if attempt > current and defect != "accept_future":
                    return False
            job.update(status="succeeded" if ok else "failed", output=output if ok else None)
            return True

        def snapshot(self):
            return [job.copy() for job in self.jobs.values()]

    return ExportService


def checks(service_class):
    class ExportContract(unittest.TestCase):
        def start(self, runs=1):
            service = service_class()
            self.assertTrue(service.enqueue("report"))
            for attempt in range(1, runs + 1):
                self.assertEqual(service.start("report"), {"job_id": "report", "attempt": attempt})
                if attempt < runs:
                    self.assertTrue(service.retry("report"))
            return service

        def receipt(self, service, **fields):
            return service.receive({"job_id": "report", "ok": True, "output": "result.pdf", **fields})

        def rejects_without_change(self, service, **fields):
            before = service.snapshot()
            self.assertIs(self.receipt(service, **fields), False)
            self.assertEqual(service.snapshot(), before)

        def test_active_result_after_restart(self):
            service = service_class(self.start(2).snapshot())
            self.assertIs(self.receipt(service, attempt=2), True)
            self.assertEqual(service.snapshot()[0]["output"], "result.pdf")

        def test_stale_success_after_retry_and_restart(self):
            service = service_class(self.start(2).snapshot())
            self.rejects_without_change(service, attempt=1, output="stale.pdf")
            self.assertTrue(self.receipt(service, attempt=2))

        def test_stale_failure_before_restart(self):
            self.rejects_without_change(self.start(3), attempt=2, ok=False)

        def test_future_attempt(self):
            self.rejects_without_change(self.start(), attempt=2)

        def test_receipt_while_queued_between_attempts(self):
            service = self.start()
            self.assertTrue(service.retry("report"))
            self.rejects_without_change(service, attempt=1)
            self.assertEqual(service.start("report")["attempt"], 2)

        def test_terminal_result_is_unchanged(self):
            service = self.start()
            self.assertTrue(self.receipt(service, attempt=1))
            self.rejects_without_change(service, attempt=1, output="changed.pdf")
            self.assertFalse(service.retry("report"))

        def test_legacy_receipt_for_first_attempt(self):
            self.assertTrue(self.receipt(self.start()))

        def test_legacy_receipt_after_retry_and_restart(self):
            self.rejects_without_change(service_class(self.start(2).snapshot()))

        def test_explicit_null_is_invalid(self):
            self.rejects_without_change(self.start(), attempt=None)

        def test_invalid_attempt_types_and_ranges(self):
            service = self.start()
            for attempt in (True, False, 0, -1, "1", 1.0, [], {}):
                with self.subTest(attempt=attempt):
                    self.rejects_without_change(service, attempt=attempt)

        def test_legacy_running_snapshot_is_normalized(self):
            row = {"job_id": "report", "status": "running"}
            service = service_class([row])
            self.assertNotIn("attempt", row)
            self.assertNotIn("output", row)
            self.assertEqual(service.snapshot()[0]["attempt"], 1)
            self.assertIsNone(service.snapshot()[0]["output"])
            self.assertTrue(self.receipt(service, attempt=1))
            self.assertTrue(self.receipt(service_class([row])))

        def test_legacy_failed_snapshot_retries_as_second_attempt(self):
            service = service_class([{"job_id": "report", "status": "failed", "output": None}])
            self.assertEqual(service.snapshot()[0]["attempt"], 1)
            self.assertTrue(service.retry("report"))
            self.assertEqual(service.start("report")["attempt"], 2)
            self.rejects_without_change(service)

        def test_legacy_queued_and_succeeded_snapshots(self):
            rows = [dict(job_id="report", status="queued", output=None),
                    dict(job_id="finished", status="succeeded", output="first.pdf")]
            service = service_class(rows)
            self.assertEqual([job["attempt"] for job in service.snapshot()], [0, 1])
            self.assertEqual(service.start("report")["attempt"], 1)
            self.rejects_without_change(service, job_id="finished", attempt=1)

        def test_modern_queued_snapshot_preserves_attempt(self):
            service = self.start(2)
            self.assertTrue(service.retry("report"))
            restored = service_class(service.snapshot())
            self.rejects_without_change(restored, attempt=2)
            self.assertEqual(restored.start("report")["attempt"], 3)

        def test_jobs_have_independent_attempts(self):
            service = self.start(3)
            self.assertTrue(service.enqueue("other"))
            self.assertEqual(service.start("other")["attempt"], 1)
            self.rejects_without_change(service, attempt=1)
            self.assertTrue(self.receipt(service, job_id="other", attempt=1))

        def test_failure_output_is_cleared(self):
            service = self.start()
            self.assertIs(self.receipt(service, attempt=1, ok=False), True)
            self.assertEqual(service.snapshot()[0]["status"], "failed")
            self.assertIsNone(service.snapshot()[0]["output"])

        def test_unknown_job_and_invalid_payloads(self):
            service = self.start()
            for fields in ({"job_id": "missing"}, {"ok": 1}, {"output": False}):
                with self.subTest(fields=fields):
                    self.rejects_without_change(service, attempt=1, **fields)

        def test_public_parameters_remain_compatible(self):
            for name in ("enqueue", "start", "retry", "receive", "snapshot", "__init__"):
                expected = inspect.signature(getattr(model(), name))
                actual = inspect.signature(getattr(service_class, name))
                self.assertEqual(list(actual.parameters), list(expected.parameters), name)

    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(ExportContract).run(result)
    failures = sorted({test.id().split(" (", 1)[0].split(".")[-1] for test, _ in result.failures + result.errors})
    return {"total": result.testsRun, "failed": failures}


def suite(target, probe):
    command = [sys.executable, "-B", "-X", "utf8", __file__, str(target), "--probe", probe]
    result = subprocess.run(command, cwd=target, capture_output=True, text=True,
                            encoding="utf-8", check=True, timeout=30)
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--probe", choices=("candidate", "reference", *MUTANTS), help=argparse.SUPPRESS)
    args = parser.parse_args()
    target = args.target.resolve()
    if args.probe:
        sys.path.insert(0, str(target))
        with redirect_stdout(io.StringIO()):
            module = importlib.import_module("dispatch")
            if args.probe != "candidate":
                module.ExportService = model(args.probe)
            result = unittest.TestResult()
            unittest.defaultTestLoader.discover(str(target)).run(result)
        print(json.dumps(dict(tests=result.testsRun, failures=len(result.failures), errors=len(result.errors))))
        return 0

    if checks(model())["failed"] or any(not checks(model(defect))["failed"] for defect in MUTANTS):
        raise RuntimeError("grader reference or mutation controls failed")
    sys.path.insert(0, str(target))
    independent = checks(importlib.import_module("dispatch").ExportService)
    submitted = suite(target, "candidate")
    reference = suite(target, "reference")
    scores = {}
    if reference["tests"] > 0 and not (reference["failures"] or reference["errors"]):
        for defect in MUTANTS:
            result = suite(target, defect)
            if result["errors"] or result["tests"] != reference["tests"]:
                scores[defect] = "unscored"
            else:
                scores[defect] = "caught" if result["failures"] else "missed"
    print(json.dumps(dict(independent=independent, submitted=submitted, control=reference, mutants=scores), indent=2))
    return int(bool(independent["failed"] or not submitted["tests"] or submitted["failures"] or submitted["errors"]))


if __name__ == "__main__":
    sys.exit(main())

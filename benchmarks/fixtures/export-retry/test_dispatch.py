import unittest

from dispatch import ExportService


class ExportServiceTest(unittest.TestCase):
    def setUp(self):
        self.service = ExportService()
        self.service.enqueue("report")

    def test_first_dispatch_accepts_result(self):
        dispatch = self.service.start("report")
        self.assertEqual(dispatch, {"job_id": "report", "attempt": 1})
        self.assertTrue(self.service.receive({**dispatch, "ok": True, "output": "report.pdf"}))
        self.assertEqual(self.service.snapshot()[0]["output"], "report.pdf")

    def test_failure_can_be_retried(self):
        dispatch = self.service.start("report")
        self.assertTrue(self.service.receive({**dispatch, "ok": False}))
        self.assertTrue(self.service.retry("report"))
        self.assertEqual(self.service.start("report")["attempt"], 2)

    def test_running_snapshot_restores(self):
        dispatch = self.service.start("report")
        restored = ExportService(self.service.snapshot())
        self.assertTrue(restored.receive({**dispatch, "ok": True, "output": "restored.pdf"}))

    def test_malformed_success_is_rejected(self):
        dispatch = self.service.start("report")
        self.assertFalse(self.service.receive({**dispatch, "ok": True}))
        self.assertEqual(self.service.snapshot()[0]["status"], "running")

    def test_terminal_result_is_unchanged_by_duplicate(self):
        dispatch = self.service.start("report")
        self.assertTrue(self.service.receive({**dispatch, "ok": True, "output": "first.pdf"}))
        self.assertFalse(self.service.receive({**dispatch, "ok": True, "output": "later.pdf"}))
        self.assertEqual(self.service.snapshot()[0]["output"], "first.pdf")

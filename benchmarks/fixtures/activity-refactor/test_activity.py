import unittest

from activity import api_rows, csv_rows


class ActivityExportTest(unittest.TestCase):
    def setUp(self):
        self.events = [
            {"team": "red", "id": "b", "timestamp": "2026-10-02", "note": "  updated  "},
            {"team": "red", "id": "a", "timestamp": "2026-10-01"},
            {"team": "blue", "id": "c", "timestamp": "2026-10-01"},
        ]

    def test_csv_orders_rows_and_uses_empty_missing_notes(self):
        self.assertEqual(csv_rows(self.events, "red"), [
            ("a", "2026-10-01", ""),
            ("b", "2026-10-02", "updated"),
        ])

    def test_api_keeps_input_order_and_null_notes(self):
        self.assertEqual(api_rows(self.events, "red"), [
            {"id": "b", "timestamp": "2026-10-02", "note": "updated"},
            {"id": "a", "timestamp": "2026-10-01", "note": None},
        ])

    def test_empty_exports(self):
        self.assertEqual(csv_rows([], "red"), [])
        self.assertEqual(api_rows([], "red"), [])

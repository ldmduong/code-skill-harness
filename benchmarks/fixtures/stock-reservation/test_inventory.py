import unittest

from inventory import reserve


class ReservationTest(unittest.TestCase):
    def test_available_stock_is_reserved(self):
        stock = {"A": 5, "B": 3, "C": 8}
        self.assertIs(reserve(stock, [("A", 2), ("B", 1)]), True)
        self.assertEqual(stock, {"A": 3, "B": 2, "C": 8})

    def test_first_line_shortage_does_not_change_stock(self):
        stock = {"A": 2}
        self.assertIs(reserve(stock, [("A", 3)]), False)
        self.assertEqual(stock, {"A": 2})

    def test_late_shortage_does_not_change_stock(self):
        stock = {"A": 4, "B": 1}
        self.assertIs(reserve(stock, [("A", 2), ("B", 2)]), False)
        self.assertEqual(stock, {"A": 4, "B": 1})

    def test_empty_order_succeeds_without_changes(self):
        stock = {"A": 3}
        self.assertIs(reserve(stock, []), True)
        self.assertEqual(stock, {"A": 3})

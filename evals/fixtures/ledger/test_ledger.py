import unittest

from ledger import apply_tax, paginate, sort_rows


class TestLedger(unittest.TestCase):
    def test_paginate_short_list(self):
        self.assertEqual(paginate(list(range(9)), 1, 10), list(range(9)))

    def test_apply_tax_round_number(self):
        self.assertEqual(apply_tax(100), 107.0)

    def test_sort_rows_orders(self):
        rows = [{"amount": 3}, {"amount": 1}, {"amount": 2}]
        self.assertEqual([r["amount"] for r in sort_rows(rows)], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()

import unittest

from splitfair import compute_balances, load_expenses, parse_amount, settle


class SplitFairTests(unittest.TestCase):
    def test_parse_amount(self):
        self.assertEqual(parse_amount("12.50"), 1250)

    def test_rejects_bad_amounts(self):
        for bad in ("abc", "-5", "0", "1.005", "NaN", "Infinity"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_amount(bad)

    def test_uneven_split_keeps_every_cent(self):
        balances = compute_balances([("A", 100, ["A", "B", "C"])])
        self.assertEqual(balances, {"A": 66, "B": -33, "C": -33})

    def test_payments_clear_all_balances(self):
        balances = {"A": 500, "B": -200, "C": -300}
        for debtor, creditor, cents in settle(balances):
            balances[debtor] += cents
            balances[creditor] -= cents
        self.assertEqual(set(balances.values()), {0})

    def test_load_reports_line_number(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            load_expenses(["payer,amount,participants", "A,oops,A;B"])


if __name__ == "__main__":
    unittest.main()

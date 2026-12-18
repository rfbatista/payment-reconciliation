import time
import unittest

from reconcile import find_unsettled, merchant_fee_cents


def pay(pid, cents):
    return {"payment_id": pid, "amount_cents": cents}


class FindUnsettledTests(unittest.TestCase):
    def test_all_settled(self):
        self.assertEqual(find_unsettled([pay("a", 100)], [pay("a", 100)]), [])

    def test_missing_settlement(self):
        self.assertEqual(find_unsettled([pay("a", 100)], []), ["a"])

    def test_amount_mismatch_is_unsettled(self):
        self.assertEqual(find_unsettled([pay("a", 100)], [pay("a", 99)]), ["a"])

    def test_preserves_payments_order(self):
        payments = [pay("c", 1), pay("a", 2), pay("b", 3)]
        self.assertEqual(find_unsettled(payments, []), ["c", "a", "b"])

    def test_extra_settlements_ignored(self):
        self.assertEqual(find_unsettled([pay("a", 1)], [pay("a", 1), pay("z", 5)]), [])

    def test_duplicate_id_one_matching_line_settles(self):
        settlements = [pay("a", 50), pay("a", 100)]
        self.assertEqual(find_unsettled([pay("a", 100)], settlements), [])

    def test_empty_inputs(self):
        self.assertEqual(find_unsettled([], []), [])

    def test_large_input_is_fast(self):
        n = 50_000
        payments = [pay(f"p{i}", i) for i in range(n)]
        settlements = [pay(f"p{i}", i if i % 2 else i + 1) for i in range(n)]
        start = time.perf_counter()
        result = find_unsettled(payments, settlements)
        self.assertLess(time.perf_counter() - start, 1.0)
        self.assertEqual(len(result), n // 2)


class MerchantFeeTests(unittest.TestCase):
    def test_half_cent_rounds_up(self):
        self.assertEqual(merchant_fee_cents(250, "1"), 3)  # 2.5
        self.assertEqual(merchant_fee_cents(50, "1"), 1)  # 0.5
        self.assertEqual(merchant_fee_cents(150, "1"), 2)  # 1.5

    def test_exact_decimal_halves(self):
        self.assertEqual(merchant_fee_cents(50, "2.9"), 1)  # 1.45
        self.assertEqual(merchant_fee_cents(5, "2.9"), 0)  # 0.145
        self.assertEqual(merchant_fee_cents(1050, "2.5"), 26)  # 26.25

    def test_below_half_rounds_down(self):
        self.assertEqual(merchant_fee_cents(49, "1"), 0)  # 0.49

    def test_whole_results(self):
        self.assertEqual(merchant_fee_cents(1000, "2.9"), 29)
        self.assertEqual(merchant_fee_cents(0, "2.9"), 0)
        self.assertEqual(merchant_fee_cents(1000, "0"), 0)

    def test_returns_int(self):
        self.assertIsInstance(merchant_fee_cents(250, "1"), int)


if __name__ == "__main__":
    unittest.main()

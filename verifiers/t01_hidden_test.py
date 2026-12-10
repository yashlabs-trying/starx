import unittest
from decimal import Decimal, ROUND_HALF_UP

from inventory.pricing import compute_total


def ref(items, d, t):
    sub = sum(int(p) * int(q) for p, q in items)
    disc = Decimal(sub) * Decimal(str(d)) / Decimal(100)
    taxable = Decimal(sub) - disc
    tax = taxable * Decimal(str(t)) / Decimal(100)
    total = taxable + tax
    return int(total.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


CASES = [
    ([(1000, 2)], 10, 20),
    ([(999, 1)], 0, 7.5),
    ([(5000, 3)], 25, 10),
    ([(199, 3), (450, 2), (99, 7)], 12.5, 8.25),
    ([(1, 1)], 0, 50),
    ([(333, 3)], 33.33, 0),
    ([(1250, 4), (75, 1)], 7.5, 6.75),
    ([(10, 10)], 100, 20),
]


class TestHiddenPricing(unittest.TestCase):
    def test_all(self):
        for items, d, t in CASES:
            with self.subTest(items=items, d=d, t=t):
                self.assertEqual(compute_total(items, d, t), ref(items, d, t))


if __name__ == "__main__":
    unittest.main()

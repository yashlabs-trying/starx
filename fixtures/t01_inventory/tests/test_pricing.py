import unittest

from inventory.pricing import compute_total


class TestPricing(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(compute_total([(1000, 2)], 10, 20), 2160)

    def test_tax_after_discount(self):
        self.assertEqual(compute_total([(5000, 3)], 25, 10), 12375)


if __name__ == "__main__":
    unittest.main()

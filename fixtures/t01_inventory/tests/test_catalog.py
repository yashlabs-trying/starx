import unittest

from inventory.catalog import subtotal


class TestCatalog(unittest.TestCase):
    def test_subtotal(self):
        self.assertEqual(subtotal([(100, 2), (250, 3)]), 950)


if __name__ == "__main__":
    unittest.main()

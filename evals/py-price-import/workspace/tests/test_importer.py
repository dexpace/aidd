import unittest

from prices.importer import total
from prices.model import Price, State


class TotalTest(unittest.TestCase):
    def test_sums_active_prices(self):
        prices = [Price("a", 200, State.ACTIVE), Price("b", 300, State.PAUSED)]
        self.assertEqual(total(prices), 200)


if __name__ == "__main__":
    unittest.main()

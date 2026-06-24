import unittest
from src.rebalancer import Rebalancer


class TestRebalancer(unittest.TestCase):

    def setUp(self):
        self.cash = 5000.0

    def test_no_deviation_no_orders(self):
        positions = [
            {'symbol': 'NVDA', 'shares': 50, 'price': 360.0,
             'value': 18000.0, 'category': 'tech'},
            {'symbol': 'BABA', 'shares': 100, 'price': 70.0,
             'value': 7000.0, 'category': 'emerging'},
            {'symbol': 'VOO', 'shares': 50, 'price': 300.0,
             'value': 15000.0, 'category': 'etf'},
            {'symbol': 'BND', 'shares': 50, 'price': 100.0,
             'value': 5000.0, 'category': 'fixed'},
        ]
        rebalancer = Rebalancer(positions, self.cash)
        orders = rebalancer.calculate()

        self.assertEqual(len(orders), 0)

    def test_overweight_tech_generates_sell(self):
        positions = [
            {'symbol': 'NVDA', 'shares': 50, 'price': 360.0,
             'value': 18000.0, 'category': 'tech'},
            {'symbol': 'BABA', 'shares': 5, 'price': 70.0,
             'value': 350.0, 'category': 'emerging'},
            {'symbol': 'VOO', 'shares': 5, 'price': 300.0,
             'value': 1500.0, 'category': 'etf'},
            {'symbol': 'BND', 'shares': 5, 'price': 100.0,
             'value': 500.0, 'category': 'fixed'},
        ]
        rebalancer = Rebalancer(positions, self.cash)
        orders = rebalancer.calculate()

        self.assertTrue(len(orders) > 0)
        tech_orders = [o for o in orders if o['category'] == 'tech']
        self.assertTrue(any(o['action'] == 'SELL' for o in tech_orders))

    def test_underweight_emerging_generates_buy(self):
        positions = [
            {'symbol': 'NVDA', 'shares': 5, 'price': 360.0,
             'value': 1800.0, 'category': 'tech'},
            {'symbol': 'BABA', 'shares': 1, 'price': 70.0,
             'value': 70.0, 'category': 'emerging'},
            {'symbol': 'VOO', 'shares': 5, 'price': 300.0,
             'value': 1500.0, 'category': 'etf'},
            {'symbol': 'BND', 'shares': 5, 'price': 100.0,
             'value': 500.0, 'category': 'fixed'},
        ]
        rebalancer = Rebalancer(positions, self.cash)
        orders = rebalancer.calculate()

        self.assertTrue(len(orders) > 0)
        china_orders = [o for o in orders if o['category'] == 'emerging']
        self.assertTrue(any(o['action'] == 'BUY' for o in china_orders))

    def test_empty_positions_no_crash(self):
        rebalancer = Rebalancer([], 0.0)
        orders = rebalancer.calculate()
        self.assertEqual(len(orders), 0)

    def test_allocation_sum_to_one(self):
        positions = [
            {'symbol': 'NVDA', 'shares': 10, 'price': 360.0,
             'value': 3600.0, 'category': 'tech'},
            {'symbol': 'BABA', 'shares': 20, 'price': 70.0,
             'value': 1400.0, 'category': 'emerging'},
            {'symbol': 'VOO', 'shares': 10, 'price': 300.0,
             'value': 3000.0, 'category': 'etf'},
            {'symbol': 'BND', 'shares': 10, 'price': 100.0,
             'value': 1000.0, 'category': 'fixed'},
        ]
        rebalancer = Rebalancer(positions, self.cash)
        rebalancer.calculate()

        total_pct = sum(
            rebalancer.allocation[cat]['pct']
            for cat in ['tech', 'emerging', 'etf', 'fixed', 'cash']
        )
        self.assertAlmostEqual(total_pct, 1.0, places=4)


if __name__ == '__main__':
    unittest.main()

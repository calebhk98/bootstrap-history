"""opening_runs.held_sales: the users of a bound good share what its producers make and what comes from outside them
(the straw of households' plots)."""

QUICK_TOPIC = True

import unittest

import numpy as np

from sim.economy import opening_runs

SALES = np.array([10.0, 30.0])              # a grower working ten runs and a herd working thirty
YIELD = np.array([1.0, 1.0])
MADE = np.array([[6.0, 0.0]])               # a grower's run makes six of straw
USED = np.array([[0.0, 4.0]])               # a herd's run eats four


class HeldSalesWithSupplyFromOutside(unittest.TestCase):
    def test_with_none_the_users_are_cut_to_what_the_producers_make(self):
        factors = opening_runs.held_sales(SALES, YIELD, MADE, USED)
        self.assertAlmostEqual(factors[1], 60.0 / 120.0)
        self.assertEqual(factors[0], 1.0)

    def test_supply_from_outside_is_shared_with_the_producers(self):
        factors = opening_runs.held_sales(SALES, YIELD, MADE, USED, outside=np.array([30.0]))
        self.assertAlmostEqual(factors[1], 90.0 / 120.0)

    def test_enough_from_outside_cuts_nobody(self):
        factors = opening_runs.held_sales(SALES, YIELD, MADE, USED, outside=np.array([60.0]))
        self.assertEqual(factors.tolist(), [1.0, 1.0])


if __name__ == "__main__":
    unittest.main()

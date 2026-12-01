"""plan_bids.place_bids: the ceiling of each input bid, rising with the run's other inputs or reckoned alone."""

QUICK_TOPIC = True

import unittest

import numpy as np

from sim.economy import plan_bids
from sim.economy.year_arrays_tools import ToolTables

RUNS, COIN, ROOM, INPUT_COST = 2.0, 1000.0, 10.0, 20.0
PRICES = [4.0, 1e-9]                # a dear input and one priced at next to nothing
UNITS_A_RUN = [5.0, 400.0]


def no_tools():
    """A recipe with two inputs and no tool to wear or fall back on."""
    none, whole = np.zeros((1, 0)), np.zeros((1, 0), dtype=np.int64)
    return ToolTables(bid_goods=np.array([[0, 1]], dtype=np.int64), step_first=whole, step_bid=whole, step_units=none, step_factor=none,
                      step_trade=np.zeros((1, 0, 0), dtype=np.int64), wear_good=whole, wear_units=none,
                      listed_hours=np.zeros((1, 0), dtype=np.bool_), input_order=whole, hours_order=whole)


def ceilings(worth_alone):
    """(the ceiling of each input's bid, each bid's quantity) for one row holding nothing."""
    good_out = np.full((1, 2), -1, dtype=np.int64)
    quantity, price, budget, worth = np.zeros((1, 2)), np.zeros((1, 2)), np.zeros((1, 2)), np.zeros((1, 2))
    plan_bids.place_bids(0, 0, 0, RUNS, COIN, ROOM, INPUT_COST, np.zeros((1, 2)), np.array(PRICES), np.array([[0, 1]], dtype=np.int64),
                         np.array([UNITS_A_RUN]), no_tools(), np.zeros((1, 0)), np.zeros((1, 0)), np.zeros((0, 1)), good_out, quantity, price,
                         budget, worth, np.zeros(2), np.empty(2, dtype=np.int64), np.empty(2, dtype=np.int64), np.zeros(3), worth_alone)
    return worth[0].tolist(), quantity[0].tolist()


class PlaceBids(unittest.TestCase):
    def test_rising_with_the_others_an_input_priced_at_next_to_nothing_has_a_ceiling_of_next_to_nothing(self):
        tops, quantities = ceilings(False)
        self.assertAlmostEqual(tops[0], 6.0)
        self.assertLess(tops[1], 1e-8)
        self.assertEqual(quantities, [10.0, 800.0])

    def test_reckoned_alone_each_input_may_take_the_runs_whole_room(self):
        tops, quantities = ceilings(True)
        self.assertAlmostEqual(tops[0], 4.0 + ROOM / 5.0)
        self.assertAlmostEqual(tops[1], ROOM / 400.0, places=6)
        self.assertEqual(quantities, [10.0, 800.0])


if __name__ == "__main__":
    unittest.main()

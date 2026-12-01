"""What a market that had bids and nothing on offer remembers: its buyers' best unfilled bid as it is, or held within a
year's move of the price it remembered."""

QUICK_TOPIC = True

import unittest

import numpy as np

from sim.economy import goods_remember_kernel as kernel
from sim.economy import market_memory_offers, rule_sets
from sim.economy.price_step import PRICE_MOVE_LIMIT_PER_YEAR

NAN = float("nan")
OLD, BEST_BID, SHARE = 2.0, 4000.0, 0.3       # a need's only good: its buyers would pay thousands of times its price


def remembered(bid_quote_limit, old=OLD):
    """The kernel's signal for one market that had funded bids, nothing on offer and no making cost known."""
    one = lambda value, kind=np.float64: np.array([value], dtype=kind)
    signal, kind, _from_trade = kernel.signals(
        one(old), one(False, np.bool_), one(10.0), one(0, np.int64), one(0.0), one(NAN), one(0.0), one(NAN), one(0, np.int64),
        one(True, np.bool_), one(0, np.int64), one(NAN), one(True, np.bool_), one(BEST_BID), 0.5, 0.5, SHARE, 0.3, bid_quote_limit)
    return float(signal[0]), int(kind[0])


class TheKernelsSignal(unittest.TestCase):
    def test_with_no_limit_the_memory_moves_its_share_of_the_way_to_the_bid(self):
        signal, kind = remembered(-1.0)
        self.assertAlmostEqual(signal, OLD + SHARE * (BEST_BID - OLD))
        self.assertEqual(kind, kernel.BEST_UNFILLED_BID)

    def test_with_a_limit_the_bid_is_read_no_further_than_a_years_move_above_the_price_remembered(self):
        signal, kind = remembered(0.25)
        self.assertAlmostEqual(signal, OLD + SHARE * (OLD * 1.25 - OLD))
        self.assertEqual(kind, kernel.BEST_UNFILLED_BID)

    def test_a_market_that_remembered_nothing_takes_the_bid(self):
        signal, _kind = remembered(0.25, old=NAN)
        self.assertEqual(signal, BEST_BID)


class ThePlainRules(unittest.TestCase):
    def test_as_bid_leaves_the_bid(self):
        self.assertEqual(market_memory_offers.bid_quote_as_bid(BEST_BID, OLD), BEST_BID)

    def test_within_a_years_move_holds_it_to_the_limit_above_the_old_price(self):
        self.assertAlmostEqual(market_memory_offers.bid_quote_within_a_years_move(BEST_BID, OLD), OLD * (1.0 + PRICE_MOVE_LIMIT_PER_YEAR))

    def test_a_bid_near_the_old_price_stands(self):
        self.assertEqual(market_memory_offers.bid_quote_within_a_years_move(2.2, OLD), 2.2)

    def test_nothing_remembered_leaves_the_bid(self):
        self.assertEqual(market_memory_offers.bid_quote_within_a_years_move(BEST_BID, None), BEST_BID)


class RuleSets(unittest.TestCase):
    def test_the_search_set_remembers_the_bid_and_the_clearing_set_holds_it_to_a_years_move(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].bid_quote_remembered, market_memory_offers.bid_quote_as_bid)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].bid_quote_remembered, market_memory_offers.bid_quote_within_a_years_move)


if __name__ == "__main__":
    unittest.main()

"""households_store: how far a holder moves its store of wealth toward the store it wants in a year. The search rules trade nothing
inside a band and the whole gap outside it; the clearing rules a share of the gap every year. The plain rules. No game."""

QUICK_TOPIC = True

import unittest

from sim.economy import durable_stock, households_store, rule_sets
from sim.economy.households_store import STORE_REBALANCE_BAND, store_excess_offered, store_spend

SHARE = 0.4


class StoreSpendBeyondABand(unittest.TestCase):
    def test_nothing_while_the_store_is_within_the_band_of_the_target(self):
        self.assertEqual(store_spend(100.0 * (1.0 - STORE_REBALANCE_BAND) + 1.0, 100.0, 1000.0), 0.0)

    def test_the_whole_gap_once_it_is_under_the_band(self):
        self.assertAlmostEqual(store_spend(100.0 * (1.0 - STORE_REBALANCE_BAND) - 1.0, 100.0, 1000.0), 100.0 * STORE_REBALANCE_BAND + 1.0)

    def test_a_unit_of_store_either_side_of_the_band_switches_the_whole_gap(self):
        edge = 100.0 * (1.0 - STORE_REBALANCE_BAND)
        self.assertGreater(store_spend(edge - 0.01, 100.0, 1000.0) - store_spend(edge + 0.01, 100.0, 1000.0), 19.0)


class StoreSpendByAShare(unittest.TestCase):
    def test_a_share_of_what_it_holds_short_of_its_target(self):
        self.assertAlmostEqual(store_spend(70.0, 100.0, 1000.0, SHARE), 12.0)

    def test_a_small_change_in_what_it_holds_makes_a_small_change_in_what_it_buys(self):
        self.assertAlmostEqual(store_spend(79.99, 100.0, 1000.0, SHARE) - store_spend(80.01, 100.0, 1000.0, SHARE), 0.02 * SHARE)

    def test_nothing_at_or_above_the_target_and_never_more_than_the_pot(self):
        self.assertEqual(store_spend(100.0, 100.0, 1000.0, SHARE), 0.0)
        self.assertEqual(store_spend(130.0, 100.0, 1000.0, SHARE), 0.0)
        self.assertEqual(store_spend(0.0, 100.0, 5.0, SHARE), 5.0)

    def test_year_after_year_the_gap_shrinks_by_the_share(self):
        held, gaps = 0.0, []
        for _year in range(4):
            held += store_spend(held, 100.0, 1000.0, SHARE)
            gaps.append(100.0 - held)
        for earlier, later in zip(gaps, gaps[1:]):
            self.assertAlmostEqual(later / earlier, 1.0 - SHARE)


class StoreExcessOffered(unittest.TestCase):
    def test_beyond_a_band_all_that_is_held_over_the_target_and_the_band(self):
        self.assertEqual(store_excess_offered(110.0, 100.0), 0.0)
        self.assertAlmostEqual(store_excess_offered(130.0, 100.0), 130.0 - 100.0 * (1.0 + STORE_REBALANCE_BAND))

    def test_by_a_share_that_share_of_all_that_is_held_over_the_target(self):
        self.assertAlmostEqual(store_excess_offered(110.0, 100.0, SHARE), 4.0)
        self.assertEqual(store_excess_offered(90.0, 100.0, SHARE), 0.0)


class Rules(unittest.TestCase):
    def test_which_rule_each_set_runs_and_what_each_gives(self):
        self.assertIs(rule_sets.RULE_SETS["search"].store_gap_share, households_store.the_gap_beyond_a_band)
        self.assertIs(rule_sets.RULE_SETS["clearing"].store_gap_share, households_store.a_share_of_the_gap)
        self.assertIsNone(households_store.the_gap_beyond_a_band())
        self.assertEqual(households_store.a_share_of_the_gap(), durable_stock.DURABLE_GAP_CLOSED_SHARE)


if __name__ == "__main__":
    unittest.main()

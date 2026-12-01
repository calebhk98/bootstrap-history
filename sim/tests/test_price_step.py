"""price_step: a market's price moves to its clearing price, by no more than a year's limit either way."""

QUICK_TOPIC = True

import math
import unittest

from sim.economy import rule_sets
from sim.economy.price_step import PRICE_MOVE_LIMIT_PER_YEAR, from_a_share_of_the_clearing_price, within_a_years_move

LAST = 8.0
LIMIT = 0.25


class WithinAYearsMove(unittest.TestCase):
    def test_a_clearing_price_inside_the_band_is_the_years_price(self):
        self.assertEqual(within_a_years_move(9.0, LAST, LIMIT), 9.0)
        self.assertEqual(within_a_years_move(7.0, LAST, LIMIT), 7.0)

    def test_a_clearing_price_above_the_band_is_held_to_the_limit_above_last_years(self):
        self.assertAlmostEqual(within_a_years_move(800.0, LAST, LIMIT), LAST * (1.0 + LIMIT))

    def test_a_clearing_price_under_the_band_is_held_to_the_same_factor_under_last_years(self):
        self.assertAlmostEqual(within_a_years_move(0.008, LAST, LIMIT), LAST / (1.0 + LIMIT))

    def test_a_rise_and_a_fall_at_the_limit_undo_each_other(self):
        risen = within_a_years_move(math.inf, LAST, LIMIT)
        self.assertAlmostEqual(within_a_years_move(0.0, risen, LIMIT), LAST)

    def test_a_market_with_no_price_yet_takes_the_clearing_price(self):
        self.assertEqual(within_a_years_move(800.0, None, LIMIT), 800.0)
        self.assertEqual(within_a_years_move(800.0, math.nan, LIMIT), 800.0)
        self.assertEqual(within_a_years_move(800.0, 0.0, LIMIT), 800.0)

    def test_no_clearing_price_gives_none(self):
        self.assertIsNone(within_a_years_move(None, LAST, LIMIT))

    def test_the_limit_defaults_to_the_declared_one(self):
        self.assertAlmostEqual(within_a_years_move(800.0, LAST), LAST * (1.0 + PRICE_MOVE_LIMIT_PER_YEAR))


class FromNoLessThanAShareOfTheClearingPrice(unittest.TestCase):
    def test_a_clearing_price_within_reach_moves_as_within_a_years_move(self):
        # up to the limit's reciprocal times last year's price the band is measured from last year's price alone
        for clearing in (9.0, 7.0, 12.0, 15.9, 31.9, 0.008):
            self.assertEqual(from_a_share_of_the_clearing_price(clearing, LAST, LIMIT), within_a_years_move(clearing, LAST, LIMIT))

    def test_a_clearing_price_far_above_is_approached_from_the_limits_share_of_it(self):
        # the band is measured from a quarter of 800, not from 8
        self.assertAlmostEqual(from_a_share_of_the_clearing_price(800.0, LAST, LIMIT), 800.0 * LIMIT * (1.0 + LIMIT))

    def test_a_price_of_next_to_nothing_leaves_it_in_one_year(self):
        self.assertAlmostEqual(from_a_share_of_the_clearing_price(2.0, 1e-9, LIMIT), 2.0 * LIMIT * (1.0 + LIMIT))

    def test_the_gap_to_a_clearing_price_that_stays_put_shrinks_every_year_and_is_never_overshot(self):
        price, gaps = 1e-9, []
        for _year in range(12):
            price = from_a_share_of_the_clearing_price(2.0, price, LIMIT)
            self.assertLessEqual(price, 2.0)
            gaps.append(2.0 - price)
        self.assertTrue(all(later < earlier or later == 0.0 for earlier, later in zip(gaps, gaps[1:])))
        self.assertEqual(gaps[-1], 0.0)

    def test_a_fall_is_held_as_within_a_years_move_holds_it(self):
        self.assertAlmostEqual(from_a_share_of_the_clearing_price(0.0, LAST, LIMIT), LAST / (1.0 + LIMIT))

    def test_a_market_with_no_price_yet_takes_the_clearing_price(self):
        self.assertEqual(from_a_share_of_the_clearing_price(800.0, None, LIMIT), 800.0)
        self.assertEqual(from_a_share_of_the_clearing_price(800.0, 0.0, LIMIT), 800.0)

    def test_no_clearing_price_gives_none(self):
        self.assertIsNone(from_a_share_of_the_clearing_price(None, LAST, LIMIT))

    def test_an_endless_clearing_price_is_held_to_the_limit(self):
        self.assertAlmostEqual(from_a_share_of_the_clearing_price(math.inf, LAST, LIMIT), LAST * (1.0 + LIMIT))


class RuleSets(unittest.TestCase):
    def test_the_search_set_holds_to_last_years_price_and_the_clearing_set_measures_from_a_share_of_the_clearing_price(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].years_price_move, within_a_years_move)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].years_price_move, from_a_share_of_the_clearing_price)


if __name__ == "__main__":
    unittest.main()

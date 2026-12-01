"""price_step: a market's price moves to its clearing price, by no more than a year's limit either way."""

QUICK_TOPIC = True

import math
import unittest

from sim.economy import rule_sets
from sim.economy.price_step import NEXT_TO_NOTHING_SHARE, PRICE_MOVE_LIMIT_PER_YEAR, from_next_to_nothing, within_a_years_move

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


class FromNextToNothing(unittest.TestCase):
    def test_a_price_that_is_a_price_moves_as_within_a_years_move_however_far_the_clearing_price(self):
        for clearing in (9.0, 7.0, 12.0, 31.9, 800.0, 8.0e5, 0.008):
            self.assertEqual(from_next_to_nothing(clearing, LAST, LIMIT), within_a_years_move(clearing, LAST, LIMIT))

    def test_a_price_of_next_to_nothing_enters_at_the_limits_share_of_the_clearing_price(self):
        self.assertAlmostEqual(from_next_to_nothing(2.0, 1e-9, LIMIT), 2.0 * LIMIT)

    def test_next_to_nothing_is_under_the_declared_share_of_the_clearing_price(self):
        just_a_price = 2.0 * NEXT_TO_NOTHING_SHARE * 1.01
        self.assertAlmostEqual(from_next_to_nothing(2.0, just_a_price, LIMIT), just_a_price * (1.0 + LIMIT))
        self.assertAlmostEqual(from_next_to_nothing(2.0, just_a_price / 1.02, LIMIT), 2.0 * LIMIT)

    def test_the_clearing_price_is_read_no_higher_than_what_the_buyers_bids_are_worth(self):
        # almost nothing on offer puts the clearing price a million times up; the bids are worth three at most
        self.assertAlmostEqual(from_next_to_nothing(8.0e7, 1e-9, LIMIT, worth=3.0), 3.0 * LIMIT)

    def test_an_ordinary_price_is_not_next_to_nothing_because_almost_nothing_is_on_offer(self):
        self.assertAlmostEqual(from_next_to_nothing(8.0e7, LAST, LIMIT, worth=24.0), LAST * (1.0 + LIMIT))

    def test_with_no_bid_naming_a_worth_a_price_is_never_read_as_next_to_nothing(self):
        self.assertAlmostEqual(from_next_to_nothing(8.0e7, LAST, LIMIT, worth=math.inf), LAST * (1.0 + LIMIT))

    def test_within_a_years_move_takes_the_worth_and_ignores_it(self):
        self.assertEqual(within_a_years_move(800.0, LAST, LIMIT, worth=3.0), within_a_years_move(800.0, LAST, LIMIT))

    def test_the_gap_to_a_clearing_price_that_stays_put_shrinks_every_year_and_is_never_overshot(self):
        price, gaps = 1e-9, []
        for _year in range(12):
            price = from_next_to_nothing(2.0, price, LIMIT)
            self.assertLessEqual(price, 2.0)
            gaps.append(2.0 - price)
        self.assertTrue(all(later < earlier or later == 0.0 for earlier, later in zip(gaps, gaps[1:])))
        self.assertEqual(gaps[-1], 0.0)

    def test_a_fall_is_held_as_within_a_years_move_holds_it(self):
        self.assertAlmostEqual(from_next_to_nothing(0.0, LAST, LIMIT), LAST / (1.0 + LIMIT))

    def test_a_market_with_no_price_yet_takes_the_clearing_price(self):
        self.assertEqual(from_next_to_nothing(800.0, None, LIMIT), 800.0)
        self.assertEqual(from_next_to_nothing(800.0, 0.0, LIMIT), 800.0)

    def test_no_clearing_price_gives_none(self):
        self.assertIsNone(from_next_to_nothing(None, LAST, LIMIT))

    def test_an_endless_clearing_price_is_held_to_the_limit(self):
        self.assertAlmostEqual(from_next_to_nothing(math.inf, LAST, LIMIT), LAST * (1.0 + LIMIT))


class RuleSets(unittest.TestCase):
    def test_the_search_set_holds_to_last_years_price_and_the_clearing_set_lifts_a_price_of_next_to_nothing(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].years_price_move, within_a_years_move)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].years_price_move, from_next_to_nothing)


if __name__ == "__main__":
    unittest.main()

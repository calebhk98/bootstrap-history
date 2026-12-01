"""merchant_route_shares: how a merchant shares its cargo over the routes that pay. Under the search rules the best route takes its room,
then the next, while coin remains; under the clearing rules each route carries in proportion to what it pays, so a small change in
prices moves a small part of the cargo. Written-out slots: slot 0 is a source, slots 1 and 2 are two markets, slot 3 a second source."""

QUICK_TOPIC = True

import unittest

import numpy as np

from sim.economy import rule_sets
from sim.economy.merchant_route_shares import best_first, by_what_each_pays

OWN, GROUP, SOURCE = 0.3, 2.0, 1.0       # a merchant's share of a market, all merchants' share, their share of what a source sells
FULL = 0.05                              # the gain over outlay at which a route's room is filled


def sized(rule, returns, coin, destinations=(1, 2), sources=(0, 0), outlays=(2.0, 2.0), volumes=(1000.0, 100.0, 100.0, 1000.0), held=None,
          own_into=None):
    slots = len(volumes)
    arrays = [np.zeros(slots) if given is None else np.array(given, float) for given in (held, own_into, None, None)]
    quantities = rule(np.array(destinations), np.array(sources), np.array(outlays, float), np.array(returns, float), coin,
                      np.array(volumes, float), arrays[0], arrays[1], arrays[2], arrays[3], OWN, GROUP, SOURCE, FULL)
    return quantities.tolist(), arrays


class BestFirst(unittest.TestCase):
    def test_the_first_row_takes_its_room_and_the_next_what_coin_is_left(self):
        quantities, _arrays = sized(best_first, [0.2, 0.19], 80.0)
        self.assertEqual(quantities, [30.0, 10.0])

    def test_two_rows_that_swap_places_swap_the_cargo(self):
        self.assertEqual(sized(best_first, [0.2, 0.19], 60.0)[0], [30.0, 0.0])
        self.assertEqual(sized(best_first, [0.19, 0.2], 60.0, destinations=(2, 1))[0], [30.0, 0.0])


class ByWhatEachPays(unittest.TestCase):
    def test_a_route_that_pays_the_full_gain_or_more_fills_its_room(self):
        self.assertEqual(sized(by_what_each_pays, [0.05, 0.2], 1000.0)[0], [30.0, 30.0])

    def test_a_route_that_pays_less_carries_in_proportion_and_one_that_barely_pays_barely_anything(self):
        quantities, _arrays = sized(by_what_each_pays, [0.025, 0.0005], 1000.0)
        self.assertAlmostEqual(quantities[0], 15.0)
        self.assertAlmostEqual(quantities[1], 0.3)

    def test_a_small_change_in_what_two_routes_pay_moves_a_small_part_of_the_cargo(self):
        one, _arrays = sized(by_what_each_pays, [0.040, 0.039], 1000.0)
        other, _arrays = sized(by_what_each_pays, [0.039, 0.040], 1000.0)
        self.assertAlmostEqual(abs(one[0] - other[0]), 30.0 * 0.001 / FULL)
        self.assertAlmostEqual(abs(one[1] - other[1]), 30.0 * 0.001 / FULL)

    def test_coin_too_short_for_all_of_it_is_shared_in_proportion(self):
        quantities, _arrays = sized(by_what_each_pays, [0.05, 0.025], 45.0)
        self.assertAlmostEqual(quantities[0], 15.0)
        self.assertAlmostEqual(quantities[1], 7.5)
        self.assertAlmostEqual(sum(quantity * 2.0 for quantity in quantities), 45.0)

    def test_two_sources_into_one_market_share_its_room_by_what_each_wants(self):
        quantities, _arrays = sized(by_what_each_pays, [0.05, 0.025], 1000.0, destinations=(1, 1), sources=(0, 3))
        self.assertAlmostEqual(quantities[0], 20.0)
        self.assertAlmostEqual(quantities[1], 10.0)

    def test_what_a_source_sells_bounds_what_leaves_it(self):
        quantities, _arrays = sized(by_what_each_pays, [0.05, 0.05], 1000.0, volumes=(40.0, 100.0, 100.0, 1000.0))
        self.assertAlmostEqual(quantities[0], 20.0)
        self.assertAlmostEqual(quantities[1], 20.0)

    def test_stock_held_in_a_market_and_cargo_already_bound_for_it_take_up_its_room(self):
        quantities, _arrays = sized(by_what_each_pays, [0.05, 0.05], 1000.0, held=(0.0, 10.0, 0.0, 0.0), own_into=(0.0, 0.0, 25.0, 0.0))
        self.assertAlmostEqual(quantities[0], 20.0)
        self.assertAlmostEqual(quantities[1], 5.0)

    def test_no_coin_or_no_room_bids_for_nothing(self):
        self.assertEqual(sized(by_what_each_pays, [0.05, 0.05], 0.0)[0], [0.0, 0.0])
        self.assertEqual(sized(by_what_each_pays, [0.05, 0.05], 1000.0, held=(0.0, 30.0, 45.0, 0.0))[0], [0.0, 0.0])

    def test_what_is_bid_for_is_added_to_the_commitments(self):
        quantities, (_held, own_into, group_into, group_out) = sized(by_what_each_pays, [0.05, 0.025], 1000.0)
        self.assertEqual(own_into.tolist(), [0.0, quantities[0], quantities[1], 0.0])
        self.assertEqual(group_into.tolist(), [0.0, quantities[0], quantities[1], 0.0])
        self.assertAlmostEqual(group_out[0], quantities[0] + quantities[1])

    def test_no_rows_give_no_cargo(self):
        quantities, _arrays = sized(by_what_each_pays, [], 100.0, destinations=(), sources=(), outlays=())
        self.assertEqual(quantities, [])


class Rules(unittest.TestCase):
    def test_which_rule_each_set_runs(self):
        self.assertIs(rule_sets.RULE_SETS["search"].merchant_cargo_by_route, best_first)
        self.assertIs(rule_sets.RULE_SETS["clearing"].merchant_cargo_by_route, by_what_each_pays)


if __name__ == "__main__":
    unittest.main()

"""plot_spare: what a household's plot makes besides its crop (the straw of its grain) is kept, offered and, unsold, left."""

QUICK_TOPIC = True

import types
import unittest

from sim.economy import plot_spare, rule_sets
from sim.economy.households_cohort import Cohort
from sim.economy.households_own import own_production
from sim.economy.types import EDGE_PRODUCTION, EDGE_SPOILAGE, Recipe

GRAIN = Recipe("grow_grain", {"grain": 10.0, "straw": 15.0}, {}, {"hand": 4.0})
GARDEN = Recipe("grow_greens", {"greens": 30.0, "grain": 1.0}, {}, {"hand": 4.0})
OPTIONS = {"food": [(0.4, "grow_grain", "grain", 1.0)]}      # four hours make ten units: 0.4 an hour a unit
BASKET = types.SimpleNamespace(needs=[types.SimpleNamespace(need_id="food", subsistence_per_person=1.0, goods=(("grain", 1.0),))])
LAND = {"grow_grain": 2.0}
PEOPLE = Cohort("household:t:0", "t", 0, 10.0, 5.0, 0.0, own_plan_by_need={"food": 10.0})


class MadeBeside(unittest.TestCase):
    def test_each_other_output_in_the_measure_the_recipe_gives_it(self):
        self.assertEqual(plot_spare.made_beside(GRAIN, "grain", 4.0, frozenset({"grain"})), {"straw": 6.0})

    def test_a_good_grown_for_a_need_is_not_counted_as_made_beside(self):
        self.assertEqual(plot_spare.made_beside(GARDEN, "greens", 60.0, frozenset({"greens", "grain"})), {})

    def test_nothing_grown_makes_nothing_beside(self):
        self.assertEqual(plot_spare.made_beside(GRAIN, "grain", 0.0, frozenset({"grain"})), {})

    def test_a_recipe_that_does_not_make_the_good_makes_nothing_beside(self):
        self.assertEqual(plot_spare.made_beside(GRAIN, "greens", 4.0, frozenset()), {})


class GoodsBeside(unittest.TestCase):
    def test_the_outputs_of_the_crops_grown_that_serve_no_need_the_plot_grows_for(self):
        options = {"food": [(0.4, "grow_grain", "grain", 1.0), (0.2, "grow_greens", "greens", 0.1)]}
        self.assertEqual(plot_spare.goods_beside(options, {"grow_grain": GRAIN, "grow_greens": GARDEN}), ("straw",))

    def test_no_options_no_goods(self):
        self.assertEqual(plot_spare.goods_beside({}, {"grow_grain": GRAIN}), ())


class Offers(unittest.TestCase):
    def test_everything_held_is_offered_with_nothing_held_back(self):
        offers = plot_spare.offers("household:t:0", "t", {"straw": 40.0, "chaff": 0.0}, lambda good: "area:" + good)
        self.assertEqual(len(offers), 1)
        offer = offers[0]
        self.assertEqual((offer.seller, offer.good, offer.area, offer.tile, offer.quantity, offer.reservation_price),
                         ("household:t:0", "straw", "area:straw", "t", 40.0, 0.0))


class LeftUnsold(unittest.TestCase):
    def test_what_is_still_held_leaves_the_book(self):
        moves = plot_spare.left_unsold("household:t:0", "t", {"straw": 12.5, "chaff": 0.0})
        self.assertEqual(len(moves), 1)
        move = moves[0]
        self.assertEqual((move.giver, move.receiver, move.good, move.tile, move.quantity), ("household:t:0", EDGE_SPOILAGE, "straw", "t", 12.5))


class OwnProduction(unittest.TestCase):
    def test_the_crops_straw_is_booked_with_it_when_asked(self):
        moves, grown, _units = own_production(PEOPLE, 1000.0, OPTIONS, {"grow_grain": GRAIN}, 1.0, BASKET, LAND, 100.0, with_what_is_made_beside=True)
        booked = {move.good: move.quantity for move in moves}
        self.assertAlmostEqual(booked["grain"], 10.0)
        self.assertAlmostEqual(booked["straw"], 15.0)
        self.assertTrue(all(move.giver == EDGE_PRODUCTION and move.receiver == PEOPLE.agent_id for move in moves))
        self.assertEqual(sorted(grown), ["grain"])        # what is made beside the crop feeds nobody

    def test_only_the_crop_is_booked_otherwise(self):
        moves, _grown, _units = own_production(PEOPLE, 1000.0, OPTIONS, {"grow_grain": GRAIN}, 1.0, BASKET, LAND, 100.0)
        self.assertEqual([move.good for move in moves], ["grain"])


class MadeByPlots(unittest.TestCase):
    def test_the_runs_each_plots_hours_work_make_the_other_outputs_at_the_plots_yield(self):
        # eight hours are two runs of grain, each making fifteen of straw; the second plot yields half as much
        hours = {"household:t:0": {"grow_grain": 8.0}, "household:u:0": {"grow_grain": 4.0}}
        made = plot_spare.made_by_plots(hours, {"grow_grain": GRAIN}, frozenset({"grain"}), {"household:t:0": 1.0, "household:u:0": 0.5}.get)
        self.assertEqual(made, {"straw": 2.0 * 15.0 + 1.0 * 15.0 * 0.5})

    def test_a_good_grown_for_a_need_is_left_out(self):
        made = plot_spare.made_by_plots({"household:t:0": {"grow_greens": 4.0}}, {"grow_greens": GARDEN}, frozenset({"greens", "grain"}), lambda _cohort: 1.0)
        self.assertEqual(made, {})

    def test_no_plot_hours_make_nothing(self):
        self.assertEqual(plot_spare.made_by_plots({}, {"grow_grain": GRAIN}, frozenset({"grain"}), lambda _cohort: 1.0), {})


class RuleSets(unittest.TestCase):
    def test_the_search_set_leaves_it_on_the_field_and_the_clearing_set_keeps_and_offers_it(self):
        self.assertFalse(rule_sets.RULE_SETS[rule_sets.SEARCH].plot_keeps_what_it_makes_beside())
        self.assertTrue(rule_sets.RULE_SETS[rule_sets.CLEARING].plot_keeps_what_it_makes_beside())


if __name__ == "__main__":
    unittest.main()

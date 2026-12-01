"""labour_ask_floor.worth_on_the_plot_per_worker_year: the wage floor of a worker whose household has a plot is what
his hours would add there, whatever its needs cost."""

QUICK_TOPIC = True

import unittest

from sim.economy import rule_sets
from sim.economy.labour_ask_floor import (plot_return_per_hour, survival_cost_per_worker_year, wage_floor_per_worker_year,
                                          worth_on_the_plot_per_worker_year)
from sim.world.need_basket import NeedSpec, PricedNeed

FOOD = PricedNeed(NeedSpec("food", 10.0, 1.0, (("grain", 1.0),)), 2.0, (("grain", 2.0, 1.0, 1.0),))
FUEL = PricedNeed(NeedSpec("warmth", 1.0, 1.0, (("wood", 1.0),)), 400.0, (("wood", 400.0, 1.0, 1.0),))      # a cold tile: dear to keep warm
OPTIONS = {"food": [(5.0, "grow_grain", "grain", 1.0)]}       # five hours a need unit at fertility one
HECTARES = {"grow_grain": 0.01}
HOURS, PEOPLE = 1000.0, 2.0


class WorthOnThePlot(unittest.TestCase):
    def test_a_household_with_a_plot_asks_what_the_years_hours_would_add_on_it(self):
        expected = plot_return_per_hour([FOOD, FUEL], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES) * HOURS
        self.assertGreater(expected, 0.0)
        self.assertAlmostEqual(worth_on_the_plot_per_worker_year([FOOD, FUEL], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES), expected)

    def test_needs_that_cost_more_than_the_plot_gives_do_not_raise_it(self):
        # the classical floor is the survival cost here; a hungry household still takes a wage above what its plot adds
        survival = survival_cost_per_worker_year([FOOD, FUEL], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES)
        classical = wage_floor_per_worker_year([FOOD, FUEL], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES)
        alone = worth_on_the_plot_per_worker_year([FOOD, FUEL], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES)
        self.assertAlmostEqual(classical, survival)
        self.assertLess(alone, classical)

    def test_a_household_whose_plot_adds_nothing_keeps_the_classical_floor(self):
        # no fertility: nothing to dig for, and a floor of nothing is no floor
        self.assertEqual(worth_on_the_plot_per_worker_year([FOOD, FUEL], OPTIONS, 0.0, HOURS, PEOPLE, HECTARES),
                         wage_floor_per_worker_year([FOOD, FUEL], OPTIONS, 0.0, HOURS, PEOPLE, HECTARES))

    def test_the_states_share_of_the_harvest_lowers_it_as_it_lowers_the_plots_return(self):
        taxed = worth_on_the_plot_per_worker_year([FOOD], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES, None, {"grain": 0.5})
        free = worth_on_the_plot_per_worker_year([FOOD], OPTIONS, 1.0, HOURS, PEOPLE, HECTARES)
        self.assertLess(taxed, free)


class RuleSets(unittest.TestCase):
    def test_the_search_set_keeps_the_classical_floor_and_the_clearing_set_asks_the_plots_worth(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].wage_floor_of_a_worker, wage_floor_per_worker_year)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].wage_floor_of_a_worker, worth_on_the_plot_per_worker_year)


if __name__ == "__main__":
    unittest.main()

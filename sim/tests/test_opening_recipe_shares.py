"""How the opening shares a good between the recipes that make it: the cheapest alone under the search rules, each by
how often one of its workplaces is the cheapest under the clearing rules."""

QUICK_TOPIC = True

import math
import random
import unittest
from statistics import NormalDist

import numpy as np

from sim.economy import opening_recipe_shares, opening_runs, opening_runs_pack, sites
from sim.economy.producers import COST_SPREAD_WITHIN_PRODUCER
from sim.economy.types import Recipe
from sim.tests.test_opening_runs_kernel import random_system

SPREAD = 0.3


class SharedByCost(unittest.TestCase):
    def test_the_shares_add_to_one(self):
        self.assertAlmostEqual(sum(opening_recipe_shares.shared_by_cost((2.0, 2.4, 5.0), SPREAD)), 1.0)

    def test_the_cheaper_recipe_makes_more(self):
        cheap, dear = opening_recipe_shares.shared_by_cost((2.0, 2.4), SPREAD)
        self.assertGreater(cheap, dear)
        self.assertGreater(dear, 0.0)

    def test_equal_costs_share_alike(self):
        first, second, third = opening_recipe_shares.shared_by_cost((3.0, 3.0, 3.0), SPREAD)
        self.assertAlmostEqual(first, 1.0 / 3.0, places=6)
        self.assertAlmostEqual(second, third, places=9)

    def test_two_recipes_share_as_two_lognormal_costs_compare(self):
        # the chance a workplace of the first is cheaper than one of the second, both spread alike about their recipe's cost
        cheap, _dear = opening_recipe_shares.shared_by_cost((2.0, 2.4), SPREAD)
        self.assertAlmostEqual(cheap, NormalDist().cdf(math.log(2.4 / 2.0) / (SPREAD * math.sqrt(2.0))), places=4)

    def test_a_recipe_many_spreads_dearer_makes_next_to_nothing(self):
        _cheap, dear = opening_recipe_shares.shared_by_cost((1.0, 20.0), SPREAD)
        self.assertLess(dear, 1e-6)

    def test_one_recipe_makes_all(self):
        self.assertEqual(opening_recipe_shares.shared_by_cost((2.0,), SPREAD), (1.0,))

    def test_recipes_that_cost_nothing_share_the_good_between_them(self):
        self.assertEqual(opening_recipe_shares.shared_by_cost((0.0, 0.0, 2.0), SPREAD), (0.5, 0.5, 0.0))

    def test_the_spread_is_the_producers_own_when_none_is_given(self):
        self.assertEqual(opening_recipe_shares.shared_by_cost((2.0, 2.4)),
                         opening_recipe_shares.shared_by_cost((2.0, 2.4), COST_SPREAD_WITHIN_PRODUCER))


class CheapestTakesAll(unittest.TestCase):
    def test_names_no_shares(self):
        self.assertIsNone(opening_recipe_shares.cheapest_takes_all((2.0, 2.4)))


class InTurn(unittest.TestCase):
    def test_each_takes_its_part_of_what_those_before_it_left(self):
        turned = opening_recipe_shares.in_turn((0.6, 0.3, 0.1))
        self.assertAlmostEqual(turned[0], 0.6)
        self.assertAlmostEqual(turned[1], 0.75)
        self.assertAlmostEqual(turned[2], 1.0)

    def test_a_recipe_with_no_share_takes_nothing_in_its_turn_unless_it_is_the_last(self):
        self.assertEqual(opening_recipe_shares.in_turn((1.0, 0.0)), (1.0, 1.0))
        self.assertEqual(opening_recipe_shares.in_turn((0.0, 1.0)), (0.0, 1.0))


def two_makers():
    return {"plough": Recipe("plough", {"grain": 1.0}, {}, {"labour": 1.0}), "hoe": Recipe("hoe", {"grain": 1.0}, {}, {"labour": 2.0})}


class RequiredRunsWithShares(unittest.TestCase):
    def test_a_good_is_split_between_its_recipes_by_their_shares(self):
        runs = opening_runs.required_runs({"tile": {"grain": 100.0}}, {"grain": ["plough", "hoe"]}, two_makers(),
                                          shares={"grain": opening_recipe_shares.in_turn((0.8, 0.2))})
        self.assertAlmostEqual(runs["plough"], 80.0)
        self.assertAlmostEqual(runs["hoe"], 20.0)

    def test_what_a_capped_recipe_cannot_make_passes_to_the_next(self):
        runs = opening_runs.required_runs({"tile": {"grain": 100.0}}, {"grain": ["plough", "hoe"]}, two_makers(), {"plough": 30.0},
                                          shares={"grain": opening_recipe_shares.in_turn((0.8, 0.2))})
        self.assertAlmostEqual(runs["plough"], 30.0)
        self.assertAlmostEqual(runs["hoe"], 70.0)

    def test_with_no_shares_the_cheapest_makes_all(self):
        runs = opening_runs.required_runs({"tile": {"grain": 100.0}}, {"grain": ["plough", "hoe"]}, two_makers())
        self.assertAlmostEqual(runs["plough"], 100.0)
        self.assertAlmostEqual(runs.get("hoe", 0.0), 0.0)


class ChooseRecipesWithAShareRule(unittest.TestCase):
    def test_the_dearer_recipe_gets_runs_under_the_share_rule_and_none_without(self):
        prices, wages = {"grain": 3.0}, {"labour": 1.0}
        _ranked, alone = opening_runs.choose_recipes({"tile": {"grain": 100.0}}, two_makers(), prices, wages, 0.05)
        _ranked, shared = opening_runs.choose_recipes({"tile": {"grain": 100.0}}, two_makers(), prices, wages, 0.05,
                                                      share_rule=lambda costs: opening_recipe_shares.shared_by_cost(costs, 1.0))
        self.assertAlmostEqual(alone.get("hoe", 0.0), 0.0)
        self.assertGreater(shared["hoe"], 1.0)
        self.assertAlmostEqual(shared["hoe"] + shared["plough"], 100.0)


class KernelAgreesOnShares(unittest.TestCase):
    def test_the_packed_solver_finds_the_runs_the_fixed_point_finds_with_shares(self):
        rng = random.Random(11)
        compared = 0
        for _case in range(30):
            recipes, prices, wages, limits, yields, final = random_system(rng)
            ceilings = opening_runs.run_ceilings(recipes, sites.limits_by_recipe(limits))
            ranked, shares = opening_runs.ranked_and_shares(recipes, prices, wages, 0.05, None, yields,
                                                            lambda costs: opening_recipe_shares.shared_by_cost(costs, 1.0))
            main = opening_runs.main_outputs(recipes, prices)
            expected = opening_runs.required_runs(final, ranked, recipes, ceilings, yields, main, shares)
            solver = opening_runs_pack.RunSolver(recipes, ranked, ceilings, yields, main, wages, shares)
            totals = opening_runs.national_totals(final)
            goods = sorted(totals)
            vector = solver.national_vector(solver.mapping(goods), np.array([totals[good] for good in goods]))
            found = solver.runs_by_recipe(solver.runs(vector))
            for recipe_id in sorted(set(expected) | set(found)):
                self.assertAlmostEqual(found.get(recipe_id, 0.0), expected.get(recipe_id, 0.0),
                                       delta=1e-6 * max(1.0, abs(expected.get(recipe_id, 0.0))), msg=recipe_id)
                compared += 1
        self.assertGreater(compared, 100)


if __name__ == "__main__":
    unittest.main()

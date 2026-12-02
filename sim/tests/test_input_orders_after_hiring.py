"""input_orders_after_hiring: a producer's input orders re-sized to the runs its hired hours make."""

QUICK_TOPIC = True

import unittest

import numpy as np

from sim.economy import input_orders_after_hiring as orders
from sim.economy import rule_sets


class RunsTheHoursMake(unittest.TestCase):
    def test_the_runs_the_hired_hours_staff(self):
        self.assertEqual(orders.runs_the_hours_make(10.0, 20.0, 14.0), 14.0)
        self.assertEqual(orders.runs_the_hours_make(10.0, 20.0, 6.0), 6.0)

    def test_no_more_than_the_most_the_schedule_would_staff(self):
        self.assertEqual(orders.runs_the_hours_make(10.0, 12.0, 14.0), 12.0)

    def test_a_recipe_that_hires_no_hours_keeps_the_runs_the_plan_ordered_for(self):
        self.assertEqual(orders.runs_the_hours_make(10.0, 20.0, None), 10.0)

    def test_no_hours_hired_make_no_runs(self):
        self.assertEqual(orders.runs_the_hours_make(10.0, 20.0, 0.0), 0.0)


class ResizedQuantities(unittest.TestCase):
    def resized(self, quantity, stock, ordered, to_make):
        return orders.resized_quantities(np.array([quantity]), np.array([stock]), np.array([ordered]), np.array([to_make]))[0]

    def test_more_runs_order_what_they_need_less_the_stock_held(self):
        # ten runs needed 700 and 300 in stock: 1000 in all, 100 a run; fourteen runs need 1400, less the 300 held
        self.assertAlmostEqual(self.resized(700.0, 300.0, 10.0, 14.0), 1400.0 - 300.0)

    def test_fewer_runs_order_less(self):
        self.assertAlmostEqual(self.resized(700.0, 300.0, 10.0, 6.0), 600.0 - 300.0)

    def test_runs_the_stock_covers_order_nothing(self):
        self.assertEqual(self.resized(700.0, 300.0, 10.0, 2.0), 0.0)

    def test_the_same_runs_leave_the_order(self):
        self.assertAlmostEqual(self.resized(700.0, 300.0, 10.0, 10.0), 700.0)

    def test_an_order_whose_plan_had_no_runs_is_left_as_it_is(self):
        self.assertEqual(self.resized(700.0, 300.0, 0.0, 5.0), 700.0)

    def test_each_order_is_resized_on_its_own_figures(self):
        found = orders.resized_quantities(np.array([700.0, 50.0]), np.array([300.0, 0.0]), np.array([10.0, 5.0]), np.array([14.0, 10.0]))
        self.assertAlmostEqual(found[0], 1100.0)
        self.assertAlmostEqual(found[1], 100.0)


class BudgetsByValue(unittest.TestCase):
    def test_an_owners_coin_is_split_over_its_orders_by_their_value(self):
        budgets = orders.budgets_by_value(np.array([30.0, 10.0, 5.0]), np.array([0, 0, 1]), np.array([200.0, 50.0]))
        self.assertAlmostEqual(budgets[0], 150.0)
        self.assertAlmostEqual(budgets[1], 50.0)
        self.assertAlmostEqual(budgets[2], 50.0)

    def test_the_budgets_of_an_owner_add_to_its_coin(self):
        budgets = orders.budgets_by_value(np.array([3.0, 4.0, 5.0]), np.array([0, 0, 0]), np.array([90.0]))
        self.assertAlmostEqual(budgets.sum(), 90.0)

    def test_orders_worth_nothing_get_nothing(self):
        budgets = orders.budgets_by_value(np.array([0.0, 0.0]), np.array([0, 0]), np.array([90.0]))
        self.assertEqual(budgets.tolist(), [0.0, 0.0])

    def test_an_owner_with_no_coin_or_a_debit_budgets_nothing(self):
        budgets = orders.budgets_by_value(np.array([3.0, 4.0]), np.array([0, 1]), np.array([0.0, -20.0]))
        self.assertEqual(budgets.tolist(), [0.0, 0.0])


class SpareWithinWorth(unittest.TestCase):
    def test_coin_enough_for_every_orders_worth_gives_each_its_cost_and_its_headroom_and_no_more(self):
        budgets = orders.spare_within_worth(np.array([30.0, 10.0]), np.array([5.0, 15.0]), np.array([0, 0]), np.array([100.0]))
        self.assertAlmostEqual(budgets[0], 35.0)
        self.assertAlmostEqual(budgets[1], 25.0)

    def test_coin_left_over_short_of_the_headroom_is_split_by_headroom(self):
        # 50 of coin over a cost of 40 leaves 10 for a headroom of 20: each order gets half its headroom
        budgets = orders.spare_within_worth(np.array([30.0, 10.0]), np.array([5.0, 15.0]), np.array([0, 0]), np.array([50.0]))
        self.assertAlmostEqual(budgets[0], 32.5)
        self.assertAlmostEqual(budgets[1], 17.5)

    def test_an_order_of_next_to_nothing_takes_next_to_nothing_of_the_coin(self):
        """Under `spare_by_worth` a lone order took all its owner's coin however small it was, so an input short by a
        rounding error left the owner nothing to bid for land with, and an input short by nothing left it everything."""
        budgets = orders.spare_within_worth(np.array([1e-12]), np.array([3e-12]), np.array([0]), np.array([1000.0]))
        self.assertLess(budgets[0], 1e-11)

    def test_coin_short_of_the_orders_cost_is_split_by_their_value(self):
        budgets = orders.spare_within_worth(np.array([30.0, 10.0]), np.array([5.0, 15.0]), np.array([0, 0]), np.array([20.0]))
        self.assertAlmostEqual(budgets[0], 15.0)
        self.assertAlmostEqual(budgets[1], 5.0)

    def test_orders_with_no_headroom_split_the_coin_left_over_by_value(self):
        budgets = orders.spare_within_worth(np.array([30.0, 10.0]), np.array([0.0, 0.0]), np.array([0, 0]), np.array([80.0]))
        self.assertEqual(budgets.tolist(), orders.budgets_by_value(np.array([30.0, 10.0]), np.array([0, 0]), np.array([80.0])).tolist())

    def test_each_owner_is_split_on_its_own(self):
        budgets = orders.spare_within_worth(np.array([30.0, 10.0, 5.0]), np.array([1.0, 1.0, 0.0]), np.array([0, 0, 1]), np.array([60.0, 50.0]))
        self.assertAlmostEqual(budgets[0], 31.0)
        self.assertAlmostEqual(budgets[1], 11.0)
        self.assertAlmostEqual(budgets[2], 50.0)

    def test_an_owner_with_no_coin_or_a_debit_budgets_nothing(self):
        budgets = orders.spare_within_worth(np.array([3.0, 4.0]), np.array([1.0, 1.0]), np.array([0, 1]), np.array([0.0, -20.0]))
        self.assertEqual(budgets.tolist(), [0.0, 0.0])


class SpareByWorth(unittest.TestCase):
    def test_each_order_has_its_cost_and_the_coin_left_over_goes_by_what_each_is_still_worth(self):
        # orders cost 30 and 10 of the owner's 100; of the 60 left, the second order has three times the first's headroom
        budgets = orders.spare_by_worth(np.array([30.0, 10.0]), np.array([5.0, 15.0]), np.array([0, 0]), np.array([100.0]))
        self.assertAlmostEqual(budgets[0], 30.0 + 15.0)
        self.assertAlmostEqual(budgets[1], 10.0 + 45.0)

    def test_an_order_that_costs_next_to_nothing_can_still_be_paid_for_at_its_worth(self):
        budgets = orders.spare_by_worth(np.array([40.0, 1e-9]), np.array([20.0, 20.0]), np.array([0, 0]), np.array([100.0]))
        self.assertAlmostEqual(budgets[1], 30.0, places=6)

    def test_the_budgets_of_an_owner_add_to_its_coin(self):
        budgets = orders.spare_by_worth(np.array([3.0, 4.0, 5.0]), np.array([1.0, 0.0, 2.0]), np.array([0, 0, 0]), np.array([90.0]))
        self.assertAlmostEqual(budgets.sum(), 90.0)

    def test_coin_short_of_the_orders_cost_is_split_by_their_value(self):
        budgets = orders.spare_by_worth(np.array([30.0, 10.0]), np.array([5.0, 15.0]), np.array([0, 0]), np.array([20.0]))
        self.assertAlmostEqual(budgets[0], 15.0)
        self.assertAlmostEqual(budgets[1], 5.0)

    def test_orders_with_no_headroom_split_the_coin_left_over_by_value(self):
        budgets = orders.spare_by_worth(np.array([30.0, 10.0]), np.array([0.0, 0.0]), np.array([0, 0]), np.array([80.0]))
        self.assertEqual(budgets.tolist(), orders.budgets_by_value(np.array([30.0, 10.0]), np.array([0, 0]), np.array([80.0])).tolist())

    def test_each_owner_is_split_on_its_own(self):
        budgets = orders.spare_by_worth(np.array([30.0, 10.0, 5.0]), np.array([1.0, 1.0, 0.0]), np.array([0, 0, 1]), np.array([60.0, 50.0]))
        self.assertAlmostEqual(budgets[0], 40.0)
        self.assertAlmostEqual(budgets[1], 20.0)
        self.assertAlmostEqual(budgets[2], 50.0)

    def test_an_owner_with_no_coin_or_a_debit_budgets_nothing(self):
        budgets = orders.spare_by_worth(np.array([3.0, 4.0]), np.array([1.0, 1.0]), np.array([0, 1]), np.array([0.0, -20.0]))
        self.assertEqual(budgets.tolist(), [0.0, 0.0])


class Headroom(unittest.TestCase):
    def test_what_an_order_is_worth_above_the_price_it_is_reckoned_at(self):
        found = orders.headroom(np.array([10.0, 10.0]), np.array([2.0, 2.0]), np.array([5.0, 2.0]))
        self.assertEqual(found.tolist(), [30.0, 0.0])

    def test_an_order_with_no_top_or_a_top_under_its_price_has_none(self):
        found = orders.headroom(np.array([10.0, 10.0]), np.array([2.0, 2.0]), np.array([np.inf, 1.0]))
        self.assertEqual(found.tolist(), [0.0, 0.0])


class TheRuleSetsStep(unittest.TestCase):
    def test_the_coin_left_over_goes_by_value_under_search_and_by_worth_under_clearing(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].input_coin_split, orders.spare_by_value)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].input_coin_split, orders.spare_within_worth)

    def test_search_leaves_the_orders_and_clearing_resizes_them(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].input_orders_after_hiring, orders.leave_as_planned)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].input_orders_after_hiring, orders.resize_to_hired_hours)


if __name__ == "__main__":
    unittest.main()

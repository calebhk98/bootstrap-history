"""plot_plan: whether the hours of a household's own-plot plan are kept back whatever the wage."""

QUICK_TOPIC = True

import unittest

from sim.economy import plot_plan, rule_sets
from sim.economy.labour_supply import hours_kept_at_home

WHOLE, PLAN, WORK = 2000.0, 900.0, 500.0


class KeptWhateverTheWage(unittest.TestCase):
    def test_the_plans_hours_stand(self):
        self.assertEqual(plot_plan.kept_whatever_the_wage(PLAN), PLAN)

    def test_at_a_wage_far_above_the_crops_worth_the_plan_still_keeps_its_hours_home(self):
        kept = hours_kept_at_home(WHOLE, plot_plan.kept_whatever_the_wage(PLAN), 50.0, WORK)
        self.assertEqual(kept, PLAN + WORK)


class LeftToTheWage(unittest.TestCase):
    def test_the_plan_keeps_no_hours_of_its_own(self):
        self.assertEqual(plot_plan.left_to_the_wage(PLAN), 0.0)

    def test_at_a_wage_far_above_the_crops_worth_only_the_hours_the_wage_leaves_the_plot_stay_home(self):
        kept = hours_kept_at_home(WHOLE, plot_plan.left_to_the_wage(PLAN), 50.0, WORK)
        self.assertEqual(kept, 50.0 + WORK)

    def test_at_a_wage_under_the_crops_worth_the_plot_keeps_what_it_takes(self):
        kept = hours_kept_at_home(WHOLE, plot_plan.left_to_the_wage(PLAN), 950.0, WORK)
        self.assertEqual(kept, 950.0 + WORK)


class RuleSets(unittest.TestCase):
    def test_the_search_set_keeps_the_plan_and_the_clearing_set_leaves_it_to_the_wage(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].plot_plan_hours_kept, plot_plan.kept_whatever_the_wage)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].plot_plan_hours_kept, plot_plan.left_to_the_wage)


if __name__ == "__main__":
    unittest.main()

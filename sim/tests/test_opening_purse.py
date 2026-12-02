"""opening_purse: what a household's opening purse holds for the floors its own plot grows, and the yearly rule it answers to."""

QUICK_TOPIC = True

import unittest

from sim.economy import households, opening_purse
from sim.tests.test_economy_households import BASKET, SPECS, View, budget_total, cohort

PEOPLE = 100.0
INCOME = 50000.0
FOOD_FLOOR_UNITS = 200.0 * PEOPLE


class PurseForGrownFloors(unittest.TestCase):
    def test_the_old_rule_keeps_the_extra_by_cohort(self):
        extra = {"household:t:0": 12.0}
        self.assertEqual(opening_purse.held_for_grown_floors(extra), extra)

    def test_the_new_rule_holds_nothing_for_them(self):
        self.assertEqual(opening_purse.none_for_grown_floors({"household:t:0": 12.0}), {})


class TheYearlyRuleItAnswersTo(unittest.TestCase):
    def test_a_household_holding_its_income_whose_plot_grew_its_food_floor_spends_the_income_on_the_market(self):
        orders = households.goods_orders(cohort(people=PEOPLE), View(), INCOME, INCOME, BASKET, SPECS,
                                         grown_units={"food": FOOD_FLOOR_UNITS})
        self.assertAlmostEqual(budget_total(orders), INCOME, delta=1e-6 * INCOME)

    def test_with_coin_beyond_its_income_it_spends_more_than_the_income_on_the_market(self):
        orders = households.goods_orders(cohort(people=PEOPLE), View(), 3.0 * INCOME, INCOME, BASKET, SPECS,
                                         grown_units={"food": FOOD_FLOOR_UNITS})
        self.assertGreater(budget_total(orders), 1.1 * INCOME)


if __name__ == "__main__":
    unittest.main()

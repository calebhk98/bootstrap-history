"""A household's plot keeps the plant its recipe ties up (a plough team) as it keeps its tools: the stock its runs need,
bought when short and replaced as it wears. Each test calls one function on written-out inputs."""
QUICK_TOPIC = True

import unittest

from sim.economy import opening_plot_tools, plot_means
from sim.economy.tool_wear import plant_stock_wanted, tool_bids, tool_stock_wanted
from sim.economy.types import GoodSpec, Recipe

RUN_HOURS = 400.0
TEAM_PER_RUN = 40.0       # kilograms of draught animal a run ties up
LIFE = 5.0
SPECS = {"team": GoodSpec("team", 1.0, 0.0, LIFE, "plant"), "grain": GoodSpec("grain", 1.0, 0.0, 0.0, "food"),
         "shed": GoodSpec("shed", 1.0, 0.0, 0.0, "plant")}
PLOUGH = Recipe("plough", {"grain": 300.0}, {}, {"farmer": RUN_HOURS}, {"team": TEAM_PER_RUN}, {}, 10.0)
HOE = Recipe("hoe", {"grain": 300.0}, {}, {"farmer": 2.0 * RUN_HOURS})


class PlantStockWanted(unittest.TestCase):
    def test_the_plant_of_the_runs_the_hours_work(self):
        self.assertEqual(plant_stock_wanted(PLOUGH, 3.0 * RUN_HOURS, SPECS), {"team": 3.0 * TEAM_PER_RUN})

    def test_a_recipe_with_no_plant_wants_none(self):
        self.assertEqual(plant_stock_wanted(HOE, 3.0 * RUN_HOURS, SPECS), {})

    def test_plant_that_does_not_wear_as_a_good_is_not_kept_this_way(self):
        shed = Recipe("barn", {"grain": 300.0}, {}, {"farmer": RUN_HOURS}, {"shed": 5.0}, {}, 30.0)
        self.assertEqual(plant_stock_wanted(shed, RUN_HOURS, SPECS), {})

    def test_no_hours_no_plant(self):
        self.assertEqual(plant_stock_wanted(PLOUGH, 0.0, SPECS), {})


class StockWantedWithPlant(unittest.TestCase):
    def test_the_tools_alone_unless_asked(self):
        self.assertEqual(tool_stock_wanted(PLOUGH, RUN_HOURS, SPECS), {})

    def test_with_plant_the_team_is_in_the_stock(self):
        self.assertEqual(tool_stock_wanted(PLOUGH, RUN_HOURS, SPECS, with_plant=True), {"team": TEAM_PER_RUN})


class BidsForTheTeam(unittest.TestCase):
    def bids(self, held, with_plant=True):
        return tool_bids("home", "tile", lambda good: "area", lambda good: 3.0, lambda good: held, {"plough": PLOUGH},
                         {"plough": 2.0 * RUN_HOURS}, SPECS, 1e9, with_plant=with_plant)

    def test_a_household_with_no_team_bids_for_the_whole_of_it(self):
        self.assertAlmostEqual(self.bids(0.0)[0].floor_quantity, 2.0 * TEAM_PER_RUN)

    def test_one_that_holds_its_team_bids_for_what_wore(self):
        self.assertAlmostEqual(self.bids(2.0 * TEAM_PER_RUN)[0].floor_quantity, 2.0 * TEAM_PER_RUN / LIFE)

    def test_without_the_rule_it_bids_for_none(self):
        self.assertEqual(self.bids(0.0, with_plant=False), [])


class OpeningStockWithPlant(unittest.TestCase):
    def test_the_opening_stock_holds_the_team_when_asked(self):
        self.assertEqual(opening_plot_tools.stock_by_good({"plough": RUN_HOURS}, {"plough": PLOUGH}, SPECS, with_plant=True),
                         {"team": TEAM_PER_RUN})
        self.assertEqual(opening_plot_tools.stock_by_good({"plough": RUN_HOURS}, {"plough": PLOUGH}, SPECS), {})


class HoursWithTheTeamHeld(unittest.TestCase):
    def test_a_plot_that_holds_its_team_works_at_the_recipes_hours(self):
        self.assertAlmostEqual(plot_means.hours_for_runs(PLOUGH, {"team": 2.0 * TEAM_PER_RUN}, 2.0), 2.0 * RUN_HOURS)


if __name__ == "__main__":
    unittest.main()

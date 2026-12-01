"""The Noric steel entry is a finished bar: its bloom is drawn out as the plain bloomery bar's is, so a tonne of it
takes the bloom, the reheating charcoal and the smith's hours that a tonne of bloomery bar takes of plain bloom."""

QUICK_TOPIC = True

import json
import os
import unittest

FERROUS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "production", "10_ferrous.json")
ORE_PER_TONNE_OF_NORIC_BLOOM = 3500.0       # the entry's own ore ratio, stated in its yield_basis


class NoricSteelIsDrawnBar(unittest.TestCase):
    def setUp(self):
        with open(FERROUS, encoding="utf-8") as handle:
            materials = json.load(handle)["materials"]
        self.steel, self.bloom, self.bar = materials["steel_noric_kg"], materials["iron_bloom_kg"], materials["iron_bar_bloomery_kg"]
        self.bloom_per_bar = self.bar["inputs"]["iron_bloom_kg"] / self.bar["outputs"]["iron_bar_kg"]

    def test_it_takes_the_bloom_a_tonne_of_bar_is_drawn_from(self):
        self.assertAlmostEqual(self.steel["inputs"]["noric_ore_kg"], ORE_PER_TONNE_OF_NORIC_BLOOM * self.bloom_per_bar)

    def test_it_burns_the_smelting_charcoal_of_that_bloom_and_the_reheating_charcoal_of_the_bar(self):
        self.assertAlmostEqual(self.steel["inputs"]["charcoal_kg"],
                               self.bloom["inputs"]["charcoal_kg"] * self.bloom_per_bar + self.bar["inputs"]["charcoal_kg"])

    def test_it_takes_the_hours_of_that_bloom_and_of_drawing_the_bar(self):
        self.assertAlmostEqual(self.steel["labour_hours"]["furnaceman"], self.bloom["labour_hours"]["furnaceman"] * self.bloom_per_bar)
        self.assertAlmostEqual(self.steel["labour_hours"]["smith"],
                               self.bloom["labour_hours"]["smith"] * self.bloom_per_bar + self.bar["labour_hours"]["smith"])

    def test_a_tonne_of_it_costs_no_less_fuel_or_labour_than_a_tonne_of_bloomery_bar(self):
        bar_charcoal = self.bloom["inputs"]["charcoal_kg"] * self.bloom_per_bar + self.bar["inputs"]["charcoal_kg"]
        bar_hours = sum(self.bloom["labour_hours"].values()) * self.bloom_per_bar + sum(self.bar["labour_hours"].values())
        self.assertGreaterEqual(self.steel["inputs"]["charcoal_kg"], bar_charcoal)
        self.assertGreaterEqual(sum(self.steel["labour_hours"].values()), bar_hours)


if __name__ == "__main__":
    unittest.main()

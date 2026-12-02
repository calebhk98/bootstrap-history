"""lender_ask.asks_a_hair_apart_made_level: lenders whose asks differ in the last digit ask the same."""

QUICK_TOPIC = True

import math
import unittest

from sim.economy import lender_ask, rule_sets
from sim.economy.types import FundsOffer


def offer(lender, rate):
    return FundsOffer(lender, "coin", 100.0, rate)


class AsksAHairApartMadeLevel(unittest.TestCase):
    def test_two_asks_that_differ_in_the_last_digit_come_out_equal(self):
        level = lender_ask.asks_a_hair_apart_made_level([offer("household:a", 0.05), offer("household:b", 0.05 * (1.0 + 1e-14))])
        self.assertEqual(level[0].minimum_rate, level[1].minimum_rate)

    def test_an_ask_moves_by_less_than_the_resolution(self):
        level = lender_ask.asks_a_hair_apart_made_level([offer("household:a", 0.0512345678912)])
        self.assertLessEqual(abs(level[0].minimum_rate - 0.0512345678912), lender_ask.ASK_RESOLUTION)

    def test_asks_clearly_apart_stay_apart_and_in_order(self):
        level = lender_ask.asks_a_hair_apart_made_level([offer("household:a", 0.05), offer("household:b", 0.0501)])
        self.assertLess(level[0].minimum_rate, level[1].minimum_rate)

    def test_an_ask_that_is_not_a_number_is_left_alone(self):
        level = lender_ask.asks_a_hair_apart_made_level([offer("household:a", math.inf)])
        self.assertEqual(level[0].minimum_rate, math.inf)

    def test_the_rest_of_an_offer_is_kept(self):
        made = FundsOffer("bank:a", "coin", 250.0, 0.05, 40.0)
        level = lender_ask.asks_a_hair_apart_made_level([made])[0]
        self.assertEqual((level.lender, level.currency, level.amount, level.risk_capacity), ("bank:a", "coin", 250.0, 40.0))

    def test_the_search_set_reads_asks_as_made(self):
        offers = [offer("household:a", 0.05)]
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].lender_asks(offers), offers)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].lender_asks, lender_ask.asks_a_hair_apart_made_level)


if __name__ == "__main__":
    unittest.main()

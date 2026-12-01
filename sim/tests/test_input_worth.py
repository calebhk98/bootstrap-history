"""input_worth: the most a producer bids for one input of a run, under each rule."""

QUICK_TOPIC = True

import unittest

from sim.economy import input_worth, rule_sets


class RisingWithTheOthers(unittest.TestCase):
    def test_every_input_may_rise_by_the_same_share_of_its_price(self):
        # inputs cost 20 a run and the run has 10 of room: each may cost half as much again
        self.assertAlmostEqual(input_worth.rising_with_the_others(4.0, 10.0, 20.0, 3.0), 6.0)

    def test_an_input_priced_at_next_to_nothing_has_next_to_no_room(self):
        self.assertLess(input_worth.rising_with_the_others(1e-9, 10.0, 20.0, 3.0), 1e-8)

    def test_a_run_whose_inputs_cost_nothing_bids_the_price(self):
        self.assertEqual(input_worth.rising_with_the_others(4.0, 10.0, 0.0, 3.0), 4.0)


class Alone(unittest.TestCase):
    def test_the_input_has_the_whole_room_over_the_units_a_run_uses(self):
        # a run uses 5 units and has 10 of room: a unit may cost 2 more than it does
        self.assertAlmostEqual(input_worth.alone(4.0, 10.0, 20.0, 5.0), 6.0)

    def test_an_input_priced_at_next_to_nothing_is_worth_what_the_run_can_pay(self):
        self.assertAlmostEqual(input_worth.alone(1e-9, 10.0, 20.0, 5.0), 2.0)

    def test_never_less_than_rising_with_the_others(self):
        for price, units in ((4.0, 5.0), (0.5, 40.0), (3.0, 1.0)):
            cost = price * units + 7.0          # the run buys other inputs too
            self.assertGreaterEqual(input_worth.alone(price, 10.0, cost, units),
                                    input_worth.rising_with_the_others(price, 10.0, cost, units))

    def test_a_run_with_no_room_bids_the_price(self):
        self.assertEqual(input_worth.alone(4.0, -3.0, 20.0, 5.0), 4.0)

    def test_a_good_the_run_lists_no_units_of_rises_with_the_others(self):
        # a tool drawn only when another is short has no units a run of its own
        self.assertAlmostEqual(input_worth.alone(4.0, 10.0, 20.0, 0.0), 6.0)


class RuleSets(unittest.TestCase):
    def test_the_search_set_lets_inputs_rise_together_and_the_clearing_set_reckons_each_alone(self):
        self.assertFalse(rule_sets.RULE_SETS[rule_sets.SEARCH].input_top_reckoned_alone())
        self.assertTrue(rule_sets.RULE_SETS[rule_sets.CLEARING].input_top_reckoned_alone())


if __name__ == "__main__":
    unittest.main()

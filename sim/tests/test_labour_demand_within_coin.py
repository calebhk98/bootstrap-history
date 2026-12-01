"""labour_demand: the most a producer's hours of a run may cost, as it is worth and within the coin that also has to
buy the runs' inputs."""

QUICK_TOPIC = True

import unittest

from sim.economy import labour_demand, rule_sets

ROOM = 10.0             # what a run leaves for its hours at this slice of workplaces
INPUTS_A_RUN = 4.0      # what the inputs of a run cost at the prices it pays


class RoomAsItIsWorth(unittest.TestCase):
    def test_the_room_stands_whatever_the_coin(self):
        self.assertEqual(labour_demand.room_for_hours_as_it_is_worth(ROOM, 0.0, 0.0, 5.0, INPUTS_A_RUN), ROOM)


class RoomWithinTheCoin(unittest.TestCase):
    def test_coin_enough_for_hours_at_their_worth_and_the_inputs_leaves_the_room(self):
        self.assertEqual(labour_demand.room_for_hours_within_the_coin(ROOM, 100.0, 0.0, 5.0, INPUTS_A_RUN), ROOM)

    def test_short_coin_leaves_the_hours_what_is_over_once_the_inputs_of_the_runs_are_paid(self):
        # five runs staffed on sixty of coin: twelve a run, four of it for inputs
        self.assertAlmostEqual(labour_demand.room_for_hours_within_the_coin(ROOM, 60.0, 0.0, 5.0, INPUTS_A_RUN), 8.0)

    def test_inputs_already_held_count_with_the_coin(self):
        self.assertAlmostEqual(labour_demand.room_for_hours_within_the_coin(ROOM, 40.0, 20.0, 5.0, INPUTS_A_RUN), 8.0)

    def test_coin_that_does_not_cover_the_inputs_leaves_nothing_for_hours(self):
        self.assertEqual(labour_demand.room_for_hours_within_the_coin(ROOM, 15.0, 0.0, 5.0, INPUTS_A_RUN), 0.0)

    def test_hours_hired_at_that_most_leave_the_coin_for_the_inputs_of_every_run_staffed(self):
        for coin, runs in ((60.0, 5.0), (30.0, 5.0), (200.0, 40.0), (7.0, 1.0)):
            room = labour_demand.room_for_hours_within_the_coin(ROOM, coin, 0.0, runs, INPUTS_A_RUN)
            self.assertLessEqual(runs * room + min(coin, runs * INPUTS_A_RUN), coin + 1e-9)

    def test_the_more_runs_staffed_the_less_each_may_cost(self):
        rooms = [labour_demand.room_for_hours_within_the_coin(ROOM, 60.0, 0.0, runs, INPUTS_A_RUN) for runs in (2.0, 5.0, 8.0, 12.0)]
        self.assertTrue(all(later <= earlier for earlier, later in zip(rooms, rooms[1:])))

    def test_no_runs_staffed_leave_the_room(self):
        self.assertEqual(labour_demand.room_for_hours_within_the_coin(ROOM, 0.0, 0.0, 0.0, INPUTS_A_RUN), ROOM)

    def test_a_debit_counts_as_no_coin(self):
        self.assertEqual(labour_demand.room_for_hours_within_the_coin(ROOM, -50.0, 0.0, 5.0, INPUTS_A_RUN), 0.0)


class RuleSets(unittest.TestCase):
    def test_the_search_set_bids_hours_at_their_worth_and_the_clearing_set_within_the_coin(self):
        self.assertIs(rule_sets.RULE_SETS[rule_sets.SEARCH].room_for_hours, labour_demand.room_for_hours_as_it_is_worth)
        self.assertIs(rule_sets.RULE_SETS[rule_sets.CLEARING].room_for_hours, labour_demand.room_for_hours_within_the_coin)


if __name__ == "__main__":
    unittest.main()

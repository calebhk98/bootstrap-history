"""own_band: a labour bid's hours spread over its own band of worth, so the hours it wants at a wage depend on that bid alone."""

QUICK_TOPIC = True

import unittest

from sim.labour.market import own_band
from sim.labour.market.records import EmployerHoursBid


def bid(employer, hours, cap, half_width=0.0):
    return EmployerHoursBid(employer, "weaver", "vale", hours, cap, half_width)


class WantedOfBid(unittest.TestCase):
    def test_at_or_under_the_bottom_of_its_band_it_wants_all_its_hours(self):
        self.assertEqual(own_band.wanted_of_bid(1.5, 2.0, 0.5, 100.0), 100.0)
        self.assertEqual(own_band.wanted_of_bid(1.0, 2.0, 0.5, 100.0), 100.0)

    def test_at_or_over_the_top_of_its_band_it_wants_none(self):
        self.assertEqual(own_band.wanted_of_bid(2.5, 2.0, 0.5, 100.0), 0.0)
        self.assertEqual(own_band.wanted_of_bid(3.0, 2.0, 0.5, 100.0), 0.0)

    def test_at_its_cap_it_wants_half(self):
        self.assertAlmostEqual(own_band.wanted_of_bid(2.0, 2.0, 0.5, 100.0), 50.0)

    def test_a_bid_with_no_band_wants_all_up_to_its_cap_and_none_above(self):
        self.assertEqual(own_band.wanted_of_bid(2.0, 2.0, 0.0, 100.0), 100.0)
        self.assertEqual(own_band.wanted_of_bid(2.0001, 2.0, 0.0, 100.0), 0.0)


class WantedInOwnBands(unittest.TestCase):
    def test_two_employers_whose_caps_are_a_hair_apart_want_the_same_share_whichever_is_higher(self):
        """The share-out it replaces spread a cap's hours from the next lower cap of any bid: the higher of two caps a
        hair apart wanted all its hours and the lower a part, so the last digit chose who got the hours."""
        level = [bid("canvas", 400.0, 2.0, 0.25), bid("fabric", 100.0, 2.0, 0.25)]
        canvas_higher = [bid("canvas", 400.0, 2.0 + 1e-12, 0.25), bid("fabric", 100.0, 2.0, 0.25)]
        fabric_higher = [bid("canvas", 400.0, 2.0, 0.25), bid("fabric", 100.0, 2.0 + 1e-12, 0.25)]
        expected = own_band.wanted_in_own_bands(1.9, level)
        for bids in (canvas_higher, fabric_higher):
            for wanted, wanted_level in zip(own_band.wanted_in_own_bands(1.9, bids), expected):
                self.assertAlmostEqual(wanted, wanted_level, places=6)
        self.assertAlmostEqual(expected[0] / 400.0, expected[1] / 100.0)

    def test_another_bid_does_not_change_what_a_bid_wants(self):
        alone = own_band.wanted_in_own_bands(1.9, [bid("canvas", 400.0, 2.0, 0.25)])
        beside = own_band.wanted_in_own_bands(1.9, [bid("canvas", 400.0, 2.0, 0.25), bid("fabric", 100.0, 1.95, 0.25)])
        self.assertEqual(alone[0], beside[0])


class SupplyTargetInOwnBands(unittest.TestCase):
    def test_hours_enough_for_every_bid_clear_at_the_reservation(self):
        self.assertEqual(own_band.supply_target(1.0, lambda wage: 600.0, [bid("canvas", 400.0, 2.0, 0.25)]), 1.0)

    def test_fixed_hours_short_of_the_bids_clear_where_the_bands_want_just_those_hours(self):
        # one band from 1.75 to 2.25 holding 400 hours; 300 offered are wanted a quarter of the way down from the top
        target = own_band.supply_target(1.0, lambda wage: 300.0, [bid("canvas", 400.0, 2.0, 0.25)])
        self.assertAlmostEqual(target, 2.25 - 0.5 * 300.0 / 400.0)

    def test_a_small_change_in_a_cap_moves_the_target_a_small_way(self):
        bids = [bid("canvas", 400.0, 2.0, 0.25), bid("fabric", 100.0, 2.0, 0.25)]
        moved = [bid("canvas", 400.0, 2.0, 0.25), bid("fabric", 100.0, 2.0 + 1e-9, 0.25)]
        first = own_band.supply_target(1.0, lambda wage: 300.0, bids)
        second = own_band.supply_target(1.0, lambda wage: 300.0, moved)
        self.assertAlmostEqual(first, second, places=7)

    def test_no_bids_clear_at_the_reservation(self):
        self.assertEqual(own_band.supply_target(1.0, lambda wage: 300.0, []), 1.0)

    def test_bids_with_no_band_short_of_hours_clear_at_the_cap_of_the_last_bid_served(self):
        target = own_band.supply_target(1.0, lambda wage: 300.0, [bid("canvas", 400.0, 2.0)])
        self.assertAlmostEqual(target, 2.0)


if __name__ == "__main__":
    unittest.main()

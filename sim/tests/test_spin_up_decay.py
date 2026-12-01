"""spin_up_decay: whether a yearly series changes less each year. Pure arithmetic over written-out series. No game."""

QUICK_TOPIC = True

import unittest

from sim.markets.spin_up_decay import (changes_against, decay_of_changes, largest_by_stretch, reversal_share, shrink_ratios,
                                       yearly_changes)


class YearlyChanges(unittest.TestCase):
    def test_each_years_change_as_a_share_of_the_year_before(self):
        self.assertEqual(yearly_changes([100.0, 110.0, 99.0]), [0.1, 0.1])

    def test_a_floor_stands_in_for_a_small_earlier_value(self):
        self.assertEqual(yearly_changes([0.0, 5.0], floor=50.0), [0.1])

    def test_fewer_than_two_years_have_no_change(self):
        self.assertEqual(yearly_changes([3.0]), [])


class ChangesAgainst(unittest.TestCase):
    def test_each_years_move_as_a_share_of_the_whole_the_year_before(self):
        self.assertEqual(changes_against([10.0, 0.0, 30.0], [200.0, 100.0, 100.0]), [0.05, 0.3])

    def test_a_whole_of_nothing_counts_no_change(self):
        self.assertEqual(changes_against([1.0, 2.0], [0.0, 0.0]), [0.0])


class LargestByStretch(unittest.TestCase):
    def test_the_largest_change_of_each_stretch_the_last_stretch_ending_with_the_last_year(self):
        changes = [0.5, 0.2, 0.3, 0.1, 0.05, 0.08, 0.02]
        self.assertEqual(largest_by_stretch(changes, 3), [0.5, 0.3, 0.08])

    def test_years_that_fill_the_stretches_exactly(self):
        self.assertEqual(largest_by_stretch([0.4, 0.2, 0.1, 0.05], 2), [0.4, 0.1])

    def test_no_changes_give_no_stretches(self):
        self.assertEqual(largest_by_stretch([], 5), [])


class ShrinkRatios(unittest.TestCase):
    def test_each_stretch_over_the_one_before(self):
        self.assertEqual(shrink_ratios([0.4, 0.2, 0.05]), [0.5, 0.25])

    def test_a_stretch_after_one_with_no_change_has_no_ratio(self):
        self.assertEqual(shrink_ratios([0.0, 0.2, 0.1]), [None, 0.5])


class ReversalShare(unittest.TestCase):
    def test_a_series_that_flips_every_year_reverses_every_time(self):
        self.assertEqual(reversal_share([1.0, 2.0, 1.0, 2.0, 1.0]), 1.0)

    def test_a_steady_drift_never_reverses(self):
        self.assertEqual(reversal_share([1.0, 2.0, 3.0, 4.0]), 0.0)

    def test_a_mixed_series(self):
        self.assertAlmostEqual(reversal_share([1.0, 2.0, 3.0, 2.0, 1.0, 2.0]), 0.5)

    def test_too_few_years_or_a_series_that_does_not_move_has_none(self):
        self.assertIsNone(reversal_share([1.0, 2.0]))
        self.assertIsNone(reversal_share([3.0, 3.0, 3.0, 3.0]))

    def test_only_the_last_years_asked_for_are_read(self):
        self.assertEqual(reversal_share([1.0, 2.0, 3.0, 4.0, 3.0, 4.0, 3.0], last_years=4), 1.0)


class DecayOfChanges(unittest.TestCase):
    def test_a_series_that_halves_its_change_every_stretch_shrinks_to_its_last_stretch(self):
        changes = [0.2, 0.2, 0.1, 0.1, 0.05, 0.05]
        found = decay_of_changes(changes, 2)
        self.assertEqual(found["largest"], [0.2, 0.1, 0.05])
        self.assertEqual(found["ratios"], [0.5, 0.5])
        self.assertEqual(found["plateau"], 0.05)
        self.assertTrue(found["shrinking"])

    def test_a_series_whose_change_stops_falling_is_not_shrinking(self):
        found = decay_of_changes([0.2, 0.2, 0.02, 0.02, 0.02, 0.021], 2)
        self.assertEqual(found["plateau"], 0.021)
        self.assertFalse(found["shrinking"])

    def test_a_series_that_never_changes_is_at_rest(self):
        found = decay_of_changes([0.0, 0.0, 0.0, 0.0], 2)
        self.assertEqual((found["plateau"], found["shrinking"]), (0.0, True))


if __name__ == "__main__":
    unittest.main()

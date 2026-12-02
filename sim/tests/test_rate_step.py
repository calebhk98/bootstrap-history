"""rate_step: the interest rate the economy remembers after a year's lending."""

QUICK_TOPIC = True

import unittest

from sim.economy.rate_step import by_the_share_struck_anew, the_cleared_rate, toward_the_cleared_rate


class TheClearedRate(unittest.TestCase):
    def test_the_years_cleared_rate_is_remembered_whole(self):
        self.assertEqual(the_cleared_rate(0.04, 0.12), 0.12)
        self.assertEqual(the_cleared_rate(None, 0.12), 0.12)


class TowardTheClearedRate(unittest.TestCase):
    def test_last_years_rate_moves_the_share_of_the_way(self):
        self.assertAlmostEqual(toward_the_cleared_rate(0.04, 0.12, share=0.5), 0.08)
        self.assertAlmostEqual(toward_the_cleared_rate(0.04, 0.12, share=0.25), 0.06)

    def test_a_rise_and_a_fall_of_equal_gaps_move_by_equal_amounts(self):
        rise = toward_the_cleared_rate(0.05, 0.07, share=0.5) - 0.05
        fall = 0.05 - toward_the_cleared_rate(0.05, 0.03, share=0.5)
        self.assertAlmostEqual(rise, fall)

    def test_a_rate_at_the_cleared_rate_stays(self):
        self.assertAlmostEqual(toward_the_cleared_rate(0.05, 0.05, share=0.5), 0.05)

    def test_with_no_rate_remembered_the_cleared_rate_is_taken_whole(self):
        self.assertEqual(toward_the_cleared_rate(None, 0.12, share=0.5), 0.12)

    def test_repeated_years_close_on_a_steady_cleared_rate(self):
        rate = 0.04
        for _year in range(30):
            rate = toward_the_cleared_rate(rate, 0.12, share=0.5)
        self.assertAlmostEqual(rate, 0.12, places=6)


class ByTheShareStruckAnew(unittest.TestCase):
    def test_the_rate_moves_by_the_share_of_the_credit_outstanding_that_the_year_struck(self):
        # 100 struck at 0.15 beside 900 owed at 0.05: a tenth of the credit is new
        self.assertAlmostEqual(by_the_share_struck_anew(0.05, 0.15, struck=100.0, owed_before=900.0), 0.06)

    def test_it_is_the_rate_the_credit_outstanding_carries_on_average(self):
        average = (900.0 * 0.05 + 100.0 * 0.15) / 1000.0
        self.assertAlmostEqual(by_the_share_struck_anew(0.05, 0.15, struck=100.0, owed_before=900.0), average)

    def test_a_little_lent_at_a_high_rate_beside_much_owed_hardly_moves_it(self):
        self.assertLess(by_the_share_struck_anew(0.05, 0.15, struck=1.0, owed_before=999.0) - 0.05, 0.001)

    def test_what_owners_hold_of_producers_weighs_as_what_is_owed_does(self):
        # 100 struck at 0.15 beside 100 owed and 800 owned at 0.05: a tenth of the capital employed is new
        self.assertAlmostEqual(by_the_share_struck_anew(0.05, 0.15, struck=100.0, owed_before=100.0, owned=800.0), 0.06)

    def test_with_nothing_owed_before_the_cleared_rate_is_taken_whole(self):
        self.assertAlmostEqual(by_the_share_struck_anew(0.05, 0.15, struck=100.0, owed_before=0.0), 0.15)

    def test_with_nothing_struck_the_rate_stays(self):
        self.assertEqual(by_the_share_struck_anew(0.05, 0.15, struck=0.0, owed_before=900.0), 0.05)
        self.assertEqual(by_the_share_struck_anew(0.05, 0.15), 0.05)

    def test_with_no_rate_remembered_the_cleared_rate_is_taken_whole(self):
        self.assertEqual(by_the_share_struck_anew(None, 0.12, struck=1.0, owed_before=999.0), 0.12)

    def test_the_older_rules_take_the_same_call(self):
        self.assertEqual(the_cleared_rate(0.04, 0.12, struck=1.0, owed_before=9.0, owned=5.0), 0.12)
        self.assertAlmostEqual(toward_the_cleared_rate(0.04, 0.12, struck=1.0, owed_before=9.0, owned=5.0), 0.08)


if __name__ == "__main__":
    unittest.main()

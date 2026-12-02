"""close_kernel_cost.share_of_growth_that_pays: the share of an expansion a producer asks for by what its return is against the rate."""

QUICK_TOPIC = True

import unittest

from sim.economy import close_kernel_cost as cost

RATE, VARIABLE, PLANT, CHARGE, SPREAD = 0.05, 100.0, 400.0, 30.0, 0.3


def share(after):
    return cost.share_of_growth_that_pays(after, RATE, VARIABLE, PLANT, CHARGE, SPREAD)


class ShareOfGrowthThatPays(unittest.TestCase):
    def test_a_return_at_the_rate_asks_for_about_half(self):
        self.assertGreater(share(RATE), 0.3)
        self.assertLess(share(RATE), 0.7)

    def test_a_last_digit_either_side_of_the_rate_asks_for_the_same(self):
        self.assertAlmostEqual(share(RATE * (1.0 - 1e-12)), share(RATE * (1.0 + 1e-12)), places=9)

    def test_it_rises_with_the_return(self):
        self.assertLess(share(0.0), share(RATE))
        self.assertLess(share(RATE), share(0.5))

    def test_a_return_far_over_the_rate_asks_for_nearly_all_and_one_far_under_for_nearly_none(self):
        self.assertGreater(share(2.0), 0.99)
        self.assertLess(share(-0.2), 0.05)

    def test_it_is_share_working_of_the_revenue_that_return_means_against_the_full_cost(self):
        full = VARIABLE * (1.0 + RATE) + CHARGE
        revenue = full + (0.12 - RATE) * (PLANT + VARIABLE)
        self.assertAlmostEqual(share(0.12), cost.share_working(revenue, full, SPREAD))

    def test_a_run_with_no_cost_to_read_is_all_or_none(self):
        self.assertEqual(cost.share_of_growth_that_pays(0.06, RATE, 0.0, 0.0, 0.0, SPREAD), 1.0)
        self.assertEqual(cost.share_of_growth_that_pays(0.04, RATE, 0.0, 0.0, 0.0, SPREAD), 0.0)


if __name__ == "__main__":
    unittest.main()

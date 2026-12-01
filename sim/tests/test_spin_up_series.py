"""spin_up_series: the yearly series the convergence table ranks, each year's move as a share of the whole it belongs to. Written-out
rows. No game."""

QUICK_TOPIC = True

import unittest

from sim.markets.spin_up_series import (coin_changes, flow_changes, hours_changes, mix_changes, price_changes, ranked, settle_changes,
                                        traded_value, twin_gaps, twin_gaps_by_quantity)


def row(year, steel_merchant, steel_price=2.0, grain_price=1.0):
    """A year in which households buy 100 steel and 800 grain from producers, and the merchant buys `steel_merchant` steel besides."""
    return {"year": year,
            "all_prices": {"steel": steel_price, "grain": grain_price},
            "flows": {"sold": {"steel": {"producer": 100.0 + steel_merchant}, "grain": {"producer": 800.0}},
                      "bought": {"steel": {"household": 100.0, "merchant": steel_merchant} if steel_merchant else {"household": 100.0},
                                 "grain": {"household": 800.0}},
                      "hired": {"smith": {"producer": 300.0 + steel_merchant}, "carter": {"merchant": steel_merchant}}},
            "mix": {"output_by_good": {"steel": 200.0 + 2.0 * steel_merchant, "grain": 800.0}, "stock_by_good": {"steel": 50.0}},
            "money_supply": 1000.0, "money_households": 600.0, "money_producers": 400.0 - steel_merchant, "money_merchants": steel_merchant}


FLIPPING = [row(0, 0.0), row(1, 50.0), row(2, 0.0), row(3, 50.0)]


class TradedValue(unittest.TestCase):
    def test_the_units_sold_of_every_good_at_the_years_prices(self):
        self.assertEqual(traded_value(row(0, 50.0)), 150.0 * 2.0 + 800.0)

    def test_a_good_with_no_price_counts_for_nothing(self):
        year = row(0, 0.0)
        year["all_prices"] = {"grain": 1.0}
        self.assertEqual(traded_value(year), 800.0)


class FlowChanges(unittest.TestCase):
    def test_a_kinds_move_in_a_good_is_a_share_of_everything_traded_the_year_before(self):
        changes = flow_changes(FLIPPING, "bought")
        whole = 100.0 * 2.0 + 800.0
        self.assertAlmostEqual(changes[("bought", "steel", "merchant")][0][0], 50.0 * 2.0 / whole)
        self.assertEqual(changes[("bought", "steel", "household")][0], [0.0, 0.0, 0.0])
        self.assertEqual(changes[("bought", "steel", "merchant")][1], [0.0, 50.0, 0.0, 50.0])

    def test_units_sold_by_kind_of_seller(self):
        changes = flow_changes(FLIPPING, "sold")
        self.assertAlmostEqual(changes[("sold", "steel", "producer")][0][0], 50.0 * 2.0 / 1000.0)
        self.assertEqual(changes[("sold", "grain", "producer")][0], [0.0, 0.0, 0.0])


class PriceChanges(unittest.TestCase):
    def test_a_goods_price_move_weighs_its_share_of_what_is_traded(self):
        rows = [row(0, 0.0), row(1, 0.0, steel_price=2.2)]
        changes = price_changes(rows)
        self.assertAlmostEqual(changes[("price", "steel")][0][0], 0.1 * 200.0 / 1000.0)
        self.assertEqual(changes[("price", "grain")][0], [0.0])


class HoursChanges(unittest.TestCase):
    def test_a_kinds_move_in_a_trade_is_a_share_of_all_hours_hired(self):
        changes = hours_changes(FLIPPING)
        self.assertAlmostEqual(changes[("hired", "carter", "merchant")][0][0], 50.0 / 300.0)
        self.assertAlmostEqual(changes[("hired", "smith", "producer")][0][1], 50.0 / 400.0)


class MixChanges(unittest.TestCase):
    def test_a_goods_output_move_is_a_share_of_all_output(self):
        changes = mix_changes(FLIPPING, "output_by_good", "made")
        self.assertAlmostEqual(changes[("made", "steel")][0][0], 100.0 / 1000.0)
        self.assertEqual(changes[("made", "grain")][0], [0.0, 0.0, 0.0])

    def test_stock_held_is_read_against_all_output_too(self):
        self.assertEqual(mix_changes(FLIPPING, "stock_by_good", "held")[("held", "steel")][0], [0.0, 0.0, 0.0])


class CoinChanges(unittest.TestCase):
    def test_a_holders_move_is_a_share_of_the_money_stock(self):
        changes = coin_changes(FLIPPING)
        self.assertAlmostEqual(changes[("coin", "merchants")][0][0], 0.05)
        self.assertEqual(changes[("coin", "households")][0], [0.0, 0.0, 0.0])


class SettleChanges(unittest.TestCase):
    def test_each_years_gap_by_settle_quantity(self):
        states = [{"price_level": 1.0, "rate": 0.05, "real_output": 100.0, "hired_hours": 10.0, "inventory_value": 5.0, "unmet_need": 0.0,
                   "food_need": 50.0, "prices": {"steel": 2.0}, "price_weights": {"steel": 1.0}},
                  {"price_level": 1.1, "rate": 0.05, "real_output": 100.0, "hired_hours": 9.0, "inventory_value": 5.0, "unmet_need": 0.0,
                   "food_need": 50.0, "prices": {"steel": 2.2}, "price_weights": {"steel": 1.0}}]
        changes = settle_changes(states)
        self.assertAlmostEqual(changes["price_level"][0], 0.1)
        self.assertAlmostEqual(changes["hired_hours"][0], 0.1)
        self.assertAlmostEqual(changes["prices"][0], 0.1)
        self.assertEqual(changes["real_output"], [0.0])


class Ranked(unittest.TestCase):
    def test_the_series_with_the_largest_change_left_come_first_with_their_flip_share(self):
        series = dict(flow_changes(FLIPPING, "bought"))
        series.update(hours_changes(FLIPPING))
        found = ranked(series, stretch_years=2, shown=2)
        self.assertEqual([name for name, _decay, _reversals in found], [("hired", "carter", "merchant"), ("hired", "smith", "producer")])
        self.assertEqual(found[0][2], 1.0)
        self.assertAlmostEqual(found[0][1]["plateau"], 50.0 / 300.0)

    def test_a_series_that_never_moves_is_left_out(self):
        names = [name for name, _decay, _reversals in ranked(flow_changes(FLIPPING, "bought"), 2, 10)]
        self.assertEqual(names, [("bought", "steel", "merchant")])


class TwinGaps(unittest.TestCase):
    def test_the_largest_difference_between_two_runs_each_year(self):
        one = [{"price_level": 1.0, "rate": 0.05, "real_output": 100.0, "hired_hours": 10.0, "wage": 1.0},
               {"price_level": 1.0, "rate": 0.05, "real_output": 100.0, "hired_hours": 10.0, "wage": 1.0}]
        other = [{"price_level": 1.05, "rate": 0.05, "real_output": 100.0, "hired_hours": 10.0, "wage": 1.0},
                 {"price_level": 1.0, "rate": 0.05, "real_output": 101.0, "hired_hours": 10.0, "wage": None}]
        gaps = twin_gaps(one, other)
        self.assertAlmostEqual(gaps[0], 0.05)
        self.assertAlmostEqual(gaps[1], 0.01)
        by_quantity = twin_gaps_by_quantity(one, other)
        self.assertAlmostEqual(by_quantity["price_level"][0], 0.05)
        self.assertEqual(by_quantity["price_level"][1], 0.0)
        self.assertAlmostEqual(by_quantity["real_output"][1], 0.01)
        self.assertEqual(by_quantity["wage"], [0.0, 0.0])


if __name__ == "__main__":
    unittest.main()

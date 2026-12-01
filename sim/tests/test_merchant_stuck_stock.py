"""merchant_stuck_stock: stock a merchant holds for a route and cannot crew is offered where it stands, and the coin set
aside to carry what it keeps does not buy new cargo. The plain rules, then `merchants.orders` given them."""

QUICK_TOPIC = True

import unittest

from sim.economy import merchants
from sim.economy import rule_sets
from sim.economy.merchant_stuck_stock import (all_cash, all_the_cargo_sized, by_the_hours_the_stocks_need, by_the_plans_share,
                                              carriage_set_aside, cash_less_carriage, crewed_share_by_tile, hours_left_for_new_cargo,
                                              hours_needed_by_stock, kept_whole, left_unbid, part_it_cannot_carry, spread_over_the_turn,
                                              stock_kept_apart_from_cargo, stock_kept_counts_as_cargo, with_unbid, within_the_crew_hired)
from sim.tests.test_economy_merchants import CARRIAGE_PER_UNIT, SPECS, View, merchant, world


def tile_of(key):
    return key.split("|", 1)[1]


class CrewedShareByTile(unittest.TestCase):
    def test_the_share_of_a_tiles_wanted_hours_that_was_hired(self):
        shares = crewed_share_by_tile({"carter|a": 100.0, "carter|b": 40.0}, {"carter|a": 25.0, "carter|b": 40.0}, tile_of)
        self.assertEqual(shares, {"a": 0.25, "b": 1.0})

    def test_the_scarcest_trade_of_a_tile_sets_its_share(self):
        shares = crewed_share_by_tile({"carter|a": 100.0, "boatman|a": 50.0}, {"carter|a": 80.0, "boatman|a": 10.0}, tile_of)
        self.assertAlmostEqual(shares["a"], 0.2)

    def test_nothing_hired_is_no_share_and_more_than_wanted_is_the_whole(self):
        shares = crewed_share_by_tile({"carter|a": 100.0, "carter|b": 10.0}, {"carter|b": 30.0}, tile_of)
        self.assertEqual(shares, {"a": 0.0, "b": 1.0})

    def test_a_tile_the_plan_wants_no_hours_for_is_left_out(self):
        self.assertEqual(crewed_share_by_tile({"carter|a": 0.0}, {"carter|a": 5.0}, tile_of), {})
        self.assertEqual(crewed_share_by_tile({}, {}, tile_of), {})


SALT_A, FISH_A, SALT_C = ("salt", "a"), ("fish", "a"), ("salt", "c")


class ByThePlansShare(unittest.TestCase):
    def test_each_stock_takes_the_share_of_its_tiles_plan_and_the_whole_where_the_tile_has_none(self):
        shares = by_the_plans_share([SALT_A, FISH_A, SALT_C], {"a": 0.25}, lambda: self.fail("the hours are not read"), {"carter|a": 5.0})
        self.assertEqual(shares, {SALT_A: 0.25, FISH_A: 0.25, SALT_C: 1.0})


class ByTheHoursTheStocksNeed(unittest.TestCase):
    def shares(self, needed, hired, stocks=(SALT_A, FISH_A, SALT_C), plan=None):
        return by_the_hours_the_stocks_need(list(stocks), plan or {"a": 0.1, "c": 0.1}, lambda: needed, hired)

    def test_hours_hired_that_cover_what_the_stocks_need_carry_them_whole_whatever_share_of_the_plan_they_are(self):
        needed = {SALT_A: {"carter|a": 20.0}, FISH_A: {"carter|a": 10.0}}
        self.assertEqual(self.shares(needed, {"carter|a": 30.0}), {SALT_A: 1.0, FISH_A: 1.0, SALT_C: 1.0})

    def test_a_key_short_of_hours_cuts_every_stock_that_needs_it_by_the_share_hired(self):
        needed = {SALT_A: {"carter|a": 20.0}, FISH_A: {"carter|a": 10.0}, SALT_C: {"carter|c": 4.0}}
        shares = self.shares(needed, {"carter|a": 12.0, "carter|c": 9.0})
        self.assertAlmostEqual(shares[SALT_A], 0.4)
        self.assertAlmostEqual(shares[FISH_A], 0.4)
        self.assertEqual(shares[SALT_C], 1.0)

    def test_the_scarcest_key_of_a_stocks_haul_sets_its_share(self):
        needed = {SALT_A: {"carter|a": 20.0, "sailor|a": 8.0}}
        shares = self.shares(needed, {"carter|a": 10.0, "sailor|a": 2.0}, stocks=[SALT_A])
        self.assertAlmostEqual(shares[SALT_A], 0.25)

    def test_a_key_nothing_was_hired_of_carries_nothing(self):
        needed = {SALT_A: {"carter|a": 20.0}}
        self.assertEqual(self.shares(needed, {}, stocks=[SALT_A]), {SALT_A: 0.0})
        self.assertEqual(self.shares(needed, {"carter|a": -1.0}, stocks=[SALT_A]), {SALT_A: 0.0})

    def test_a_stock_whose_haul_needs_no_crew_is_carried_whole(self):
        self.assertEqual(self.shares({}, {}, stocks=[SALT_A]), {SALT_A: 1.0})

    def test_with_no_plan_to_hire_for_yet_every_stock_is_carried_whole(self):
        needed = {SALT_A: {"carter|a": 20.0}}
        self.assertEqual(by_the_hours_the_stocks_need([SALT_A], {}, lambda: self.fail("the hours are not read"), None), {SALT_A: 1.0})


class HoursNeededByStock(unittest.TestCase):
    def per_tonne(self, source, destination):
        return {("a", "b"): (("carter|a", 3.0),), ("a", "c"): (("carter|a", 5.0), ("sailor|a", 2.0))}.get((source, destination), ())

    def test_each_legs_units_as_tonnes_times_the_hauls_hours_a_tonne_summed_by_crew_key(self):
        routes = {SALT_A: (("b", "area_b", 1.0), ("c", "area_c", 3.0))}
        needed = hours_needed_by_stock({SALT_A: 8.0}, routes, {"salt": 0.5}, self.per_tonne)
        self.assertAlmostEqual(needed[SALT_A]["carter|a"], 2.0 * 0.5 * 3.0 + 6.0 * 0.5 * 5.0)
        self.assertAlmostEqual(needed[SALT_A]["sailor|a"], 6.0 * 0.5 * 2.0)

    def test_a_leg_that_ends_where_the_stock_stands_and_a_stock_off_every_route_need_nothing(self):
        routes = {SALT_A: (("a", "area_a", 1.0),)}
        self.assertEqual(hours_needed_by_stock({SALT_A: 8.0, FISH_A: 3.0}, routes, {"salt": 1.0, "fish": 1.0}, self.per_tonne), {})


class HoursLeftForNewCargo(unittest.TestCase):
    def test_the_hours_hired_less_what_the_stocks_kept_for_routes_need(self):
        needed = {SALT_A: {"carter|a": 20.0}, FISH_A: {"carter|a": 10.0, "sailor|a": 4.0}}
        left = hours_left_for_new_cargo({"carter|a": 50.0, "sailor|a": 4.0, "carter|c": 7.0}, needed, {SALT_A: 1.0, FISH_A: 0.5})
        self.assertEqual(left, {"carter|a": 25.0, "sailor|a": 2.0, "carter|c": 7.0})

    def test_never_below_nothing_and_a_stock_with_no_share_named_is_kept_whole(self):
        left = hours_left_for_new_cargo({"carter|a": 5.0}, {SALT_A: {"carter|a": 20.0}}, {})
        self.assertEqual(left, {"carter|a": 0.0})

    def test_with_no_plan_to_hire_for_there_is_no_figure(self):
        self.assertIsNone(hours_left_for_new_cargo(None, {SALT_A: {"carter|a": 20.0}}, {SALT_A: 1.0}))


class CargoTheCrewCarries(unittest.TestCase):
    ROWS = [{"carter|a": 30.0}, {"carter|a": 10.0, "sailor|a": 6.0}, {"carter|c": 5.0}, {}]

    def test_under_the_search_rules_all_the_cargo_sized_is_bid_for(self):
        shares = all_the_cargo_sized(3, lambda: self.fail("the hours are not read"), lambda: self.fail("the hours are not read"))
        self.assertEqual(shares, [1.0, 1.0, 1.0])

    def test_with_no_plan_to_hire_for_yet_all_of_it_is_bid_for(self):
        self.assertEqual(within_the_crew_hired(4, lambda: self.fail("the hours are not read"), lambda: None), [1.0, 1.0, 1.0, 1.0])

    def test_hours_left_that_cover_the_cargo_leave_it_whole(self):
        shares = within_the_crew_hired(4, lambda: self.ROWS, lambda: {"carter|a": 40.0, "sailor|a": 6.0, "carter|c": 9.0})
        self.assertEqual(shares, [1.0, 1.0, 1.0, 1.0])

    def test_a_key_short_of_hours_cuts_every_row_that_needs_it_by_the_share_left(self):
        shares = within_the_crew_hired(4, lambda: self.ROWS, lambda: {"carter|a": 10.0, "sailor|a": 6.0, "carter|c": 9.0})
        self.assertEqual(shares, [0.25, 0.25, 1.0, 1.0])

    def test_the_scarcest_key_of_a_rows_haul_sets_its_share(self):
        shares = within_the_crew_hired(4, lambda: self.ROWS, lambda: {"carter|a": 20.0, "sailor|a": 0.6, "carter|c": 9.0})
        self.assertAlmostEqual(shares[0], 0.5)
        self.assertAlmostEqual(shares[1], 0.1)

    def test_a_key_none_was_hired_of_bids_for_none_of_the_cargo_that_needs_it(self):
        shares = within_the_crew_hired(4, lambda: self.ROWS, lambda: {"carter|a": 40.0, "sailor|a": 6.0})
        self.assertEqual(shares, [1.0, 1.0, 0.0, 1.0])


class LeftUnbid(unittest.TestCase):
    def test_the_hours_and_the_carriage_money_of_the_cargo_cut_by_crew_key(self):
        rows = [{"carter|a": 30.0}, {"carter|a": 10.0, "sailor|a": 30.0}, {"carter|c": 5.0}]
        hours, money = left_unbid(rows, [0.5, 0.25, 1.0], [12.0, 8.0, 3.0])
        self.assertEqual(hours, {"carter|a": 15.0 + 7.5, "sailor|a": 22.5})
        self.assertAlmostEqual(money["carter|a"], 6.0 + 6.0 * 10.0 / 40.0)
        self.assertAlmostEqual(money["sailor|a"], 6.0 * 30.0 / 40.0)

    def test_cargo_bid_for_whole_leaves_nothing(self):
        self.assertEqual(left_unbid([{"carter|a": 30.0}], [1.0], [12.0]), ({}, {}))


class WithUnbid(unittest.TestCase):
    def test_the_unbid_figures_are_added_key_by_key(self):
        self.assertEqual(with_unbid({"carter|a": 4.0, "sailor|a": 1.0}, {"carter|a": 6.0, "carter|c": 2.0}),
                         {"carter|a": 10.0, "sailor|a": 1.0, "carter|c": 2.0})

    def test_with_nothing_unbid_the_figures_come_back_as_they_are(self):
        wanted = {"carter|a": 4.0}
        self.assertIs(with_unbid(wanted, {}), wanted)


ROOM = 1e9      # more room at the destinations than any stock here


class StockOfferedWhereItStands(unittest.TestCase):
    def test_under_the_search_rules_stock_on_a_route_is_kept_whole(self):
        for share in (0.0, 0.4, 1.0):
            self.assertEqual(kept_whole(10.0, share, 0.0), 0.0)

    def test_the_part_the_crew_cannot_carry_is_offered(self):
        self.assertEqual(part_it_cannot_carry(10.0, 1.0, ROOM), 0.0)
        self.assertEqual(part_it_cannot_carry(10.0, 0.0, ROOM), 10.0)
        self.assertAlmostEqual(part_it_cannot_carry(10.0, 0.25, ROOM), 7.5)

    def test_the_part_the_destinations_have_no_room_for_is_offered(self):
        self.assertAlmostEqual(part_it_cannot_carry(10.0, 1.0, 4.0), 6.0)
        self.assertEqual(part_it_cannot_carry(10.0, 1.0, 0.0), 10.0)

    def test_the_lesser_of_crew_and_room_is_carried(self):
        self.assertAlmostEqual(part_it_cannot_carry(10.0, 0.25, 1.0), 9.0)
        self.assertAlmostEqual(part_it_cannot_carry(10.0, 0.25, 6.0), 7.5)

    def test_a_share_outside_nothing_to_all_counts_as_the_nearer_end(self):
        self.assertEqual(part_it_cannot_carry(10.0, 1.7, ROOM), 0.0)
        self.assertEqual(part_it_cannot_carry(10.0, -0.3, ROOM), 10.0)

    def test_no_stock_offers_nothing(self):
        self.assertEqual(part_it_cannot_carry(0.0, 0.0, ROOM), 0.0)


class CashForNewCargo(unittest.TestCase):
    def test_under_the_search_rules_all_the_cash_buys(self):
        self.assertEqual(all_cash(100.0, 30.0), 100.0)
        self.assertEqual(all_cash(100.0, 30.0, 500.0), 100.0)

    def test_the_carriage_set_aside_is_taken_off_and_never_below_nothing(self):
        self.assertEqual(cash_less_carriage(100.0, 30.0), 70.0)
        self.assertEqual(cash_less_carriage(100.0, 130.0), 0.0)
        self.assertEqual(cash_less_carriage(100.0, 0.0), 100.0)
        self.assertEqual(cash_less_carriage(100.0, 30.0, 500.0), 70.0)


class SpreadOverTheTurn(unittest.TestCase):
    def test_a_merchant_holding_only_coin_lays_out_half_of_it(self):
        self.assertEqual(spread_over_the_turn(100.0, 0.0, 0.0), 50.0)

    def test_a_merchant_with_as_much_cargo_as_coin_lays_out_all_its_coin(self):
        self.assertEqual(spread_over_the_turn(50.0, 0.0, 50.0), 50.0)

    def test_a_merchant_with_more_cargo_than_coin_lays_out_no_more_than_its_coin(self):
        self.assertEqual(spread_over_the_turn(20.0, 0.0, 80.0), 20.0)

    def test_the_carriage_set_aside_still_comes_off_the_coin(self):
        self.assertEqual(spread_over_the_turn(20.0, 5.0, 80.0), 15.0)
        self.assertEqual(spread_over_the_turn(100.0, 70.0, 0.0), 30.0)
        self.assertEqual(spread_over_the_turn(10.0, 30.0, 0.0), 0.0)

    def test_cargo_with_no_value_to_read_counts_for_nothing(self):
        self.assertEqual(spread_over_the_turn(100.0, 0.0, -5.0), 50.0)

    def laid_out_over_years(self, coin, cargo, years, rule):
        """A merchant whose cargo sells the year after it is bought, for what it paid: what it lays out each year."""
        laid_out = []
        for _year in range(years):
            spent = rule(coin, 0.0, cargo)
            laid_out.append(spent)
            coin, cargo = coin - spent + cargo, spent
        return laid_out

    def test_a_merchant_that_starts_with_all_its_capital_in_coin_lays_out_the_same_every_year(self):
        self.assertEqual(self.laid_out_over_years(100.0, 0.0, 5, spread_over_the_turn), [50.0, 50.0, 50.0, 50.0, 50.0])

    def test_spending_all_its_coin_it_lays_out_everything_one_year_and_nothing_the_next(self):
        self.assertEqual(self.laid_out_over_years(100.0, 0.0, 4, cash_less_carriage), [100.0, 0.0, 100.0, 0.0])

    def test_uneven_pools_of_coin_and_cargo_even_out(self):
        laid_out = self.laid_out_over_years(80.0, 20.0, 4, spread_over_the_turn)
        self.assertEqual(laid_out, [50.0, 50.0, 50.0, 50.0])

    def test_which_rule_each_set_runs(self):
        self.assertIs(rule_sets.RULE_SETS["search"].merchant_cash_for_new_cargo, all_cash)
        self.assertIs(rule_sets.RULE_SETS["clearing"].merchant_cash_for_new_cargo, spread_over_the_turn)


class CarriageSetAside(unittest.TestCase):
    def test_the_units_kept_are_shared_over_the_legs_by_weight_at_each_legs_carriage(self):
        legs = (("b", "area_b", 3.0), ("c", "area_c", 1.0))
        carriage = {("b", "area_b"): 2.0, ("c", "area_c"): 10.0}
        self.assertAlmostEqual(carriage_set_aside(8.0, carriage, legs), 6.0 * 2.0 + 2.0 * 10.0)

    def test_a_leg_with_no_carriage_named_costs_nothing_and_nothing_kept_sets_nothing_aside(self):
        legs = (("b", "area_b", 1.0),)
        self.assertEqual(carriage_set_aside(8.0, {}, legs), 0.0)
        self.assertEqual(carriage_set_aside(0.0, {("b", "area_b"): 2.0}, legs), 0.0)


def ordered(cash, held, shares=None, clearing=False, price_a=2.0, price_b=5.0, **crew):
    """The orders of a merchant on the two-tile world: salt is cheap on `a` and dear on `b`, a unit costs CARRIAGE_PER_UNIT to carry."""
    carriage, area_map, area_a, area_b = world()
    who = merchant()
    who.expected_prices = {("salt", area_a["salt"]): price_a, ("salt", area_b["salt"]): price_b}
    who.expected_volumes = {("salt", area_b["salt"]): 100.0}
    rules = dict(stock_offered_where_it_stands=part_it_cannot_carry, cash_for_new_cargo=cash_less_carriage) if clearing else {}
    rules.update(crew)
    return merchants.orders(who, View({}), carriage, area_map, cash, held, SPECS, 0.0, crewed_share_by_tile=shares, **rules)


def bid_for(orders):
    return sum(bid.floor_quantity + bid.flexible_quantity for bid in orders.bids)


def two_hours_a_tonne(_source, _destination):
    return (("carter|a", 2.0),)


class OrdersWithTheCrewReckonedInHours(unittest.TestCase):
    """Ten units of salt (a tonne each) stand on `a` for the haul to `b`, which takes two carter hours a tonne; the merchant hired half of a
    plan that wanted far more hours than these ten units need."""
    HELD = {("salt", "a"): 10.0}

    def test_by_the_plans_share_half_the_stock_is_offered_and_no_salt_is_bought_where_it_is_offered(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 0.5}, clearing=True)
        self.assertAlmostEqual(offered(orders), 5.0)
        self.assertEqual(bid_for(orders), 0.0)

    def test_by_the_hours_the_stock_needs_the_hired_crew_carries_all_of_it_and_the_merchant_buys(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 0.5}, clearing=True, crewed_share_of_stocks=by_the_hours_the_stocks_need,
                         crew_hours_per_tonne=two_hours_a_tonne, crew_hours_hired={"carter|a": 40.0})
        self.assertEqual(orders.offers, ())
        self.assertGreater(bid_for(orders), 0.0)

    def test_by_the_hours_a_crew_short_of_what_the_stock_needs_leaves_the_rest_on_offer(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 1.0}, clearing=True, crewed_share_of_stocks=by_the_hours_the_stocks_need,
                         crew_hours_per_tonne=two_hours_a_tonne, crew_hours_hired={"carter|a": 5.0})
        self.assertAlmostEqual(offered(orders), 7.5)
        self.assertEqual(bid_for(orders), 0.0)

    def test_a_merchant_with_cargo_standing_where_it_sells_lays_out_more_of_its_coin(self):
        only_coin = ordered(40.0, {}, clearing=True, cash_for_new_cargo=spread_over_the_turn)
        with_cargo = ordered(40.0, {("salt", "b"): 8.0}, clearing=True, cash_for_new_cargo=spread_over_the_turn)       # worth as much as its coin
        self.assertAlmostEqual(sum(bid.budget for bid in with_cargo.bids), 2.0 * sum(bid.budget for bid in only_coin.bids))

    def test_the_search_rules_bid_for_all_the_cargo_sized_and_the_clearing_rules_for_what_the_crew_carries(self):
        self.assertIs(rule_sets.RULE_SETS["search"].merchant_cargo_the_crew_carries, all_the_cargo_sized)
        self.assertIs(rule_sets.RULE_SETS["clearing"].merchant_cargo_the_crew_carries, within_the_crew_hired)

    def test_the_search_rules_take_the_plans_share_and_the_clearing_rules_the_hours(self):
        self.assertIs(rule_sets.RULE_SETS["search"].merchant_crewed_share_of_stocks, by_the_plans_share)
        self.assertIs(rule_sets.RULE_SETS["clearing"].merchant_crewed_share_of_stocks, by_the_hours_the_stocks_need)


def offered(orders, tile="a"):
    return sum(offer.quantity for offer in orders.offers if offer.tile == tile)


class OrdersWithStockOnARoute(unittest.TestCase):
    HELD = {("salt", "a"): 10.0}

    def test_as_before_stock_on_a_tile_a_route_starts_from_is_not_offered(self):
        self.assertEqual(ordered(0.0, self.HELD).offers, ())
        self.assertEqual(ordered(0.0, self.HELD, shares={"a": 0.0}).offers, ())

    def test_with_no_crew_hired_the_whole_of_it_is_offered_where_it_stands(self):
        orders = ordered(0.0, self.HELD, shares={"a": 0.0}, clearing=True)
        self.assertAlmostEqual(offered(orders), 10.0)
        self.assertAlmostEqual(orders.offers[0].reservation_price, 2.0)      # its holding reservation: no interest, salt keeps

    def test_with_part_of_the_crew_hired_the_part_it_cannot_carry_is_offered(self):
        self.assertAlmostEqual(offered(ordered(0.0, self.HELD, shares={"a": 0.25}, clearing=True)), 7.5)

    def test_with_the_crew_hired_or_no_plan_yet_nothing_is_offered(self):
        self.assertEqual(ordered(0.0, self.HELD, shares={"a": 1.0}, clearing=True).offers, ())
        self.assertEqual(ordered(0.0, self.HELD, shares={}, clearing=True).offers, ())
        self.assertEqual(ordered(0.0, self.HELD, clearing=True).offers, ())

    def test_stock_with_a_crew_and_no_room_where_it_was_going_is_offered_where_it_stands(self):
        carriage, area_map, area_a, area_b = world()
        who = merchant()
        who.expected_prices = {("salt", area_a["salt"]): 2.0, ("salt", area_b["salt"]): 5.0}
        who.expected_volumes = {("salt", area_b["salt"]): 0.0}        # the market it was bound for takes nothing
        orders = merchants.orders(who, View({}), carriage, area_map, 0.0, self.HELD, SPECS, 0.0, crewed_share_by_tile={"a": 1.0},
                                  stock_offered_where_it_stands=part_it_cannot_carry, cash_for_new_cargo=cash_less_carriage)
        self.assertAlmostEqual(offered(orders), 10.0)

    def test_stock_off_every_route_is_offered_whole_under_either_rule(self):
        held = {("salt", "b"): 4.0}        # salt is dear on b: no route leaves it
        self.assertAlmostEqual(offered(ordered(0.0, held), "b"), 4.0)
        self.assertAlmostEqual(offered(ordered(0.0, held, shares={"b": 0.0}, clearing=True), "b"), 4.0)

    def test_the_route_is_kept_for_what_stays(self):
        carriage, area_map, area_a, area_b = world()
        who = merchant()
        who.expected_prices = {("salt", area_a["salt"]): 2.0, ("salt", area_b["salt"]): 5.0}
        who.expected_volumes = {("salt", area_b["salt"]): 100.0}
        merchants.orders(who, View({}), carriage, area_map, 0.0, self.HELD, SPECS, 0.0, crewed_share_by_tile={"a": 0.25},
                         stock_offered_where_it_stands=part_it_cannot_carry, cash_for_new_cargo=cash_less_carriage)
        self.assertIn(("salt", "a"), who.routes)


class OrdersBuyWithTheCashLeftAfterCarriage(unittest.TestCase):
    HELD = {("salt", "a"): 10.0}
    CASH = 30.0
    OUTLAY = 2.0 + CARRIAGE_PER_UNIT

    def bought(self, orders):
        return sum(bid.flexible_quantity for bid in orders.bids)

    def test_as_before_all_the_cash_buys(self):
        self.assertAlmostEqual(self.bought(ordered(self.CASH, self.HELD, shares={"a": 1.0})),
                               self.CASH * (1.0 - merchants.BUDGET_SAFETY_SHARE) / self.OUTLAY)

    def test_the_carriage_of_the_stock_kept_is_set_aside_first(self):
        left = (self.CASH - 10.0 * CARRIAGE_PER_UNIT) * (1.0 - merchants.BUDGET_SAFETY_SHARE)
        self.assertAlmostEqual(self.bought(ordered(self.CASH, self.HELD, shares={"a": 1.0}, clearing=True)), left / self.OUTLAY)

    def test_only_the_stock_kept_sets_carriage_aside(self):
        # a quarter crewed: 2.5 units stay on the route, 7.5 are offered where they stand
        left = (self.CASH - 2.5 * CARRIAGE_PER_UNIT) * (1.0 - merchants.BUDGET_SAFETY_SHARE)
        orders = ordered(self.CASH, self.HELD, shares={"a": 0.25}, clearing=True)
        self.assertAlmostEqual(self.bought(orders), 0.0)        # it does not buy a good where it is selling its own
        self.assertAlmostEqual(offered(orders), 7.5)
        self.assertGreater(left, 0.0)

    def test_carriage_beyond_the_cash_buys_nothing(self):
        self.assertEqual(ordered(5.0, self.HELD, shares={"a": 1.0}, clearing=True).bids, ())


def ordered_with_crew(cash, hours_hired, rule=within_the_crew_hired):
    """(the merchant, its orders) on the two-tile world with nothing held: salt at two a unit on `a` sells at five on `b`, a tonne a unit,
    two carter hours a tonne; `hours_hired` is what it hired this year by crew key (None: it has no plan yet)."""
    carriage, area_map, area_a, area_b = world()
    who = merchant()
    who.expected_prices = {("salt", area_a["salt"]): 2.0, ("salt", area_b["salt"]): 5.0}
    who.expected_volumes = {("salt", area_b["salt"]): 100.0}
    orders = merchants.orders(who, View({}), carriage, area_map, cash, {}, SPECS, 0.0, cargo_the_crew_carries=rule,
                              crew_hours_per_tonne=two_hours_a_tonne, crew_hours_hired=hours_hired)
    return who, orders


class OrdersWithinTheCrewHired(unittest.TestCase):
    def test_with_no_plan_yet_it_bids_for_all_it_sized_and_leaves_nothing_unbid(self):
        who, orders = ordered_with_crew(30.0, None)
        unlimited = bid_for(orders)
        self.assertGreater(unlimited, 5.0)
        self.assertEqual((who.crew_hours_unbid, who.crew_money_unbid), ({}, {}))

    def test_it_bids_for_the_cargo_its_hired_hours_carry_and_keeps_the_rest_for_the_plan(self):
        _who, unlimited = ordered_with_crew(30.0, None)
        sized = bid_for(unlimited)
        who, orders = ordered_with_crew(30.0, {"carter|a": 10.0})
        self.assertAlmostEqual(bid_for(orders), 5.0)
        self.assertAlmostEqual(who.crew_hours_unbid["carter|a"], (sized - 5.0) * 2.0)
        self.assertAlmostEqual(who.crew_money_unbid["carter|a"], (sized - 5.0) * CARRIAGE_PER_UNIT)
        self.assertEqual(who.routes[("salt", "a")][0][:2], ("b", who.routes[("salt", "a")][0][1]))

    def test_with_a_plan_and_no_crew_hired_it_bids_for_nothing_and_wants_the_hours_next_year(self):
        _who, unlimited = ordered_with_crew(30.0, None)
        who, orders = ordered_with_crew(30.0, {})
        self.assertEqual(orders.bids, ())
        self.assertAlmostEqual(who.crew_hours_unbid["carter|a"], bid_for(unlimited) * 2.0)

    def test_hours_enough_for_the_cargo_change_nothing(self):
        _who, unlimited = ordered_with_crew(30.0, None)
        who, orders = ordered_with_crew(30.0, {"carter|a": 1000.0})
        self.assertEqual(bid_for(orders), bid_for(unlimited))
        self.assertEqual(who.crew_hours_unbid, {})

    def test_under_the_search_rule_the_hours_hired_do_not_hold_the_cargo(self):
        _who, unlimited = ordered_with_crew(30.0, None)
        who, orders = ordered_with_crew(30.0, {"carter|a": 10.0}, rule=all_the_cargo_sized)
        self.assertEqual(bid_for(orders), bid_for(unlimited))
        self.assertEqual(who.crew_hours_unbid, {})


class StockKeptAndNewCargo(unittest.TestCase):
    """Ten units of salt stand on `a` for the haul to `b`, whose market has room for thirty units of the merchant's."""
    HELD = {("salt", "a"): 10.0}

    def test_what_each_rule_says_and_which_set_runs_it(self):
        self.assertFalse(stock_kept_apart_from_cargo())
        self.assertTrue(stock_kept_counts_as_cargo())
        self.assertIs(rule_sets.RULE_SETS["search"].merchant_stock_kept_counts_as_cargo, stock_kept_apart_from_cargo)
        self.assertIs(rule_sets.RULE_SETS["clearing"].merchant_stock_kept_counts_as_cargo, stock_kept_counts_as_cargo)

    def test_kept_apart_the_stock_takes_none_of_the_room_new_cargo_is_sized_in(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 1.0}, clearing=True)
        self.assertAlmostEqual(bid_for(orders), 30.0)

    def test_counted_as_cargo_the_stock_kept_takes_its_part_of_the_room(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 1.0}, clearing=True, stock_kept_counts_as_cargo=True)
        self.assertAlmostEqual(bid_for(orders), 20.0)

    def test_kept_apart_a_part_on_offer_stops_all_buying_of_the_good_there(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 0.5}, clearing=True)
        self.assertEqual(bid_for(orders), 0.0)

    def test_counted_as_cargo_the_merchant_buys_what_the_room_still_takes_beside_the_part_it_keeps(self):
        orders = ordered(1000.0, self.HELD, shares={"a": 0.5}, clearing=True, stock_kept_counts_as_cargo=True)
        self.assertAlmostEqual(offered(orders), 5.0)
        self.assertAlmostEqual(bid_for(orders), 25.0)


if __name__ == "__main__":
    unittest.main()


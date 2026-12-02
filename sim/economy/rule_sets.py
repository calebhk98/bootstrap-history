"""The rule sets of the yearly economy: which rule each swappable phase of the year runs.

A setup names one (`EconomySetup.rule_set`); a phase asks `of(setup)` for its rule and calls it, so no phase tests the
name. `SEARCH` is the set the economy was built with: workers and employers find a wage over rounds of search, and
sellers search for their asks. `CLEARING` finds the value that clears a market inside the year and moves what carries
between years a fixed share of the way to it. Adding a set is one entry here."""
from dataclasses import dataclass
from typing import Callable, Dict

import numpy as np

from sim.labour.api import clear_labour_at_one_wage, clear_labour_at_one_wage_in_own_bands, clear_labour_by_search

from . import (basket_counted, close_pack, coin_cost, credit_claims, durable_stock, entry, goods_clear_one_price, goods_good_clear, goods_respend_year, households_store,
               input_orders_after_hiring, input_worth, labour_ask_floor, labour_demand, land_bid, lender_ask, market_memory_offers,
               making_cost_alone, merchant_expectations, merchant_route_shares, merchant_stuck_stock, merchant_volume_news, merchant_wage_loans, need_mix_prices, opening_issuer_coin, opening_purse,
               opening_recipe_shares, outside_option_step, plot_hours_value, plot_means, plot_plan, plot_spare, price_step,
               rate_step, servant_hours_counted, spin_up_coin, spin_up_migration, spin_up_seats, spin_up_stop, spin_up_trim, spin_up_valued, stock_supply,
               unkept_goods)
from .setup import DEFAULT_RULE_SET as SEARCH

CLEARING = "clearing"


@dataclass(frozen=True)
class RuleSet:
    sales_the_plan_holds_to: Callable   # (each producer's expected sales in runs, whether nothing it makes keeps a year) -> the sales its plan holds its runs to; NaN: its stock alone holds them
    expected_sales_after_close: Callable   # (the close's expected sales, last year's, the year's takings, what a run was expected to bring in,
                                           #  whether nothing it makes keeps a year, the share moved a year) -> each producer's expected sales in runs
    producer_labour_bids: Callable  # (setup, record, view, the year's plans, the labour bid table): the producers' bids written
    labour_clearing: Callable       # (the labour core's state, its year inputs) -> the year's clearings, the state written
    goods_clearing: Callable        # (clearing context, good, good id) -> the good's `GoodClearing`
    goods_respend: Callable         # (setup, record, view, ledger, the markets with stock left, basket of a cohort, orders): households' later rounds
    close_constants: Callable       # () -> the close kernel's numbers, in its order
    coin_charge: Callable           # (setup, view) -> the share of what a run pays in advance that its coin costs (coin_cost.py)
    merchant_volumes: Callable      # (deliveries by market, (market, unmet demand) pairs) -> the volume of each market merchants learn
    input_orders_after_hiring: Callable   # (setup, record, view, the year's plans, the ledger): the plans' input orders re-sized once the hours are hired
    rate_remembered: Callable       # (the rate remembered, None for none; the rate the year's lending cleared at; struck=, owed_before=: principal) -> the rate the economy remembers
    merchant_stock_offered_where_it_stands: Callable   # (units of a stock held for a route, the share of its tile's carriage plan that is crewed, the room at its destinations) -> units offered where they stand
    merchant_cash_for_new_cargo: Callable   # (a merchant's cash, the coin carrying the stock it keeps for routes will cost, what it expects to sell the stock it holds for) -> the cash that buys new cargo
    merchant_crewed_share_of_stocks: Callable   # (the stocks a merchant holds for routes, the share of its carriage plan crewed by tile, () -> the crew hours each stock needs by crew key, the hours it hired by crew key) -> the share of each stock its crew can carry (merchant_stuck_stock.py)
    merchant_cargo_the_crew_carries: Callable   # (the number of rows of cargo a merchant sized, () -> the crew hours each row needs by crew key, () -> the hours of its hired crew still free by crew key) -> the share of each row it bids for (merchant_stuck_stock.py)
    merchant_expectation_speed: Callable   # () -> the share of the gap between what a merchant expected and what the year showed that it closes (merchant_expectations.py)
    merchant_cargo_by_route: Callable   # (the candidate rows' destination and source slots, outlays and gains over outlay, the coin for cargo, the slots' volumes, stock held and commitments, the three market shares, the gain at which a route is filled) -> the units bid for on each row (merchant_route_shares.py)
    merchant_stock_kept_counts_as_cargo: Callable   # () -> whether the stock a merchant keeps for a route takes up the room of the markets it is bound for when new cargo is sized, a part of it on offer stopping no buying (merchant_stuck_stock.py)
    ground_bid: Callable            # (buyer, good, area, tile, what a hectare earns a year, the going price, the capitalising rate, hectares its hands can work, its cash) -> its bid for cleared ground, or None (land_bid.py)
    merchant_wage_loan: Callable    # (the loan a merchant wants for its carriers' wages, its capital, its debt) -> the loan it asks for (None: none)
    memory_making_costs: Callable   # (setup, record) -> {good: what it costs to make}, as the market memory reads it in a year a market traded nothing
    memory_cost_of_costless: Callable   # (a market's remembered price, None for none) -> what its memory plans from where its good has no making cost (None: nothing)
    servant_hours_counted_on: Callable    # (hours of household work a cohort planned to hire last year, hours of that need it went without) ->
                                          #  (the hours its next plan starts from, the most it counts on being served: None for whatever it plans)
    plot_return_for_hours_kept: Callable  # (priced needs, plot options, fertility, a worker's hours, people a worker keeps, hectares an hour takes by recipe,
                                          #  hectares held a worker, the state's share by good, hours the plot takes a worker) -> the return the hours kept are read from
    opening_issuer_coin: Callable   # (setup, the opening's record, its view) -> the coin the money's issuer opens holding
    opening_purse_for_grown_floors: Callable     # (extra spending by cohort) -> the extra the purses are struck with (opening_purse.py)
    owners_restake_gated: Callable       # () -> how the test that a run pays after its plant's recovery stands on an owner's stake: whole or not, by share, untested (entry.py)
    default_memory_fades_with_none_due: Callable     # () -> whether remembered defaults fade in a year no loan falls due (credit_claims.py)
    lender_asks: Callable            # (funds offers) -> the offers as the credit market reads their asks (lender_ask.py)
    durable_gap_wear_paces: Callable   # () -> how many times the share of a durable that wears in a year a household may close of the gap
                                       #  to the stock it wants (durable_stock.gap_share); infinite: the declared share alone
    durables_kept_while_used: Callable   # () -> whether all a household holds of a durable it uses stays in use, out of the store it sells from (durable_stock.stock_in_use)
    outside_option_stepped: Callable    # (what a worker had to earn last year by tile, this year's figures as priced) -> the figures the labour market reads (outside_option_step.py)
    spin_up_trims_workforce: Callable   # () -> whether the spin-up cuts each skilled trade to the hours employers plan to want (workforce_settle.py)
    spin_up_moves_workers: Callable     # () -> whether workers move between labour areas in the hidden years (spin_up_migration.py)
    basket_quantity_counted: Callable   # (a basket good's opening quantity, what its markets usually trade) -> the quantity the price level counts
    basket_prices_counted: Callable     # (the year's price by good, the prices the level counted last year, the goods a market of which traded this year) -> the prices the level counts (basket_counted.py)
    spin_up_stops_early: Callable       # () -> whether the spin-up's first stage ends on its first quiet year (spin_up_stop.py)
    spin_up_first_stage_years: Callable # (the first stage's declared bound in years) -> the most years the stage runs (spin_up_stop.py)
    spin_up_seats: Callable             # (the year's schools, whether the economy is settling, working people by labour area, the (trade, area) of each labour market) -> the schools the labour core trains through (spin_up_seats.py)
    spin_up_valued: Callable            # (the year's prices by good, quantities made, quantities producers hold) -> what the settle check reads changes in output and stock from beside the opening-price values (None: those alone; spin_up_valued.py)
    store_gap_share: Callable           # () -> the share of the gap between the store of wealth a holder has and the one it wants that it closes in a year (None: the whole gap, once beyond a band; households_store.py)
    need_mix_on_usual_prices: Callable  # () -> whether a household chooses the mix of goods within a need on what each has usually cost, where not on the prices on offer (need_mix_prices.py)
    untraded_quote_step: Callable       # (the quote of a market that traded nothing, last year's price) -> the price the quote is remembered at (price_step.py)
    years_price_move: Callable          # (a market's clearing price, the price the year's move is measured from) -> the year's price (price_step.py)
    bid_quote_remembered: Callable      # (a market's best unfilled bid, the price it remembers) -> the bid as its memory reads it in a year with bids and nothing on offer (market_memory_offers.py)
    input_top_reckoned_alone: Callable  # () -> whether the most a producer bids for an input is what its run would pay for that input alone, where not a rise shared with the run's other inputs (input_worth.py)
    input_coin_split: Callable          # (each input order's cost, what each is worth above it, its owner, each owner's coin) -> the orders' budgets (input_orders_after_hiring.py)
    recipe_shares_of_a_good: Callable   # (what a unit of a good costs by each recipe that makes it, cheapest first) -> the share of the good each makes at the opening (None: the cheapest alone; opening_recipe_shares.py)
    plot_keeps_its_plant: Callable      # () -> whether a household keeps the plant its plot's runs tie up (a plough team) as it keeps its tools (plot_means.py, tool_wear.plant_stock_wanted)
    plot_keeps_what_it_makes_beside: Callable   # () -> whether a household books what its plot's crops make besides them (the straw of its grain), offers it, and leaves what is unsold (plot_spare.py)
    plot_plan_hours_kept: Callable      # (the hours a household's own-plot plan takes) -> the hours of them kept back from hired work whatever the wage (plot_plan.py)
    wage_floor_of_a_worker: Callable    # (priced needs, plot options, fertility, a worker's hours, people a worker keeps, hectares an hour takes by recipe, hectares held, the state's share by good) -> the least a worker sells his year for (labour_ask_floor.py)
    room_for_hours: Callable            # (what a run leaves for its hours at a slice of workplaces, the producer's coin, the value of inputs it holds, the runs staffed through the slice, the inputs' cost a run) -> the most the hours of a run are bid (labour_demand.py)
    plot_means_top: Callable            # (a recipe a plot works, the goods' specs, the wage an hour of it earns) -> {good: the most a unit of its tools or plant is worth to the household} (plot_means.py)
    stock_floor_price: Callable         # (the reservation a seller posted for its stock) -> the price under which its supply curve keeps every unit (stock_supply.py)
    spin_up_coin_wear: Callable         # (coin's declared wear share, whether the economy is settling, the coin stock, coin the mint struck this year net of melting) -> the share of each holding that wears this year (spin_up_coin.py)


def planned_hours_bids(_setup, _record, _view, plans, bid_table) -> None:
    """Each producer bids for the hours of the runs it planned on last year's wage, at what an hour is worth to them."""
    plans.write_labour_bids(bid_table)


def expected_sales_hold(expected_sales, _output_cannot_be_kept=None):
    """A producer plans no more runs than it expects to sell, with its stock brought toward its target."""
    return expected_sales


def hold_to_stock_alone(expected_sales, output_cannot_be_kept=None):
    """A producer plans the runs that pay at the price it expects, less what it holds beyond its target stock spread
    over the years a stock is cleared in (more, when it holds less): the market finds the price that sells them, and
    a pile is worked off. No sales figure holds the runs (NaN to the plan: `plan_kernel.plan_rows`), except those of a
    maker whose goods do not keep a year, which has no stock to hold them and plans to its expected sales
    (unkept_goods.py)."""
    if output_cannot_be_kept is None:
        return np.full_like(expected_sales, np.nan)
    return unkept_goods.stock_alone_where_kept(expected_sales, output_cannot_be_kept)


def schedule_bids_with_coin_cost(setup, record, view, plans, bid_table) -> None:
    """Each producer bids for hours as a schedule over the wage (labour_demand.py), a run's cost counting its coin."""
    labour_demand.write_schedule_bids(setup, record, view, plans, bid_table,
                                      coin_charge=coin_cost.charge_at_the_going_rate(setup, view),
                                      room_for_hours=of(setup).room_for_hours)


def no_respend(_setup, _record, _view, _ledger, _left_markets, _basket_of, _orders) -> None:
    """A market that cleared at one price turned no buyer away at that price: there is no later round."""


RULE_SETS: Dict[str, RuleSet] = {
    SEARCH: RuleSet(sales_the_plan_holds_to=expected_sales_hold, expected_sales_after_close=unkept_goods.expected_sales_as_closed,
                    producer_labour_bids=planned_hours_bids, labour_clearing=clear_labour_by_search,
                    goods_clearing=goods_good_clear.clear_good, goods_respend=goods_respend_year.respend,
                    close_constants=close_pack.constants_array, coin_charge=coin_cost.no_charge,
                    merchant_volumes=merchant_volume_news.delivered_alone,
                    input_orders_after_hiring=input_orders_after_hiring.leave_as_planned,
                    rate_remembered=rate_step.the_cleared_rate,
                    merchant_stock_offered_where_it_stands=merchant_stuck_stock.kept_whole,
                    merchant_cash_for_new_cargo=merchant_stuck_stock.all_cash,
                    merchant_crewed_share_of_stocks=merchant_stuck_stock.by_the_plans_share,
                    merchant_cargo_the_crew_carries=merchant_stuck_stock.all_the_cargo_sized,
                    merchant_cargo_by_route=merchant_route_shares.best_first,
                    ground_bid=land_bid.hectare_bid,
                    merchant_stock_kept_counts_as_cargo=merchant_stuck_stock.stock_kept_apart_from_cargo,
                    merchant_expectation_speed=merchant_expectations.as_a_merchant_sees_its_markets,
                    merchant_wage_loan=merchant_wage_loans.as_wanted,
                    memory_making_costs=making_cost_alone.of_every_good,
                    memory_cost_of_costless=making_cost_alone.no_cost,
                    servant_hours_counted_on=servant_hours_counted.as_planned,
                    plot_return_for_hours_kept=plot_hours_value.return_of_the_next_hour,
                    opening_issuer_coin=opening_issuer_coin.nothing,
                    opening_purse_for_grown_floors=opening_purse.held_for_grown_floors,
                    owners_restake_gated=entry.restake_where_the_plant_is_recovered,
                    default_memory_fades_with_none_due=credit_claims.fades_when_a_loan_falls_due,
                    lender_asks=lender_ask.asks_as_made,
                    durable_gap_wear_paces=durable_stock.unpaced,
                    durables_kept_while_used=durable_stock.sold_when_spare,
                    outside_option_stepped=outside_option_step.as_priced,
                    spin_up_trims_workforce=spin_up_trim.trims,
                    spin_up_moves_workers=spin_up_migration.workers_move,
                    basket_quantity_counted=basket_counted.whole, basket_prices_counted=basket_counted.the_years_figures,
                    spin_up_stops_early=spin_up_stop.on_a_quiet_year,
                    spin_up_first_stage_years=spin_up_stop.the_declared_bound,
                    spin_up_seats=spin_up_seats.by_masters,
                    spin_up_valued=spin_up_valued.at_the_opening_prices,
                    untraded_quote_step=price_step.as_found,
                    years_price_move=price_step.within_a_years_move,
                    bid_quote_remembered=market_memory_offers.bid_quote_as_bid,
                    input_top_reckoned_alone=input_worth.reckoned_with_the_others,
                    input_coin_split=input_orders_after_hiring.spare_by_value,
                    recipe_shares_of_a_good=opening_recipe_shares.cheapest_takes_all,
                    plot_keeps_its_plant=plot_means.plant_left_to_hand,
                    plot_keeps_what_it_makes_beside=plot_spare.left_on_the_field,
                    plot_plan_hours_kept=plot_plan.kept_whatever_the_wage,
                    wage_floor_of_a_worker=labour_ask_floor.wage_floor_per_worker_year,
                    room_for_hours=labour_demand.room_for_hours_as_it_is_worth,
                    plot_means_top=plot_means.means_at_any_price,
                    stock_floor_price=stock_supply.kept_under_the_carrying_value,
                    spin_up_coin_wear=spin_up_coin.as_declared,
                    need_mix_on_usual_prices=need_mix_prices.chosen_on_the_offered_prices,
                    store_gap_share=households_store.the_gap_beyond_a_band),
    CLEARING: RuleSet(sales_the_plan_holds_to=hold_to_stock_alone,
                      expected_sales_after_close=unkept_goods.expected_sales_by_takings_where_unkept,
                      producer_labour_bids=schedule_bids_with_coin_cost, labour_clearing=clear_labour_at_one_wage_in_own_bands,
                      goods_clearing=goods_clear_one_price.clear_good_at_one_price, goods_respend=no_respend,
                      close_constants=close_pack.constants_array_for_clearing, coin_charge=coin_cost.charge_at_the_going_rate,
                      merchant_volumes=merchant_volume_news.delivered_and_unmet,
                      input_orders_after_hiring=input_orders_after_hiring.resize_to_hired_hours,
                      rate_remembered=rate_step.by_the_share_struck_anew,
                      merchant_stock_offered_where_it_stands=merchant_stuck_stock.part_it_cannot_carry,
                      merchant_cash_for_new_cargo=merchant_stuck_stock.spread_over_the_turn,
                      merchant_crewed_share_of_stocks=merchant_stuck_stock.by_the_hours_the_stocks_need,
                      merchant_cargo_the_crew_carries=merchant_stuck_stock.within_the_crew_hired,
                      merchant_cargo_by_route=merchant_route_shares.by_what_each_pays,
                      ground_bid=land_bid.hectare_bid_at_its_worth,
                      merchant_stock_kept_counts_as_cargo=merchant_stuck_stock.stock_kept_counts_as_cargo,
                      merchant_expectation_speed=merchant_expectations.as_producers_move_theirs,
                      merchant_wage_loan=merchant_wage_loans.within_leverage,
                      memory_making_costs=making_cost_alone.of_goods_made_alone,
                      memory_cost_of_costless=making_cost_alone.the_price_it_had,
                      servant_hours_counted_on=servant_hours_counted.as_served,
                      plot_return_for_hours_kept=plot_hours_value.return_keeping_what_the_plot_grows,
                      opening_issuer_coin=opening_issuer_coin.the_mints_wage_bill,
                      opening_purse_for_grown_floors=opening_purse.none_for_grown_floors,
                      owners_restake_gated=entry.restake_by_the_share_that_recovers_the_plant,
                      default_memory_fades_with_none_due=credit_claims.fades_every_year,
                      lender_asks=lender_ask.asks_a_hair_apart_made_level,
                      durable_gap_wear_paces=durable_stock.one_wear_pace,
                      durables_kept_while_used=durable_stock.kept_while_used,
                      outside_option_stepped=outside_option_step.within_a_years_move,
                      spin_up_trims_workforce=spin_up_trim.leaves_the_workforce,
                      spin_up_moves_workers=spin_up_migration.workers_stay,
                      basket_quantity_counted=basket_counted.still_bought, basket_prices_counted=basket_counted.last_counted_where_untraded,
                      spin_up_stops_early=spin_up_stop.at_its_bound,
                      spin_up_first_stage_years=spin_up_stop.long_enough_to_rest,
                      spin_up_seats=spin_up_seats.open_while_settling,
                      spin_up_valued=spin_up_valued.at_the_years_prices,
                      untraded_quote_step=price_step.as_found,
                      years_price_move=price_step.from_next_to_nothing,
                      bid_quote_remembered=market_memory_offers.bid_quote_within_a_years_move,
                      input_top_reckoned_alone=input_worth.reckoned_alone,
                      input_coin_split=input_orders_after_hiring.spare_within_worth,
                      recipe_shares_of_a_good=opening_recipe_shares.shared_by_cost,
                      plot_keeps_its_plant=plot_means.plant_kept_as_tools_are,
                      plot_keeps_what_it_makes_beside=plot_spare.kept_and_offered,
                      plot_plan_hours_kept=plot_plan.left_to_the_wage,
                      wage_floor_of_a_worker=labour_ask_floor.worth_on_the_plot_per_worker_year,
                      room_for_hours=labour_demand.room_for_hours_within_the_coin,
                      plot_means_top=plot_means.worth_of_means,
                      stock_floor_price=stock_supply.kept_under_the_carrying_value,
                      spin_up_coin_wear=spin_up_coin.no_more_than_struck_while_settling,
                      need_mix_on_usual_prices=need_mix_prices.chosen_on_the_usual_prices,
                      store_gap_share=households_store.a_share_of_the_gap),
}


def of(setup) -> RuleSet:
    """The rule set `setup` names, the default one where it names none (a stand-in setup that carries only what a rule
    reads); a name no set carries is an error listing the ones that exist."""
    name = getattr(setup, "rule_set", SEARCH)
    found = RULE_SETS.get(name)
    if found is None:
        raise ValueError("the economy has no rule set %r; it has %s" % (name, ", ".join(sorted(RULE_SETS))))
    return found

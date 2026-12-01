"""Households keep part of their savings in durable, non-spoiling goods of high value per kilogram.
Pure functions: which goods qualify and how the holding is split among them, and how much of savings
goes into the holding. Goods are chosen by their physical properties and price, never by id."""
import math
from typing import Dict, List, Mapping, Optional, Tuple

from sim.constants import declare

from . import durable_stock
from .household_time_preference import HOUSEHOLD_TIME_PREFERENCE
from .inventory import holding_reservation
from .priced_need_list import priced_needs_of
from .priced_reads import offered_prices_for, usual_prices_for
from .store_return import (STORE_SERVICE_UNLIMITED, carrying_return, storage_cost_per_kg_year,
                           service_values_per_year, split_by_return)
from .types import Bid, GoodId, GoodSpec, Offer

STORE_MAX_SPOILAGE = declare(
    "STORE_MAX_SPOILAGE", 0.01, kind="temporary_heuristic", unit="share of a stock lost a year",
    source=None, confidence="D",
    why="A good is worth keeping as a store of wealth only if it barely spoils. The cut-off is a "
        "round figure, not measured for any society here.")
STORE_MIN_DENSITY_MULTIPLE = declare(
    "STORE_MIN_DENSITY_MULTIPLE", 20.0, kind="temporary_heuristic",
    unit="multiple of the staple's price per kg", source=None, confidence="D",
    why="Wealth kept as goods has to be small enough to hide, carry and guard, so only goods worth many "
        "times a staple's price per kg qualify. The multiple is an assumption, not measured.")
STORE_SAVINGS_SHARE = declare(
    "STORE_SAVINGS_SHARE", 0.1, kind="temporary_heuristic", unit="share of savings", source=None,
    confidence="D",
    why="The share of savings a household keeps in goods when it expects no inflation and lending pays "
        "its time preference. It is an assumption; hoard finds and probate inventories would bound it.")
STORE_SHARE_LIMIT = declare(
    "STORE_SHARE_LIMIT", 0.5, kind="temporary_heuristic", unit="share of savings", source=None,
    confidence="D",
    why="Even when inflation is expected a household keeps some savings as claims or cash; the bound is "
        "an assumption standing in for a portfolio choice that is not modelled.")
STORE_REBALANCE_BAND = declare(
    "STORE_REBALANCE_BAND", 0.2, kind="temporary_heuristic", unit="share of the target value",
    source=None, confidence="D",
    why="A household buys more of its store only when it holds this much less than it wants, and sells "
        "only when it holds this much more, so small price moves do not make it trade every year. "
        "Dealing costs and habit are not modelled; the width is an assumption.")
STORE_LIQUIDATION_RESERVATION_SHARE = declare(
    "STORE_LIQUIDATION_RESERVATION_SHARE", 0.7, kind="temporary_heuristic",
    unit="share of last year's price", source=None, confidence="D",
    why="A household short of cash for its food sells part of its store at a discount, as pawned plate "
        "fetched less than its worth. The discount is an assumption; pawnbrokers' margins would bound it.")
STORE_PRIORITY = 2          # after the need tiers (floors, then surplus)


def the_gap_beyond_a_band() -> Optional[float]:
    """The share of the gap between the store a holder has and the store it wants that it closes in a year: none named.
    It trades nothing while it holds within the band of what it wants and the whole gap once outside it."""
    return None


def a_share_of_the_gap() -> Optional[float]:
    """The share of the gap between the store a holder has and the store it wants that it closes in a year: the share
    of the gap to a durable's wanted stock a household closes (`durable_stock.DURABLE_GAP_CLOSED_SHARE`), with no band.
    A band then the whole gap makes a holder's buying a switch: nothing for years, then in one year all of it, which
    takes that much coin out of circulation at once where the store is the coin metal."""
    return float(durable_stock.DURABLE_GAP_CLOSED_SHARE)


def store_spend(held_value: float, target: float, pot: float, gap_share: Optional[float] = None) -> float:
    """The coin a holder puts into its store this year, out of `pot`: with a `gap_share`, that share of what it holds
    short of its target; with none, the whole shortfall once it holds less than the target less the band, else
    nothing."""
    if gap_share is None:
        return 0.0 if held_value >= target * (1.0 - STORE_REBALANCE_BAND) else max(0.0, min(pot, target - held_value))
    return max(0.0, min(pot, gap_share * (target - held_value)))


def store_excess_offered(held_value: float, target: float, gap_share: Optional[float] = None) -> float:
    """The value of its store a holder offers for sale this year: with a `gap_share`, that share of what it holds
    beyond its target; with none, all it holds beyond the target plus the band."""
    if gap_share is None:
        return max(0.0, held_value - target * (1.0 + STORE_REBALANCE_BAND))
    return gap_share * max(0.0, held_value - target)


def _gap_share_of(view) -> Optional[float]:
    """The store's gap share under the rule set of the view's setup (the default set where the view has none)."""
    from . import rule_sets      # the rule sets import this module for the two rules above
    return rule_sets.of(getattr(view, "setup", None)).store_gap_share()


def _can_be_stored(spec: GoodSpec) -> bool:
    """Whether a good's physical properties let it be held as wealth (before its price is looked at)."""
    return (spec.service_life_years > 0.0 and spec.spoilage_per_year <= STORE_MAX_SPOILAGE
            and math.isfinite(spec.unit_mass_kg) and spec.unit_mass_kg > 0.0)


def store_candidates(specs: Mapping[GoodId, GoodSpec], prices: Mapping[GoodId, float],
                     staple_price_per_kg: float,
                     usual_prices: Optional[Mapping[GoodId, float]] = None,
                     service_values: Optional[Mapping[GoodId, float]] = None, *, money_level: float) -> Dict[GoodId, float]:
    """Goods fit to hold as wealth, each with its share of the holding (sums to one; empty if none).
    The shares follow each good's expected carrying return (`store_return`), so a good whose price is
    high against its usual price draws less and the stock, not the year's flow, settles the price.
    `service_values` is what a unit saves a year by serving a need (`store_return.service_values_per_year`);
    `money_level` carries the storage cost to today's money (the memory's `opening_wage_level`)."""
    returns = {}
    for good, spec in specs.items():
        price = prices.get(good)
        if price is None or not _can_be_stored(spec) or price <= 0.0:
            continue
        if price / spec.unit_mass_kg < STORE_MIN_DENSITY_MULTIPLE * staple_price_per_kg:
            continue
        service = STORE_SERVICE_UNLIMITED * (service_values or {}).get(good, 0.0)
        returns[good] = carrying_return(spec, price, (usual_prices or {}).get(good), service, money_level=money_level)
    return split_by_return(returns)


def store_value_target(savings: float, expected_inflation: float, real_rate: float) -> float:
    """Value of savings to hold as goods: more when inflation is expected, less when lending pays
    more than the time preference, never above the limit."""
    inflation_pull = 1.0 + max(0.0, expected_inflation) / HOUSEHOLD_TIME_PREFERENCE
    lending_pull = 1.0 + max(0.0, real_rate - HOUSEHOLD_TIME_PREFERENCE) / HOUSEHOLD_TIME_PREFERENCE
    share = min(STORE_SHARE_LIMIT, STORE_SAVINGS_SHARE * inflation_pull / lending_pull)
    return share * max(0.0, savings)


def staple_price_per_kg(priced, specs: Mapping[GoodId, GoodSpec]) -> float:
    """Cheapest price per kg among the goods that meet a need with a subsistence floor (inf if none)."""
    cheapest = math.inf
    priced = priced_needs_of(priced)
    names, prices = priced.columns.names, priced.columns.price
    for need_spec, _index, first, end in priced.blocks():
        if need_spec.subsistence_per_person <= 0.0:
            continue
        for row in range(first, end):
            spec = specs.get(names[row])
            if spec is not None and math.isfinite(spec.unit_mass_kg) and spec.unit_mass_kg > 0.0 and prices[row] > 0.0:
                cheapest = min(cheapest, prices[row] / spec.unit_mass_kg)
    return cheapest


def storable_goods(specs: Mapping[GoodId, GoodSpec]) -> List[GoodId]:
    """The goods whose physical properties let them be held as wealth, in the order of `specs`; only these can be candidates, so the
    others' prices are not read."""
    return [good for good, spec in specs.items() if _can_be_stored(spec)]


def store_weights_of(tile, view, specs: Mapping[GoodId, GoodSpec], priced, shared: Optional[dict] = None,
                     storable: Optional[List[GoodId]] = None) -> Tuple[Dict[GoodId, float], Dict[GoodId, float]]:
    """(weights, last prices) of the store goods at the tile; empty if none. `shared` (empty to begin with) keeps the weights and prices of each
    tile for cohorts that see the same market and the same priced needs there; `storable` is `storable_goods(specs)` when the caller has it."""
    found = shared.get(tile) if shared is not None else None
    if found is None:
        found = _store_weights(tile, view, specs, priced, storable)
        if shared is not None:
            shared[tile] = found
    return found


def store_holding(cohort, view, specs: Mapping[GoodId, GoodSpec], priced,
                  shared: Optional[dict] = None) -> Tuple[Dict[GoodId, float], Dict[GoodId, float], Dict[GoodId, float]]:
    """(weights, last prices, quantities held) of the store goods at this cohort's tile; empty if none."""
    weights, prices = store_weights_of(cohort.tile, view, specs, priced, shared)
    return weights, prices, {good: view.stock(cohort.agent_id, good, cohort.tile) for good in weights}


def _money_level(view, tile, goods) -> float:
    """The memory's opening wage level in the currency the tile's markets trade in (1.0 with no goods)."""
    first = next(iter(goods), None)
    return 1.0 if first is None else view.opening_wage_level(view.currency_of(view.area_of(first, tile)))


def _store_weights(tile, view, specs: Mapping[GoodId, GoodSpec], priced, storable: Optional[List[GoodId]] = None
                   ) -> Tuple[Dict[GoodId, float], Dict[GoodId, float]]:
    """(weights, last prices) of the store goods at a tile."""
    staple = staple_price_per_kg(priced, specs)
    if not math.isfinite(staple):
        return {}, {}
    money_level = _money_level(view, tile, specs)
    if storable is None:
        storable = storable_goods(specs)
    offered = offered_prices_for(view, tile, storable)
    prices = {good: offered[good] for good in storable if offered[good]}
    usual = usual_prices_for(view, tile, list(prices))
    usual_prices = {good: usual[good] for good in prices if usual[good]}
    candidates = {good: specs[good] for good in prices}      # `prices` holds the storable goods that have a price, in the order of `specs`
    weights = store_candidates(candidates, prices, staple, usual_prices, service_values_per_year(priced, specs), money_level=money_level)
    return weights, {good: prices[good] for good in weights}


def store_bids(cohort, view, specs, basket, weights, prices, held, wealth_above_buffer: float,
               real_rate: float, pot: float) -> Tuple[List[Bid], float]:
    """Bids for the store when its value is below the target less the band, paid from `pot` (money the
    household would otherwise lend); returns the bids and the money they may spend."""
    if not weights or pot <= 0.0:
        return [], 0.0
    held_value = math.fsum(held[good] * prices[good] for good in weights)
    target = store_value_target(wealth_above_buffer, cohort.expected_inflation, real_rate)
    spend = store_spend(held_value, target, pot, _gap_share_of(view))
    if spend <= 0.0:
        return [], 0.0
    bids = []
    for good, weight in weights.items():
        budget = spend * weight
        if budget > 0.0:
            bids.append(Bid(cohort.agent_id, good, view.area_of(good, cohort.tile), cohort.tile, 0.0,
                            budget / prices[good], prices[good], basket.substitution, budget, STORE_PRIORITY))
    return bids, math.fsum(bid.budget for bid in bids)


def store_offers(cohort, view, specs, weights, prices, held, wealth_above_buffer: float, real_rate: float,
                 cash: float, floor_cost: float, areas: Optional[Mapping[GoodId, str]] = None) -> List[Offer]:
    """Offers of the store: the excess over the target plus the band at the holding reservation, and
    enough at a low reservation to cover a shortfall of cash against the floor cost. `areas` is the market area of each store good on the
    cohort's tile when the caller has them (cohorts of one template share them)."""
    held_value = math.fsum(held[good] * prices[good] for good in weights)
    if held_value <= 0.0:
        return []
    if areas is None:
        areas = {good: view.area_of(good, cohort.tile) for good in weights}
    rate = view.interest_rate(view.currency_of(areas[next(iter(weights))]))
    if rate is None:
        return []
    target = store_value_target(wealth_above_buffer, cohort.expected_inflation, real_rate)
    excess = store_excess_offered(held_value, target, _gap_share_of(view))
    shortfall = max(0.0, floor_cost - cash)
    offers = []
    for good in sorted(weights):
        share = held[good] * prices[good] / held_value
        spec = specs[good]
        low = prices[good] * STORE_LIQUIDATION_RESERVATION_SHARE
        urgent = min(held[good], shortfall * share / low) if shortfall > 0.0 else 0.0
        patient = min(held[good] - urgent, excess * share / prices[good])
        area = areas[good]
        if urgent > 0.0:
            offers.append(Offer(cohort.agent_id, good, area, cohort.tile, urgent, low))
        if patient > 0.0:
            reservation = holding_reservation(prices[good], rate, spec.spoilage_per_year,
                                              storage_cost_per_kg_year(_money_level(view, cohort.tile, weights)) * spec.unit_mass_kg)
            offers.append(Offer(cohort.agent_id, good, area, cohort.tile, patient, reservation))
    return offers

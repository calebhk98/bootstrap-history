"""A merchant's year of orders and its credit request, over the packed markets of `merchants_book`.

The same rules as the per-good route search and the per-route commitments they replace (`merchants.candidate_routes`,
`merchants_shares.room_left`): the candidate rows come from one kernel over every good, and the bids and the
borrowing are sized by kernels that walk the rows best first, each commit changing the room the next row sees.
"""
import math
from typing import Dict, List, Mapping, Optional, Tuple

import numpy as np

from . import merchant_route_shares, merchant_stuck_stock, merchants, merchants_batch, merchants_book, merchants_book_kernel, merchants_legs
from .merchants_shares import MERCHANT_GROUP_SHARE, MERCHANT_SOURCE_SHARE, RouteShares
from .protocols import AgentOrders
from .types import Bid, GoodId, TileId
from sim.unit_conversions import KILOGRAMS_PER_TONNE


class _Stock:
    """What a merchant holds and expects, in the book's slots."""

    def __init__(self, route, merchant, held_stock, area_map):
        book = route.book
        self.held = np.zeros(book.slots, np.float64)
        self.slot_of_stock: Dict[Tuple[GoodId, TileId], int] = {}
        self.tiles_in_slot: Dict[int, List[Tuple[TileId, float]]] = {}     # the held (tile, quantity) of each slot's area, tiles sorted
        for (good, tile), quantity in held_stock.items():
            slot = route.slot_of_stock(area_map, good, tile)
            if slot is not None:
                self.slot_of_stock[(good, tile)] = slot
                self.held[slot] += quantity
                self.tiles_in_slot.setdefault(slot, []).append((tile, quantity))
        for tiles in self.tiles_in_slot.values():
            tiles.sort()
        for each in merchant.in_transit:
            slot = route.slot_of_stock(area_map, each.good, each.destination_tile)
            if slot is not None:
                self.held[slot] += each.quantity
        self.volumes = merchants_book.merchant_array(book, merchant.expected_volumes)
        self.expected = merchants_book.merchant_array(book, merchant.expected_prices)

    def expectation_of(self, good: GoodId, tile: TileId) -> Optional[float]:
        """The merchant's own expected price of the market a stock on `tile` sells in (None for none), from the slot array;
        `merchants.NOT_AT_HAND` for a stock that holds no slot."""
        slot = self.slot_of_stock.get((good, tile))
        if slot is None:
            return merchants.NOT_AT_HAND
        found = float(self.expected[slot])
        return None if math.isnan(found) else found


def _rows(route, merchant, stock, interest_rate, only_held=None, area_map=None) -> merchants_book.MerchantRows:
    """The candidate rows; with `only_held` ({good: [(tile, quantity)]}) those of the goods held, from the source
    areas holding them."""
    book = route.book
    good_allowed = source_allowed = None
    if only_held is not None:
        good_allowed = np.zeros(len(book.goods), np.bool_)
        source_allowed = np.zeros(book.slots, np.bool_)
        for good, held in only_held.items():
            index = book.index_of.get(good)
            if index is None:
                continue
            good_allowed[index] = True
            for tile, _quantity in held:
                slot = stock.slot_of_stock.get((good, tile))
                if slot is not None:
                    source_allowed[slot] = True
    if only_held is None:
        prepared = merchants_batch.rows_for(route, merchant.agent_id, float(interest_rate), merchant.home_tile, stock.expected,
                                         merchant.traded_tiles)
        if prepared is not None:
            return prepared
    return merchants_book.search(route, stock.expected, merchant.home_tile, interest_rate, merchants.MERCHANT_MARGIN_SHARE,
                                 good_allowed, source_allowed, merchant.traded_tiles)


def _value_of_stock(merchant, route, area_map, held_stock, stock) -> float:
    """What the merchant expects to sell its stock for: each stock at hand at its own expected price of the market it stands in, each
    haul on the road at its expected price where it is bound; a stock it has no expected price for is left out."""
    values = []
    for (good, tile), quantity in sorted(held_stock.items()):
        expected = stock.expectation_of(good, tile)
        if expected is not None and expected is not merchants.NOT_AT_HAND and quantity > 0.0:
            values.append(quantity * expected)
    for each in merchant.in_transit:
        slot = route.slot_of_stock(area_map, each.good, each.destination_tile)
        if slot is not None and not math.isnan(stock.expected[slot]):
            values.append(each.quantity * float(stock.expected[slot]))
    return math.fsum(values)


def _crew_hours(crew_hours_per_tonne, specs, good, source_tile, destination_tile, units: float) -> Dict[str, float]:
    """{crew key: hours} to carry `units` of a good from a tile to another (`carriage_hours.Crew.hours_per_tonne` on its tonnes); nothing
    where the caller has no crew figures or the good no mass."""
    if crew_hours_per_tonne is None or good not in specs:
        return {}
    tonnes = units * specs[good].unit_mass_kg / KILOGRAMS_PER_TONNE
    return {key: tonnes * hours for key, hours in crew_hours_per_tonne(source_tile, destination_tile)}


def prepare_rows(route, merchants, interest_rate: float) -> None:
    """Search the candidate rows of these merchants in one call, for their `orders` or `credit_wanted` that follow on this `route`."""
    if merchants:
        merchants_batch.prepare(route, merchants, interest_rate, merchants_margin())


def merchants_margin() -> float:
    return merchants.MERCHANT_MARGIN_SHARE


def candidate_rows(merchant, view, carriage, area_map, held_stock, specs, interest_rate, only_held=None, route=None):
    """The rows of `merchants.candidate_routes` ((rank, good, source area, destination area, price here, outlay, most
    it pays), best first) from the packed search."""
    route = route or merchants_book.route_pass(view, carriage, area_map, specs)
    stock = _Stock(route, merchant, held_stock, area_map)
    rows = _rows(route, merchant, stock, interest_rate, only_held)
    book = route.book
    return [(rank, book.goods[good], book.areas[good][source], book.areas[good][destination], price_here, outlay, ceiling)
            for rank, good, source, destination, price_here, outlay, ceiling in zip(
                rows.rank.tolist(), rows.good.tolist(), rows.source.tolist(), rows.destination.tolist(),
                rows.price_here.tolist(), rows.outlay.tolist(), rows.ceiling.tolist())]


def _group_arrays(book, shares) -> Tuple[np.ndarray, np.ndarray, bool]:
    """(into, out of, whether the arrays are the shares themselves) of the commitments rivals have made."""
    if isinstance(shares, merchants_book.DenseShares):
        return shares.into, shares.out_of, True
    into, out_of = np.zeros(book.slots, np.float64), np.zeros(book.slots, np.float64)
    for table, array in ((shares.into, into), (shares.out_of, out_of)):
        for key, value in table.items():
            slot = book.slot_of.get(key)
            if slot is not None:
                array[slot] = value
    return into, out_of, False


def orders(merchant, view, carriage, area_map, cash: float, held_stock: Mapping[Tuple[GoodId, TileId], float], specs,
           interest_rate: float, shares=None, route=None, rows_out=None, crewed_share_by_tile: Optional[Mapping[TileId, float]] = None,
           stock_offered_where_it_stands=merchant_stuck_stock.kept_whole, cash_for_new_cargo=merchant_stuck_stock.all_cash,
           crewed_share_of_stocks=merchant_stuck_stock.by_the_plans_share, crew_hours_per_tonne=None,
           crew_hours_hired: Optional[Mapping[str, float]] = None,
           cargo_the_crew_carries=merchant_stuck_stock.all_the_cargo_sized, cargo_by_route=merchant_route_shares.best_first,
           stock_kept_counts_as_cargo: bool = False) -> AgentOrders:
    """The merchant's offers and bids for the year (`merchants.orders`). `shares` is what rival merchants have already
    committed this year (`RouteShares`, or `merchants_book.DenseShares` when the caller sizes many merchants over one
    `route` pass); this merchant adds its own to it. With `rows_out` (an `OrderRows`) the bids and offers are written to it as rows,
    offers first as `OrderRows` takes them in any order, and no `Bid` or `Offer` is made; the answer then holds no orders.
    `crewed_share_by_tile` is the share of its carriage plan's crew hours hired this year by source tile (a tile absent: all of
    them); `stock_offered_where_it_stands` and `cash_for_new_cargo` are the rule set's rules for stock held on a route and for the
    coin laid out on new cargo (merchant_stuck_stock.py; the defaults keep it whole and buy with all the cash). `crewed_share_of_stocks` is its rule for the
    share of each such stock the crew can carry (the default: its tile's share of the plan); a rule that reckons in hours reads
    `crew_hours_per_tonne(tile, destination tile)` (((crew key, hours),), `carriage_hours.Crew.hours_per_tonne`) and
    `crew_hours_hired` (by crew key; None: no plan to hire for yet). `cargo_the_crew_carries` is its rule for the share of the
    cargo sized that is bid for (the default: all of it); the hours and carriage money of what a rule leaves unbid are kept on
    the merchant (`crew_hours_unbid`, `crew_money_unbid`) for the dispatch to add to next year's plan. `cargo_by_route` is its
    rule for sharing the cargo over the candidate rows (merchant_route_shares.py; the default walks them best first), and with
    `stock_kept_counts_as_cargo` the stock kept for a route takes up the room of the markets it is bound for and a part of it on
    offer stops no buying (merchant_stuck_stock.py)."""
    route = route or merchants_book.route_pass(view, carriage, area_map, specs)
    book = route.book
    shares = shares if shares is not None else RouteShares()
    group_into, group_out, dense = _group_arrays(book, shares)
    merchant.routes = {}
    held_index = merchants.held_by_good(held_stock)
    stock = _Stock(route, merchant, held_stock, area_map)
    cash_held = max(0.0, cash)
    rows = _rows(route, merchant, stock, interest_rate, None if cash_held * (1.0 - merchants.BUDGET_SAFETY_SHARE) > 0.0 else held_index)
    shares_args = (merchants.MERCHANT_MARKET_SHARE, MERCHANT_GROUP_SHARE, MERCHANT_SOURCE_SHARE)
    # stock already held where a route out pays is carried along every paying route, by what each destination takes
    held_rooms: Dict[Tuple[GoodId, TileId], Dict[Tuple[TileId, str], float]] = {}
    held_best: Dict[Tuple[GoodId, TileId], Tuple[TileId, str]] = {}     # candidates run best first
    held_carriage: Dict[Tuple[GoodId, TileId], Dict[Tuple[TileId, str], float]] = {}      # what a unit costs to carry along each leg
    if stock.tiles_in_slot:
        holding_source = np.zeros(book.slots, np.bool_)
        holding_source[list(stock.tiles_in_slot)] = True
        held_rows = np.flatnonzero(holding_source[rows.source_slot])
        room_of_row = merchants_book_kernel.rooms_of(
            rows.destination_slot[held_rows], rows.source_slot[held_rows], stock.volumes, stock.held, book.zeros, group_into,
            group_out, *shares_args).tolist()
        for row, room in zip(held_rows.tolist(), room_of_row):
            good_index = int(rows.good[row])
            good = book.goods[good_index]
            destination = book.areas[good_index][int(rows.destination[row])]
            for tile, quantity in stock.tiles_in_slot.get(int(rows.source_slot[row]), ()):
                if quantity > 0.0 and tile != destination.anchor_tile:
                    leg = (destination.anchor_tile, destination.area_id)
                    held_best.setdefault((good, tile), leg)
                    held_rooms.setdefault((good, tile), {})[leg] = room
                    held_carriage.setdefault((good, tile), {})[leg] = float(rows.outlay[row]) - float(rows.price_here[row])
    for key, rooms in held_rooms.items():
        weights = merchants_legs.held_weights(rooms) or {held_best[key]: 1.0}     # stock with nowhere to go still follows the best route
        merchant.routes[key] = merchants_legs.from_weights(weights)
    # stock off every route is offered whole; of stock on a route, what the rule set says it cannot carry this year
    on_offer: Dict[Tuple[GoodId, TileId], float] = {}
    selling: set = set()         # (good, area) where it offers stock it holds for a route: it buys none of that good there
    carriage_owed = []
    on_routes = {key: quantity for key, quantity in held_stock.items() if key in merchant.routes}
    needed_once: list = []
    share_kept: Dict[Tuple[GoodId, TileId], float] = {}

    def hours_needed():
        if not needed_once:
            tonnes = {good: specs[good].unit_mass_kg / KILOGRAMS_PER_TONNE for good, _tile in on_routes if good in specs}
            needed_once.append({} if crew_hours_per_tonne is None else merchant_stuck_stock.hours_needed_by_stock(
                on_routes, merchant.routes, tonnes, crew_hours_per_tonne))
        return needed_once[0]
    crewed = crewed_share_of_stocks(list(on_routes), crewed_share_by_tile or {}, hours_needed, crew_hours_hired)
    for key, quantity in held_stock.items():
        legs = merchant.routes.get(key)
        if legs is None:
            on_offer[key] = quantity
            continue
        offered = min(quantity, stock_offered_where_it_stands(quantity, crewed[key], math.fsum(held_rooms.get(key, {}).values())))
        if offered > 0.0:
            on_offer[key] = offered
            selling.add((key[0], area_map.area_of(key[0], key[1])))
        share_kept[key] = (quantity - offered) / quantity if quantity > 0.0 else 0.0
        carriage_owed.append(merchant_stuck_stock.carriage_set_aside(quantity - offered, held_carriage.get(key, {}), legs))
    remaining = (cash_for_new_cargo(cash_held, math.fsum(carriage_owed), _value_of_stock(merchant, route, area_map, held_stock, stock))
                 * (1.0 - merchants.BUDGET_SAFETY_SHARE))     # a hair kept back: borrowed cash is all spent
    if rows_out is None:
        offers = merchants._holding_offers(merchant, view, area_map, on_offer, specs, interest_rate)
    else:
        for good, area, tile, quantity, reservation in merchants.holding_offer_figures(merchant, view, area_map, on_offer, specs, interest_rate,
                                                                                       stock.expectation_of):
            rows_out.offer(merchant.agent_id, good, area, tile, quantity, reservation)
        offers = []
    bids: List[Bid] = []
    bought: Dict[Tuple[GoodId, TileId], Dict[Tuple[TileId, str], float]] = {}
    hours_unbid: Dict[str, float] = {}
    money_unbid: Dict[str, float] = {}
    if remaining > 0.0:
        own_into = np.zeros(book.slots, np.float64)
        if stock_kept_counts_as_cargo:
            for key, share in share_kept.items():
                for destination_tile, _area, units in merchants_legs.split(merchant.routes[key], held_stock[key] * share):
                    slot = route.slot_of_stock(area_map, key[0], destination_tile)
                    if slot is not None and destination_tile != key[1]:
                        own_into[slot] += units
        quantities = cargo_by_route(rows.destination_slot, rows.source_slot, rows.outlay, -rows.rank, remaining, stock.volumes, stock.held,
                                    own_into, group_into, group_out, *shares_args, merchants.MERCHANT_MARGIN_SHARE)
        sized = []      # (row, good, source area, destination area, units) of each row it would bid for
        for row in np.flatnonzero(quantities > 0.0).tolist():
            good_index = int(rows.good[row])
            good = book.goods[good_index]
            source = book.areas[good_index][int(rows.source[row])]
            if not stock_kept_counts_as_cargo and (good, source.area_id) in selling:
                continue
            sized.append((row, good, source, book.areas[good_index][int(rows.destination[row])], float(quantities[row])))
        hours_once: list = []

        def hours_by_row():
            if not hours_once:
                hours_once.append([_crew_hours(crew_hours_per_tonne, specs, good, source.anchor_tile, destination.anchor_tile, quantity)
                                   for _row, good, source, destination, quantity in sized])
            return hours_once[0]
        carried = cargo_the_crew_carries(len(sized), hours_by_row, lambda: merchant_stuck_stock.hours_left_for_new_cargo(
            crew_hours_hired, hours_needed(), share_kept))
        if any(share < 1.0 for share in carried):
            hours_unbid, money_unbid = merchant_stuck_stock.left_unbid(
                hours_by_row(), carried, [quantity * (float(rows.outlay[row]) - float(rows.price_here[row])) for row, _good, _source, _destination, quantity in sized])
        for (row, good, source, destination, sized_quantity), share in zip(sized, carried):
            quantity = sized_quantity * share
            if quantity <= 0.0:
                continue
            if not dense:
                shares.commit(good, source.area_id, destination.area_id, quantity)
            price_here = float(rows.price_here[row])
            leg = (destination.anchor_tile, destination.area_id)
            by_leg = bought.setdefault((good, source.anchor_tile), {})
            by_leg[leg] = by_leg.get(leg, 0.0) + quantity
            if rows_out is None:
                bids.append(Bid(merchant.agent_id, good, source.area_id, source.anchor_tile, 0.0, quantity,
                                price_here, merchants.MERCHANT_BID_ELASTICITY, quantity * price_here,
                                maximum_price=float(rows.ceiling[row])))
            else:
                rows_out.bid(merchant.agent_id, good, source.area_id, source.anchor_tile, 0.0, quantity, price_here,
                             merchants.MERCHANT_BID_ELASTICITY, quantity * price_here, maximum_price=float(rows.ceiling[row]))
    merchant.crew_hours_unbid, merchant.crew_money_unbid = hours_unbid, money_unbid
    for key, by_leg in bought.items():      # what was bought is carried to the destinations it was bought for
        merchant.routes[key] = merchants_legs.from_weights(by_leg)
    return AgentOrders(bids=tuple(bids), offers=tuple(offers))


def credit_wanted(merchant, view, carriage, area_map, cash: float, held_stock, specs, interest_rate: float,
                  limit: float, route=None) -> Tuple[float, float]:
    """(loan wanted, gain it is expected to earn) for the cargo `cash` cannot buy, within `limit`
    (`merchants_credit.credit_request`)."""
    route = route or merchants_book.route_pass(view, carriage, area_map, specs)
    book = route.book
    stock = _Stock(route, merchant, held_stock, area_map)
    rows = _rows(route, merchant, stock, interest_rate)
    wanted, gain = merchants_book_kernel.commit_credit(
        rows.destination_slot, rows.source_slot, rows.rank, rows.outlay, cash, limit, stock.volumes, stock.held,
        np.zeros(book.slots, np.float64), np.zeros(book.slots, np.float64), np.zeros(book.slots, np.float64),
        merchants.MERCHANT_MARKET_SHARE, MERCHANT_GROUP_SHARE, MERCHANT_SOURCE_SHARE)
    return float(wanted), float(gain)

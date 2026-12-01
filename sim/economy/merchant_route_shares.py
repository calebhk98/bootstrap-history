"""How a merchant shares its cargo over the routes that pay (the rule sets' `merchant_cargo_by_route`).

Under the search rules the routes are walked best first: the best takes all its room, then the next, while coin
remains (`merchants_book_kernel.commit_orders`). Two routes that pay almost the same then swap the whole cargo when
their prices cross, so the merchant's buying jumps between source tiles from year to year, and a route is carried in
full or not at all as its gain passes nothing. Under the clearing rules each route carries in proportion to what it
pays: its room times its gain over outlay as a share of the gain at which the merchant fills a route, whole at that gain
or more; routes into one market share that market's room, and routes out of one source what the source sells, by what
each wants; coin too short for all of it is shared the same way. A small change in prices moves a small part of the
cargo. Plain functions over the candidate rows and the market slots."""
import numpy as np

from . import merchants_book_kernel


def best_first(destinations, sources, outlays, _returns, remaining, volumes, held, own_into, group_into, group_out,
               own_share, group_share, source_share, _full_return):
    """Units bid for on each row, the rows walked best first (`merchants_book_kernel.commit_orders`); the commitments
    are added to `own_into`, `group_into` and `group_out`."""
    return merchants_book_kernel.commit_orders(destinations, sources, outlays, remaining, volumes, held, own_into, group_into,
                                               group_out, own_share, group_share, source_share)


def _shared(wanted, slots_of_rows, room_by_slot):
    """`wanted` with the rows of each slot scaled down together where they want more than the slot's room."""
    totals = np.zeros(room_by_slot.shape[0])
    np.add.at(totals, slots_of_rows, wanted)
    over = (totals > room_by_slot) & (totals > 0.0)
    scale = np.ones(room_by_slot.shape[0])
    scale[over] = np.maximum(room_by_slot[over], 0.0) / totals[over]
    return wanted * scale[slots_of_rows]


def by_what_each_pays(destinations, sources, outlays, returns, remaining, volumes, held, own_into, group_into, group_out,
                      own_share, group_share, source_share, full_return):
    """Units bid for on each row: its room at first sight (`merchants_book_kernel.rooms_of`) times its gain over outlay
    (`returns`) as a share of `full_return`, none to all; the rows into a market whose volume is known then share that
    market's room, the rows out of a source what it sells, and all of them the coin (`remaining`), each in proportion to
    what it wants. The commitments are added to `own_into`, `group_into` and `group_out`."""
    count = destinations.shape[0]
    if count == 0 or remaining <= 0.0:
        return np.zeros(count)
    rooms = merchants_book_kernel.rooms_of(destinations, sources, volumes, held, own_into, group_into, group_out,
                                           own_share, group_share, source_share)
    wanted = rooms * np.clip(returns / full_return, 0.0, 1.0)
    seen = ~np.isnan(volumes)
    into_room = np.where(seen, np.minimum(own_share * volumes - held - own_into, group_share * volumes - group_into), np.inf)
    wanted = _shared(wanted, destinations, into_room)
    out_room = np.where(seen, source_share * volumes - group_out, np.inf)
    wanted = _shared(wanted, sources, out_room)
    cost = float(np.dot(wanted, outlays))
    if cost > remaining:
        wanted = wanted * (remaining / cost)
    np.add.at(own_into, destinations, wanted)
    np.add.at(group_into, destinations, wanted)
    np.add.at(group_out, sources, wanted)
    return wanted

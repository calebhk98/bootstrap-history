"""The yearly series of a replayed spin-up that the convergence table ranks (`spin-up-trace --convergence`), each year's
move stated as a share of the whole it belongs to, so that one figure compares a merchant's steel with a trade's hours:
a kind of agent's units of a good against everything traded that year, a price by its good's share of that, a kind of
employer's hours against all hours hired, a good's output and stock against all output, a holder's coin against the
money stock. The settle quantities are read as the settle check reads them (`spin_up_gap.state_gaps`). Only reads rows."""
from .spin_up_decay import changes_against, decay_of_changes, reversal_share
from .spin_up_gap import change_gap, state_gaps

TWIN_QUANTITIES = ("price_level", "rate", "real_output", "hired_hours", "inventory_value", "wage", "money_households")
COIN_HOLDERS = ("households", "producers", "merchants", "state", "banks", "other")


def settle_changes(rows):
    """{settle quantity: its gap between each pair of consecutive years} (`spin_up_gap.state_gaps`)."""
    found = {}
    for before, after in zip(rows, rows[1:]):
        for name, gap in state_gaps(before, after).items():
            found.setdefault(name, []).append(gap)
    return found


def traded_value(row):
    """What the year's goods trade came to: the units sold of every good at the year's price (nothing for a good with none)."""
    prices = row["all_prices"]
    return sum(sum(by_kind.values()) * (prices.get(good) or 0.0) for good, by_kind in row["flows"]["sold"].items())


def _columns(tables):
    """{key: [its value each year, nothing where the year's table lacks it]} for one flat table {key: value} a year."""
    keys = sorted({key for table in tables for key in table})
    return {key: [table.get(key, 0.0) for table in tables] for key in keys}


def _flat(table):
    return {(row, kind): value for row, by_kind in table.items() for kind, value in by_kind.items()}


def flow_changes(rows, which):
    """{(which, good, kind of agent): (each year's move in the units it bought or sold, at the earlier year's price, as a
    share of everything traded that year; the units by year)} for `which` "bought" or "sold"."""
    values = [traded_value(row) for row in rows]
    found = {}
    for (good, kind), units in _columns([_flat(row["flows"][which]) for row in rows]).items():
        wholes = [value / price if price else 0.0 for value, price in zip(values, ((row["all_prices"].get(good) or 0.0) for row in rows))]
        found[(which, good, kind)] = (changes_against(units, wholes), units)
    return found


def price_changes(rows):
    """{("price", good): (each year's relative move of the good's price times the good's share of everything traded the
    year before; the prices by year)} for the goods priced in every year."""
    values = [traded_value(row) for row in rows]
    sold = _columns([{good: sum(by_kind.values()) for good, by_kind in row["flows"]["sold"].items()} for row in rows])
    found = {}
    for good, prices in _columns([{good: price for good, price in row["all_prices"].items() if price} for row in rows]).items():
        if not all(prices):
            continue
        units = sold.get(good, [0.0] * len(rows))
        shares = [units_sold * price / value if value > 0.0 else 0.0 for units_sold, price, value in zip(units, prices, values)]
        found[("price", good)] = ([change_gap(later, earlier) * share for earlier, later, share in zip(prices, prices[1:], shares)], prices)
    return found


def hours_changes(rows):
    """{("hired", trade, kind of employer): (each year's move in the hours it hired as a share of all hours hired the year
    before; the hours by year)}."""
    tables = [_flat(row["flows"]["hired"]) for row in rows]
    wholes = [sum(table.values()) for table in tables]
    return {("hired", trade, kind): (changes_against(hours, wholes), hours) for (trade, kind), hours in _columns(tables).items()}


def mix_changes(rows, key, label):
    """{(label, good): (each year's move in the good's value under `key` of the year's mix ("output_by_good",
    "stock_by_good", at the opening prices) as a share of all output the year before; the values by year)}."""
    wholes = [sum(row["mix"]["output_by_good"].values()) for row in rows]
    return {(label, good): (changes_against(values, wholes), values) for good, values in _columns([row["mix"][key] for row in rows]).items()}


def coin_changes(rows):
    """{("coin", holder): (each year's move in the coin a kind of holder keeps as a share of the money stock the year
    before; the coin by year)}."""
    wholes = [row["money_supply"] for row in rows]
    return {("coin", holder): (changes_against(values, wholes), values)
            for holder, values in ((holder, [row.get("money_" + holder) or 0.0 for row in rows]) for holder in COIN_HOLDERS)
            if any(values)}


def all_changes(rows):
    """Every series of the rows of a replay that kept the year's flows: `flow_changes` both ways, prices, hours, output
    and stock by good, coin by holder."""
    found = {}
    for part in (flow_changes(rows, "bought"), flow_changes(rows, "sold"), price_changes(rows), hours_changes(rows),
                 mix_changes(rows, "output_by_good", "made"), mix_changes(rows, "stock_by_good", "held"), coin_changes(rows)):
        found.update(part)
    return found


def ranked(series, stretch_years, shown):
    """[(name, `spin_up_decay.decay_of_changes` of its changes, the share of its last two stretches' moves that reverse)]
    for the `shown` series with the largest change left in the last stretch, largest first; a series with none left is
    left out."""
    found = []
    for name, (changes, values) in series.items():
        decay = decay_of_changes(changes, stretch_years)
        if decay["plateau"] > 0.0:
            found.append((name, decay, reversal_share(values, last_years=2 * stretch_years)))
    found.sort(key=lambda item: (-item[1]["plateau"], item[0]))
    return found[:shown]


def twin_gaps_by_quantity(rows, other_rows):
    """{quantity: its relative difference between two replays in each year} over `TWIN_QUANTITIES`; a year in which one
    of them lacks the quantity counts no difference."""
    return {name: [change_gap(other[name], row[name]) if row.get(name) is not None and other.get(name) is not None else 0.0
                   for row, other in zip(rows, other_rows)]
            for name in TWIN_QUANTITIES}


def twin_gaps(rows, other_rows):
    """The largest relative difference between two replays in each year, over `TWIN_QUANTITIES` (a quantity one of them
    lacks that year is skipped)."""
    by_quantity = twin_gaps_by_quantity(rows, other_rows)
    return [max(by_quantity[name][year] for name in TWIN_QUANTITIES) for year in range(min(len(rows), len(other_rows)))]

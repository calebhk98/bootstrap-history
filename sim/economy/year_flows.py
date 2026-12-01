"""The year's flows by kind of agent, for the spin-up's convergence table (sim/markets/spin_up_series.py): units of each
good sold and bought and hours of each trade hired, summed over the agents of a kind. Read from the year's ledger
before it is dropped (`Economy._outcome`, only when asked: `Economy.keeps_year_flows`). Plain functions."""
from typing import Dict, Iterable, Mapping, Tuple

EDGE_KIND = "edge"


def kind_of_agent(agent: str) -> str:
    """The kind an agent's flows are summed under: the text of its id before the first colon ("producer", "household",
    "merchant", "state"), an edge account by its whole id (each stands for a different thing the economy does not
    model), "other" for an id with no kind."""
    kind = agent.partition(":")[0] if ":" in agent else "other"
    return agent if kind == EDGE_KIND else kind


def _added(table: Dict[str, Dict[str, float]], row: str, kind: str, amount: float) -> None:
    if amount > 0.0:
        by_kind_of_row = table.setdefault(row, {})
        by_kind_of_row[kind] = by_kind_of_row.get(kind, 0.0) + amount


def _sorted(table: Dict[str, Dict[str, float]]) -> Dict[str, Dict[str, float]]:
    return {row: dict(sorted(kinds.items())) for row, kinds in sorted(table.items())}


def by_kind(sold: Iterable[Tuple[Tuple[str, str], float]], received: Mapping[str, Mapping[str, float]],
            hired: Iterable[Tuple[Tuple[str, str, str], Tuple[float, float]]]) -> Dict[str, Dict[str, Dict[str, float]]]:
    """{"sold": {good: {kind of seller: units}}, "bought": {good: {kind of buyer: units}}, "hired": {trade: {kind of
    employer: hours}}} from the ledger's `sold` ((seller, good): units), `received` (buyer: {good: units}) and
    `hours_hired_by_market` ((employer, trade, area): (hours, money)); rows and kinds sorted, nothing for a zero."""
    sold_table: Dict[str, Dict[str, float]] = {}
    for (seller, good), units in sold:
        _added(sold_table, good, kind_of_agent(seller), units)
    bought_table: Dict[str, Dict[str, float]] = {}
    for buyer, by_good in received.items():
        for good, units in by_good.items():
            _added(bought_table, good, kind_of_agent(buyer), units)
    hired_table: Dict[str, Dict[str, float]] = {}
    for (employer, trade, _area), (hours, _money) in hired:
        _added(hired_table, trade, kind_of_agent(employer), hours)
    return {"sold": _sorted(sold_table), "bought": _sorted(bought_table), "hired": _sorted(hired_table)}

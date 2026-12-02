"""The interest rate the economy remembers after a year's lending (rule_sets.py): what plans charge capital and tied-up
coin at, and where next year's lenders start from. The year's loans are struck at the rate that cleared them either
way. Under the search rules the cleared rate is remembered whole; under the clearing rules last year's rate moves a
share of the way to it, as a wage does (`sim.labour.market.wage_step`), so one year in which a few borrowers bid the
rate up does not reprice every run and every plant in the economy."""
from typing import Optional

from sim.constants import declare

RATE_SHARE_MOVED_PER_YEAR = declare(
    "RATE_SHARE_MOVED_PER_YEAR", 0.5, kind="temporary_heuristic", unit="share of the gap to the year's cleared rate per year",
    source=None, confidence="D",
    retire="Complaints/473: the share of the credit outstanding that is struck anew in a year gives it",
    why="Loans struck in earlier years hold their rate, so what credit costs the economy moves with the share of it that "
        "is new. No source found for the share; it is set equal to the wage's (WAGE_SHARE_MOVED_PER_YEAR). Not fitted.")


def the_cleared_rate(_last: Optional[float], cleared: float, struck: float = 0.0, owed_before: float = 0.0, owned: float = 0.0) -> float:
    """The rate the year's lending cleared at, whole."""
    return cleared


def toward_the_cleared_rate(last: Optional[float], cleared: float, share: float = RATE_SHARE_MOVED_PER_YEAR,
                            struck: float = 0.0, owed_before: float = 0.0, owned: float = 0.0) -> float:
    """`last` moved `share` of the way to `cleared`; `cleared` where no rate was remembered."""
    return cleared if last is None else last + share * (cleared - last)


def by_the_share_struck_anew(last: Optional[float], cleared: float, struck: float = 0.0, owed_before: float = 0.0,
                             owned: float = 0.0) -> float:
    """`last` moved toward `cleared` by the share of the capital employed that the year's loans are: the principal
    `struck` at the cleared rate over that, the principal `owed_before` it and what owners hold of producers (`owned`).
    Loans struck in earlier years hold their rate and owners' capital is charged what it was last charged, so this is
    the rate the capital employed carries on average, and a year in which a little is lent dear beside much that is
    owed and owned moves it a little. `cleared` where no rate was remembered; `last` where nothing was struck."""
    if last is None:
        return cleared
    new, old = max(0.0, struck), max(0.0, owed_before) + max(0.0, owned)
    if not new > 0.0:
        return last
    return last + new / (new + old) * (cleared - last)

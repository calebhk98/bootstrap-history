"""A labour market's demand read bid by bid: a bid's hours are worth its cap on average, spread evenly over its own band
of wages (`EmployerHoursBid.worth_half_width` either side of the cap). The hours a bid wants at a wage are the hours
worth at least that wage, so they depend on that bid alone and two bids a hair apart want the same share."""
from typing import Callable, List, Sequence

from .records import EmployerHoursBid

SOLVE_STEPS = 60      # a numerical bound: the bisection for the wage a rising supply meets the falling demand at


def wanted_of_bid(wage: float, cap: float, half_width: float, hours: float) -> float:
    """The hours of a bid worth at least `wage`: all at or under the bottom of its band, none at or over the top, and a
    share falling in a straight line between. A bid with no band wants all its hours up to its cap and none above."""
    if half_width <= 0.0:
        return hours if wage <= cap else 0.0
    share = (cap + half_width - wage) / (2.0 * half_width)
    return hours * min(1.0, max(0.0, share))


def wanted_in_own_bands(wage: float, bids: Sequence[EmployerHoursBid]) -> List[float]:
    """The hours each bid wants at `wage`, in the bids' order."""
    return [wanted_of_bid(wage, bid.maximum_wage, bid.worth_half_width, bid.hours) for bid in bids]


def supply_target(reservation: float, supply: Callable[[float], float], bids: Sequence[EmployerHoursBid]) -> float:
    """The lowest wage, no lower than the reservation wage, at which the hours sold (`supply`, rising in the wage) cover
    the hours the bids want at it (falling in the wage): the reservation wage where they do already. Where the bids
    have no band the demand steps down at each cap, and the wage found is the cap of the last bid the hours reach."""
    def wanted(wage):
        return sum(wanted_in_own_bands(wage, bids))

    if not bids or supply(reservation) >= wanted(reservation):
        return reservation
    low = reservation
    high = max(reservation, max(bid.maximum_wage + max(0.0, bid.worth_half_width) for bid in bids))
    for _step in range(SOLVE_STEPS):
        middle = (low + high) / 2.0
        if supply(middle) >= wanted(middle):
            high = middle
        else:
            low = middle
    return high

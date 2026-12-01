"""How a good that several recipes make is shared between them when the opening sizes its producers (the rule sets'
`recipe_shares_of_a_good`).

One producer stands for every workplace that runs its recipe, and those workplaces' unit costs are spread about the
recipe's own (`producers.COST_SPREAD_WITHIN_PRODUCER`, the spread that already says what share of a producer's
workplaces a price pays). So where two recipes make a good, the dearer recipe's best workplaces undercut the cheaper
recipe's worst. A recipe's share of the good is how often one of its workplaces is the cheapest of one drawn from each:
equal costs share alike, a little dearer makes a little less, many spreads dearer makes next to nothing. Given the
whole good to the cheapest recipe, a by-product only the dearer one makes (the bran of bolted flour) is not made at
all, and everything fed on it goes with it. Plain functions."""
import functools
import math
from typing import Optional, Sequence, Tuple

import numpy as np

from .producers import COST_SPREAD_WITHIN_PRODUCER

GRID_POINTS = 801                 # a numerical bound: points the chance of being cheapest is summed over
GRID_SPREADS_BEYOND = 8.0         # a numerical bound: spreads past the cheapest and the dearest log cost the sum runs to
_STANDARD_STEP = 0.005
_STANDARD_REACH = 40.0
_STANDARD_POINTS = np.arange(-_STANDARD_REACH, _STANDARD_REACH + _STANDARD_STEP, _STANDARD_STEP)
_STANDARD_SURVIVAL = np.array([0.5 * math.erfc(point / math.sqrt(2.0)) for point in _STANDARD_POINTS.tolist()])


def cheapest_takes_all(_costs: Sequence[float]) -> Optional[Tuple[float, ...]]:
    """No shares: the cheapest recipe makes all its ceiling allows, then the next (`opening_runs._pass`)."""
    return None


def shared_by_cost(costs: Sequence[float], spread: Optional[float] = None) -> Tuple[float, ...]:
    """The share of a good each of its recipes makes, given what a unit costs by each (any order, shares in the same
    order): the chance that a workplace of that recipe is the cheapest of one from each, their costs lognormal about the
    recipes' with the same `spread` (the producers' own when none is given). Recipes that cost nothing share the good
    between them alone."""
    return _shares(tuple(float(cost) for cost in costs), COST_SPREAD_WITHIN_PRODUCER if spread is None else float(spread))


@functools.lru_cache(maxsize=65536)
def _shares(costs: Tuple[float, ...], spread: float) -> Tuple[float, ...]:
    if len(costs) == 1:
        return (1.0,)
    free = [not cost > 0.0 for cost in costs]
    if any(free):
        return tuple(1.0 / sum(free) if each else 0.0 for each in free)
    if not spread > 0.0:
        lowest = min(costs)
        cheapest = [cost == lowest for cost in costs]
        return tuple(1.0 / sum(cheapest) if each else 0.0 for each in cheapest)
    logs = np.log(np.array(costs))
    grid = np.linspace(logs.min() - GRID_SPREADS_BEYOND * spread, logs.max() + GRID_SPREADS_BEYOND * spread, GRID_POINTS)
    standard = (grid[None, :] - logs[:, None]) / spread
    density = np.exp(-0.5 * standard * standard)
    survival = np.interp(standard, _STANDARD_POINTS, _STANDARD_SURVIVAL)
    chances = []
    for place in range(len(costs)):
        others = np.prod(np.delete(survival, place, axis=0), axis=0)
        chances.append(float(np.sum(density[place] * others)))
    total = math.fsum(chances)
    if not total > 0.0:
        return tuple(1.0 / len(costs) for _cost in costs)
    return tuple(chance / total for chance in chances)


def in_turn(shares: Sequence[float]) -> Tuple[float, ...]:
    """`shares` (of the whole good, in the order the recipes are taken) as the part each takes of what those before it
    left: the first its own share, the last everything left, so what a capped recipe cannot make passes down the
    order."""
    turned = []
    left = math.fsum(shares)
    for place, share in enumerate(shares):
        last = place == len(shares) - 1
        turned.append(1.0 if last or not left > 0.0 else max(0.0, min(1.0, share / left)))
        left -= share
    return tuple(turned)

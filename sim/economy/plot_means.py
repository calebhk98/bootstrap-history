"""The hours a household's plot work takes given the means it holds: the tools its workers wear, and the team and
plant the recipe ties up. A short tool is drawn from by the next tool and then by hand (tool_fallback.draws); runs
beyond the plant held (a draught team, a plough) are worked by hand at the recipe's by-hand hours factor. A shortage
asks more hours and never stops the work. Plain functions of the recipe and the stock; any actor can use them."""
import math
from typing import FrozenSet, Mapping

from . import tool_fallback
from .types import GoodId, Recipe, TradeId

_BISECTION_STEPS = 60


def plant_left_to_hand() -> bool:
    """A household buys only the tools of its plot's recipe: a team or plant the recipe ties up it does not hold, and those
    runs are worked by hand."""
    return False


def plant_kept_as_tools_are() -> bool:
    """A household keeps the plant its plot's runs tie up (a plough team) as it keeps its tools: stocked at the opening,
    worn by the year, bought back (`tool_wear.plant_stock_wanted`)."""
    return True


def means_goods(recipe: Recipe) -> FrozenSet[GoodId]:
    """The goods whose stock changes the hours of a run: tools, their fallbacks and plant."""
    fallback_goods = {step.good for steps in recipe.tool_fallbacks.values() for step in steps if step.good}
    return frozenset(recipe.tool_wear) | fallback_goods | frozenset(recipe.plant_goods)


def by_hand_factor(recipe: Recipe, trade: TradeId) -> float:
    """The hours factor of working by hand for `trade` (the data's by-hand step of a tool fallback); 1.0 when the
    recipe states none."""
    factors = [step.hours_factor for steps in recipe.tool_fallbacks.values() for step in steps
               if not step.good and trade in step.trades]
    return max([1.0] + factors)


def plant_extra_hours(recipe: Recipe, held: Mapping[GoodId, float], runs: float) -> float:
    """Extra hours for the runs the plant held cannot cover: each run needs `plant_goods` of every plant good, and the
    runs beyond the scarcest one are worked by hand."""
    if runs <= 0.0 or not recipe.plant_goods:
        return 0.0
    covered = min([runs] + [held.get(good, 0.0) / per_run for good, per_run in recipe.plant_goods.items() if per_run > 0.0])
    per_run = math.fsum((by_hand_factor(recipe, trade) - 1.0) * hours for trade, hours in recipe.labour_hours.items())
    return (runs - covered) * per_run


def hours_for_runs(recipe: Recipe, held: Mapping[GoodId, float], runs: float) -> float:
    """Hours `runs` runs take with the stock `held`: the recipe's hours plus the extra a short tool or plant asks."""
    if runs <= 0.0:
        return 0.0
    _used, extra = tool_fallback.draws(recipe, held, runs)
    return runs * math.fsum(recipe.labour_hours.values()) + math.fsum(extra.values()) + plant_extra_hours(recipe, held, runs)


def worth_of_means(recipe: Recipe, specs, wage_per_hour: float) -> Mapping[GoodId, float]:
    """{good: the most a unit of it is worth to a household working the recipe on its plot}: the hours a run takes
    without that good (the rest in hand) less the hours with it, at `wage_per_hour`, over the units of it a run uses up
    in a year (a tool's wear; a plant good's stock over its service life in `specs`). Past that price the household
    does better working by hand. A good that saves no hours, or has no life to spread its stock over, is not listed."""
    if not wage_per_hour > 0.0:
        return {}
    goods = sorted(means_goods(recipe))
    full = {good: math.inf for good in goods}
    with_all = hours_for_runs(recipe, full, 1.0)
    worth = {}
    for good in goods:
        used = recipe.tool_wear.get(good, 0.0)
        per_run = recipe.plant_goods.get(good, 0.0)
        if per_run > 0.0 and good in specs and specs[good].service_life_years > 0.0:
            used += per_run / specs[good].service_life_years
        if not used > 0.0:
            continue
        saved = hours_for_runs(recipe, dict(full, **{good: 0.0}), 1.0) - with_all
        if saved > 0.0:
            worth[good] = wage_per_hour * saved / used
    return worth


def means_at_any_price(_recipe: Recipe, _specs, _wage_per_hour: float) -> Mapping[GoodId, float]:
    """No figure for what a plot's means are worth: a household bids for them at whatever they cost."""
    return {}


def worth_by_good(recipes: Mapping[str, Recipe], hours_by_recipe: Mapping[str, float], specs, wage_of_recipe, worth_rule) -> Mapping[GoodId, float]:
    """{good: the most a unit is worth to a household} over the recipes its plot hours work: `worth_rule` (the rule
    sets' `plot_means_top`) of each recipe at `wage_of_recipe(recipe id)`, the highest where several recipes use a good."""
    worth = {}
    for recipe_id, hours in sorted(hours_by_recipe.items()):
        if not hours > 0.0:
            continue
        for good, value in worth_rule(recipes[recipe_id], specs, wage_of_recipe(recipe_id)).items():
            worth[good] = max(worth.get(good, 0.0), value)
    return worth


def runs_within(recipe: Recipe, held: Mapping[GoodId, float], hours: float) -> float:
    """The runs `hours` can work with the stock `held` (hours rise with runs, so it is found by halving)."""
    base = math.fsum(recipe.labour_hours.values())
    if hours <= 0.0:
        return 0.0
    if base <= 0.0:
        return math.inf
    low, high = 0.0, hours / base           # the means can only add hours, so `high` runs may be too many
    for _ in range(_BISECTION_STEPS):
        middle = (low + high) / 2.0
        if hours_for_runs(recipe, held, middle) <= hours:
            low = middle
        else:
            high = middle
    return low


def plot_goods(options, recipes: Mapping[str, Recipe]) -> FrozenSet[GoodId]:
    """The goods whose stock matters to the recipes own-plot options grow with (the first option of each need is the one grown)."""
    return frozenset().union(*(means_goods(recipes[rows[0][1]]) for rows in options.values() if rows))


def held_of(view, agent: str, tile: str, goods: FrozenSet[GoodId]) -> Mapping[GoodId, float]:
    """What `agent` holds on `tile` of `goods`."""
    return {good: view.stock(agent, good, tile) for good in sorted(goods)}

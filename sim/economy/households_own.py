"""What a household makes for itself: hours nobody hired go into its own plot.

Most people in a pre-industrial economy grew much of their own food outside any market. A cohort's
unsold hours work the land-only recipes (no bought inputs) that serve a need with a subsistence floor,
on its own tile at the tile's fertility, up to that floor. What it grows it eats; only the rest of its
needs go to market. A cohort that went short of a floor with money left over keeps back from the
labour market the hours that grow its own-plot plan (the shortfall, kept up and eased off over the years), however high
the wage: money does not feed a family where nobody sells food. `plot_hectares` says how much land the
plots take, for the land market to draw from the tile's arable area.
"""
import math
from typing import Dict, List, Mapping, Optional, Tuple

from sim.constants import declare

from sim.world.need_basket import Basket
from . import plot_means, plot_spare
from .households_cohort import Cohort
from .types import EDGE_PRODUCTION, GoodId, GoodsMove, Recipe

OWN_PLAN_RELEASE_SHARE_PER_YEAR = declare(
    "OWN_PLAN_RELEASE_SHARE_PER_YEAR", 0.2, kind="temporary_heuristic",
    unit="share of the own-plot plan dropped a year", source=None, confidence="D",
    why="A household that went short grows the shortfall itself and keeps doing so, easing back as it "
        "tries the market again. How fast families trusted markets again after a dearth is not measured; "
        "stands in for their expectations about supply.")

Option = Tuple[float, str, GoodId, float]      # (hours per need unit, recipe id, good, need units per unit)


def is_own_plot_recipe(recipe_id: str, recipe: Recipe, land_per_run: Mapping[str, float]) -> bool:
    """Whether a household can run the recipe on its own plot: it works land (not a seam or pit, which only a declared
    site offers) and buys nothing on the market but the tools its workers wear."""
    return land_per_run.get(recipe_id, 0.0) > 0.0 and not recipe.deposit_bound and all(good in recipe.tool_wear for good in recipe.inputs)


def own_production_options(recipes: Mapping[str, Recipe], land_per_run: Mapping[str, float],
                           basket: Basket) -> Dict[str, List[Option]]:
    """For each need, the recipes whose output serves it that buy nothing on the market but the tools their
    workers wear (land and the household's own team held as plant are not inputs), fewest hours first. Only needs with a
    floor where the cohort lives are grown (own_production reads the cohort's own floors)."""
    options: Dict[str, List[Option]] = {}
    for need in basket.needs:
        rows = []
        for recipe_id, recipe in sorted(recipes.items()):
            hours = math.fsum(recipe.labour_hours.values())
            if not is_own_plot_recipe(recipe_id, recipe, land_per_run) or hours <= 0.0:
                continue
            for good, effect in need.goods:
                made = recipe.outputs.get(good, 0.0)
                if made > 0.0 and effect > 0.0:
                    rows.append((hours / (made * effect), recipe_id, good, effect))
        if rows:
            options[need.need_id] = sorted(rows)
    return options


def hours_on_land(hectares: float, recipe: Recipe, land_per_run: float) -> float:
    """Hours of the recipe the given hectares can take: a run's hours on each run's land."""
    if land_per_run <= 0.0:
        return 0.0
    return max(0.0, hectares) / land_per_run * math.fsum(recipe.labour_hours.values())


_GROWING: Dict[tuple, tuple] = {}      # (id(needs), the need ids that have options) -> (needs, the needs that have options); the tuple is held so its id is not reused
_GROWING_LIMIT = 256


def growing_needs(basket: Basket, options: Mapping[str, List[Option]]) -> tuple:
    """The needs of `basket` that have an option to grow them, in the basket's order: the cohorts of a tile share a basket, and few of its needs
    can be grown, so the cohorts loop over these only."""
    key = (id(basket.needs), tuple(need_id for need_id, rows in options.items() if rows))
    found = _GROWING.get(key)
    if found is None:
        if len(_GROWING) >= _GROWING_LIMIT:
            _GROWING.clear()
        found = _GROWING[key] = (basket.needs, tuple(need for need in basket.needs if options.get(need.need_id)))
    return found[1]


def own_production(cohort: Cohort, idle_hours: float, options: Mapping[str, List[Option]],
                   recipes: Mapping[str, Recipe], fertility: float, basket: Basket,
                   land_per_run: Optional[Mapping[str, float]] = None, hectares_held: float = 0.0,
                   hours_used: Optional[Dict[str, float]] = None,
                   held_goods: Optional[Mapping[GoodId, float]] = None, with_what_is_made_beside: bool = False
                   ) -> Tuple[List[GoodsMove], Dict[GoodId, float], Dict[str, float]]:
    """(moves booking what it grew, goods grown, need units grown) for one cohort's idle hours. It grows
    only on land it holds (owned or leased): `hectares_held` is shared among the needs in turn, and a
    cohort with none grows nothing. `hours_used`, if given, is filled with the hours worked by recipe. With
    `held_goods` (the cohort's stock of tools, their fallbacks and plant) a short tool, team or plant asks more hours
    for the same crop (plot_means); without it the means are taken as held. `with_what_is_made_beside`: the moves
    also book what each crop's recipe makes besides it (plot_spare.made_beside); those goods are not among the grown."""
    land_per_run = land_per_run or {}
    hectares_left = max(0.0, hectares_held)
    moves: List[GoodsMove] = []
    grown: Dict[GoodId, float] = {}
    units: Dict[str, float] = {}
    hours_left = max(0.0, idle_hours)
    for need in growing_needs(basket, options):
        rows = options[need.need_id]
        if hours_left <= 0.0 or fertility <= 0.0:
            continue
        hours_per_unit, recipe_id, good, effect = rows[0]
        floor_units = need.subsistence_per_person * cohort.people
        hours_per_unit = hours_per_unit / fertility
        recipe = recipes[recipe_id]
        runs_hours = math.fsum(recipe.labour_hours.values())
        wanted_hours = min(floor_units * hours_per_unit,
                           hours_on_land(hectares_left, recipe, land_per_run.get(recipe_id, 0.0)))
        if held_goods is None:
            used = base_hours = min(hours_left, wanted_hours)
        else:
            used = min(hours_left, plot_means.hours_for_runs(recipe, held_goods, wanted_hours / runs_hours))
            base_hours = plot_means.runs_within(recipe, held_goods, used) * runs_hours
        if used <= 0.0:
            continue
        hours_left -= used
        if hours_used is not None:
            hours_used[recipe_id] = hours_used.get(recipe_id, 0.0) + used
        hectares_left -= base_hours / runs_hours * land_per_run[recipe_id]
        made_units = base_hours / hours_per_unit
        quantity = made_units / effect
        grown[good] = grown.get(good, 0.0) + quantity
        units[need.need_id] = units.get(need.need_id, 0.0) + made_units
        moves.append(GoodsMove(EDGE_PRODUCTION, cohort.agent_id, good, cohort.tile, quantity, "grown for itself"))
        if with_what_is_made_beside:
            beside = plot_spare.made_beside(recipe, good, quantity, plot_spare.grown_for_needs(options))
            moves.extend(GoodsMove(EDGE_PRODUCTION, cohort.agent_id, other, cohort.tile, amount, "made with the crop")
                         for other, amount in beside.items())
    return moves, grown, units


def hours_for_own_plan(cohort: Cohort, options: Mapping[str, List[Option]], fertility: float,
                       recipes: Optional[Mapping[str, Recipe]] = None,
                       land_per_run: Optional[Mapping[str, float]] = None,
                       hectares_held: Optional[float] = None,
                       held_goods: Optional[Mapping[GoodId, float]] = None) -> float:
    """Hours that grow the cohort's own-plot plan (need units by need) at this fertility. When
    `hectares_held` is given, no more than the land it holds can take (none if it holds none). With `held_goods`
    the hours include what a short tool, team or plant adds (plot_means)."""
    if fertility <= 0.0:
        return 0.0
    hours = 0.0
    hectares_left = hectares_held
    for need_id, units in sorted(cohort.own_plan_by_need.items()):
        rows = options.get(need_id)
        if rows and units > 0.0:
            wanted = units * rows[0][0] / fertility
            if hectares_left is not None:
                recipe_id = rows[0][1]
                wanted = min(wanted, hours_on_land(hectares_left, recipes[recipe_id], (land_per_run or {}).get(recipe_id, 0.0)))
                hectares_left -= wanted / math.fsum(recipes[recipe_id].labour_hours.values()) * land_per_run[recipe_id] if wanted > 0.0 else 0.0
            if held_goods is not None and wanted > 0.0:
                recipe = recipes[rows[0][1]]
                wanted = plot_means.hours_for_runs(recipe, held_goods, wanted / math.fsum(recipe.labour_hours.values()))
            hours += wanted
    return hours


def plot_hectares(units_by_need: Mapping[str, float], options: Mapping[str, List[Option]],
                  recipes: Mapping[str, Recipe], land_per_run: Mapping[str, float], fertility: float) -> float:
    """Hectare-years of land a household works to grow these need units: the hours they take at this
    fertility, in runs of the recipe that grows them, each run on the land the recipe takes."""
    if fertility <= 0.0:
        return 0.0
    hectares = 0.0
    for need_id, units in sorted(units_by_need.items()):
        rows = options.get(need_id)
        if not rows or units <= 0.0:
            continue
        hours_per_unit, recipe_id, _good, _effect = rows[0]
        hours_per_run = math.fsum(recipes[recipe_id].labour_hours.values())
        hectares += units * hours_per_unit / fertility / hours_per_run * land_per_run.get(recipe_id, 0.0)
    return hectares


def next_own_plan(plan: Mapping[str, float], unmet: Mapping[str, float], money_left: bool) -> Dict[str, float]:
    """Next year's plan: what it planned to grow, eased off so the household tries the market again,
    plus what it went short of this year if it went short with money left over (nobody sold the food).
    A household short because it spent all it had needs more paid work, not fewer hours sold."""
    kept = 1.0 - OWN_PLAN_RELEASE_SHARE_PER_YEAR
    unmet = unmet if money_left else {}
    needs = set(plan) | {need for need, units in unmet.items() if units > 0.0}
    nxt = {need: plan.get(need, 0.0) * kept + max(0.0, unmet.get(need, 0.0)) for need in sorted(needs)}
    return {need: units for need, units in nxt.items() if units > 1e-9}

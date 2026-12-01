"""What a household's plot makes besides its crop (the straw of its grain), as a rule set's choice.

Left on the field, a plot run books only the good grown for a need, and whatever else the recipe makes is lost: the
herds that eat straw then see only the straw of hired farms. Kept and offered, the household books the other outputs
with the crop (`made_beside`), puts all of it on the market with nothing held back (`offers`), and what nobody bought by
the year's end is left on the holding (`left_unsold`), so no pile is carried from year to year. A good the plot grows
for a need is never counted as made beside a crop."""
import math
from typing import Callable, Dict, FrozenSet, List, Mapping, Tuple

from .types import EDGE_SPOILAGE, GoodId, GoodsMove, Offer, Recipe


def left_on_the_field() -> bool:
    """The search rule set: a plot run books only its crop."""
    return False


def kept_and_offered() -> bool:
    """The clearing rule set: a plot run books what it makes besides the crop, and the household offers it."""
    return True


def grown_for_needs(options) -> FrozenSet[GoodId]:
    """The goods the plot's options grow for a need (`households_own.own_production_options`)."""
    return frozenset(good for rows in options.values() for _hours, _recipe, good, _effect in rows)


def made_beside(recipe: Recipe, good: GoodId, quantity: float, for_needs: FrozenSet[GoodId]) -> Dict[GoodId, float]:
    """{other good: units} a recipe makes with `quantity` of `good`: each other output in the measure the recipe gives
    it, leaving out the goods the plot grows for a need."""
    made = recipe.outputs.get(good, 0.0)
    if not made > 0.0 or not quantity > 0.0:
        return {}
    return {other: quantity * amount / made for other, amount in sorted(recipe.outputs.items())
            if other != good and other not in for_needs and amount > 0.0}


def goods_beside(options, recipes: Mapping[str, Recipe]) -> Tuple[GoodId, ...]:
    """The goods the plot's crops make besides what they are grown for, in name order."""
    for_needs = grown_for_needs(options)
    return tuple(sorted({other for rows in options.values() for _hours, recipe_id, _good, _effect in rows
                         for other, amount in recipes[recipe_id].outputs.items() if other not in for_needs and amount > 0.0}))


def made_by_plots(plot_hours: Mapping[str, Mapping[str, float]], recipes: Mapping[str, Recipe], for_needs: FrozenSet[GoodId],
                  yield_of: Callable[[str], float]) -> Dict[GoodId, float]:
    """{good: units} the plots make besides their crops in a year: for each household (`plot_hours`: its hours by
    recipe) the runs those hours work, at the yield of its ground (`yield_of(household)`), times what a run makes of
    each good the plots do not grow for a need."""
    made: Dict[GoodId, float] = {}
    for cohort, hours_by_recipe in sorted(plot_hours.items()):
        for recipe_id, hours in sorted(hours_by_recipe.items()):
            recipe = recipes[recipe_id]
            run_hours = math.fsum(recipe.labour_hours.values())
            if not run_hours > 0.0 or not hours > 0.0:
                continue
            for other, amount in sorted(recipe.outputs.items()):
                if other not in for_needs and amount > 0.0:
                    made[other] = made.get(other, 0.0) + hours / run_hours * amount * (yield_of(cohort) or 0.0)
    return made


def offers(agent: str, tile: str, held: Mapping[GoodId, float], area_of: Callable[[GoodId], str]) -> List[Offer]:
    """An offer of everything held of each good, at any price it fetches."""
    return [Offer(agent, good, area_of(good), tile, quantity, 0.0) for good, quantity in sorted(held.items()) if quantity > 0.0]


def left_unsold(agent: str, tile: str, held: Mapping[GoodId, float]) -> List[GoodsMove]:
    """The moves that take what is still held off the book: left on the holding, not carried into next year."""
    return [GoodsMove(agent, EDGE_SPOILAGE, good, tile, quantity, "left on the holding unsold")
            for good, quantity in sorted(held.items()) if quantity > 0.0]

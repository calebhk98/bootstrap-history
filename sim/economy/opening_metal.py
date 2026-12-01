"""The metal the opening's money loses each year, as a demand the opening sizes producers to.

Money made of a metal wears (struck coin), is lost (weighed metal) or spoils (a commodity). A stock that is to
last is replaced by new metal at the rate it is lost, so the producers of the backing good have a final
demand that no household bids: the mint's. The opening sizes it from the money stock the first pass left, so
the supply chain behind the coin (ore, smelting, fuel) exists from the first year at the scale the money needs
and the stock does not drain in the years it would take entry to build one.
"""
from . import mint, opening_runs, rule_sets, sites


def yearly_replacement(setup, record) -> float:
    """Units of the backing good the money in `record` loses in a year (zero for fiat money)."""
    spec = record.currency
    if spec.backing_good is None or spec.backing_per_unit <= 0.0:
        return 0.0
    return mint.loss_share(setup, spec) * record.book.money_supply(spec.currency_id) * spec.backing_per_unit


def marginal_cost(setup, record):
    """What the last unit of the backing good the opening needs costs to make, in the economy's units: the dearest
    recipe the opening runs for it, once the cheaper ones have used what deposits and joint products allow. None
    for money with no good behind it. This, not the cost of the cheapest way, is what the money's metal is worth:
    the metal that replaces the money's loss is made at the margin."""
    good = record.currency.backing_good
    if good is None:
        return None
    prices = {each: price for each, price in setup.opening_prices.items() if each in setup.specs and price > 0.0}
    final = {"nation": dict(record.goods.opening_demand)}
    ceilings = opening_runs.run_ceilings(setup.recipes, sites.limits_by_recipe(setup.site_limits))
    _ranked, runs = opening_runs.choose_recipes(final, setup.recipes, prices, setup.opening_wages,
                                                setup.opening_rate, ceilings, None, rule_sets.of(setup).recipe_shares_of_a_good)
    rows = opening_runs.unit_costs(setup.recipes, prices, setup.opening_wages, setup.opening_rate,
                                   opening_runs.required_quantities(final, runs, setup.recipes)).get(good, ())
    used = [cost for cost, recipe_id in rows if runs.get(recipe_id, 0.0) > 0.0]
    return max(used) if used else None

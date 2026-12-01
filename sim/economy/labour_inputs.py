"""What the economy hands the labour core each year besides the bids: the outside option and the routes
between tiles.

A route runs to each bordering tile; moving a person costs carrying him and his belongings the cheapest
way between the tiles.
"""
import math
from typing import Dict, List

from sim.constants import declare
from sim.labour.api import CAREER_YEARS, Route, YearInputs as CoreInputs

from . import flight_routes, rule_sets, spin_up_migration, spin_up_seats
from .households_cohort import VALUE_OF_LIFE_YEARS_OF_INCOME
from .household_time_preference import HOUSEHOLD_TIME_PREFERENCE
from .labour_ask_floor import ask_floor_by_tile
from .market_table_specs import KEY_SEPARATOR
from .setup import labour_area
from .year_labour import outside_option_by_tile

TONNES_CARRIED_PER_MIGRANT = declare(
    "TONNES_CARRIED_PER_MIGRANT", 0.1, kind="temporary_heuristic", unit="tonnes",
    source=None, confidence="D",
    why="A person and what he takes when he moves, priced at the freight rate between tiles. His own "
        "mass is about a tenth of a tonne; what he brings, the time lost on the road and the risk "
        "of it are not modelled.")


def routes_by_area(setup, carriage) -> Dict[str, List[Route]]:
    """Each tile's way out to each tile it borders, at the cost of carrying a migrant there."""
    routes: Dict[str, List[Route]] = {}
    for tile_id, tile in sorted(setup.tiles.items()):
        for neighbour in sorted(tile.borders):
            cost = carriage.cost_per_tonne(tile_id, neighbour) if neighbour in setup.tiles else math.inf
            if math.isfinite(cost):
                routes.setdefault(labour_area(tile_id), []).append(
                    Route(labour_area(neighbour), cost * TONNES_CARRIED_PER_MIGRANT))
    return routes


def routes_are_open(setup, record) -> bool:
    """Whether workers have routes between labour areas this year (`spin_up_migration.routes_open`)."""
    return spin_up_migration.routes_open(bool(getattr(record, "settling", False)), rule_sets.of(setup).spin_up_moves_workers())


def schools_of_the_year(setup, record, schools) -> tuple:
    """The schools the labour core trains through this year (`spin_up_seats`): the year's own, and whatever the rule set
    adds while the economy settles."""
    people = spin_up_seats.working_people_by_area((labour_area(cohort.tile), cohort.working_people) for cohort in record.cohorts.values())
    return rule_sets.of(setup).spin_up_seats(schools, bool(getattr(record, "settling", False)), people,
                                             spin_up_seats.markets_of(record.labour.hours_idle, KEY_SEPARATOR))


def labour_context(setup, record, view, carriage, inputs, own_plot_options=None, outside=None) -> CoreInputs:
    """The core's inputs for the year without trades or bids (the clearing adds them). `own_plot_options`
    (households_own.own_production_options) sets how low a worker's ask can fall: the household's costs less what the plot gives.
    `outside` is `outside_option_by_tile` when the caller already has it for this record and view."""
    if outside is None:
        outside = outside_option_by_tile(setup, record, view)
    plot = ask_floor_by_tile(setup, record, view, own_plot_options or {}, rule_sets.of(setup).wage_floor_of_a_worker)
    subsistence = {labour_area(tile): cost for tile, cost in outside.items()}
    taxed = flight_routes.taxed_share_by_area(inputs.taxed_share_by_tile)
    return CoreInputs(
        trades={}, bids=(), fetch_wage=setup.kernels.get("markets.fetch_wage"),
        subsistence_per_worker_year=subsistence, taxed_share=taxed,
        ask_floor_per_worker_year={labour_area(tile): value for tile, value in plot.items()},
        hours_per_worker_year=setup.working_hours_per_year,
        discount_rate=HOUSEHOLD_TIME_PREFERENCE, career_years=CAREER_YEARS,
        routes=flight_routes.with_recapture_penalty(
            routes_by_area(setup, carriage) if routes_are_open(setup, record) else {}, taxed, inputs.state_reach_by_tile, subsistence,
            None if setup.flight is None else setup.flight.expected_penalty_of_leaving),
        value_of_life_years_of_income=VALUE_OF_LIFE_YEARS_OF_INCOME,
        bondage_allowed=frozenset(labour_area(tile) for tile in inputs.bondage_tiles),
        schools=schools_of_the_year(setup, record, inputs.schools),
        bonded_for_sale={labour_area(tile): dict(by_trade)
                         for tile, by_trade in (inputs.bonded_for_sale or {}).items()})

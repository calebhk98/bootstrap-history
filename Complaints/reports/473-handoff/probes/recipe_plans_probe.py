"""Scratch: the first year's plans of one recipe's producers: capacity, expected sales, the runs the plan sets and wants, the runs its orders are
for, its coin, the output it holds and the price it expects. usage: recipe_plans_probe.py <tree> <civ> <rule set> <recipe> <output good>"""
import random, sys
tree, civ, rules_name, recipe_id, good = sys.argv[1:6]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module, plan_year
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = []
original = plan_year.plans_of
def traced(setup, record, view, arrays, money, *rest, **more):
    plans = original(setup, record, view, arrays, money, *rest, **more)
    captured.append((plans, {i: (p.capacity_runs, p.expected_sales, getattr(p, "last_runs", None), getattr(p, "staffed_runs", None), getattr(p, "idle_years", None),
                                 record.book.balance(i, money), record.book.stock(i, good, p.tile), getattr(p, "land_run_cap", None))
                             for i, p in record.producers.items() if p.recipe_id == recipe_id}, view.wage(setup.unskilled_trade, None) if False else None))
    return plans
plan_year.plans_of = traced
economy_module.plan_year.plans_of = traced
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
for year in range(2):
    outcome = economy.step(stages.year_inputs(economy))
    wage = outcome.wages.get(setup.unskilled_trade)
    plans, makers, _ = captured[year] if year < len(captured) else captured[-1]
    print("== year %d: plans made this year %d; wage %.3f" % (year, len(captured), wage))
    position = {name: place for place, name in enumerate(plans.ids)}
    for producer_id in sorted(makers)[:6]:
        capacity, sales, last, staffed, idle, coin, stock, expected = makers[producer_id]
        place = position.get(producer_id)
        runs = plans.runs[place] if place is not None else None
        wanted = plans.wanted[place] if place is not None and hasattr(plans, "wanted") else None
        ordered = plans.ordered_runs[place] if place is not None else None
        print("   %-44s capacity %7.1f expected sales %7.1f last runs %s staffed %s idle years %s | plan runs %s wanted %s ordered for %s | coin/wage %.3g holds %.3g of %s land allows runs %s" % (
            producer_id[-44:], capacity, sales, last, staffed, idle, None if runs is None else round(float(runs), 1), None if wanted is None else round(float(wanted), 1),
            None if ordered is None else round(float(ordered), 1), coin / wage, stock, good, expected))

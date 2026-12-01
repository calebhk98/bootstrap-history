"""Scratch: a civilisation's first years on a rule set: the unmet share of the food need, output, hired and idle hours, the wage, and what the
plots grow by recipe. usage: civ_first_years.py <tree> <civ> <rule set> <years>"""
import random, sys, time
tree, civ, rules_name, years = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    plot = {}
    for hours in ledger.own_plot_hours.values():
        for recipe, amount in hours.items():
            plot[recipe] = plot.get(recipe, 0.0) + amount
    captured["plot"] = plot
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
started = time.time()
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
people = sum(cohort.people for cohort in economy.record.cohorts.values())
print("%s on %s: people %.3g, tiles %d, opened in %.0f s" % (civ, rules_name, people, len(setup.tiles), time.time() - started), flush=True)
for year in range(years):
    outcome = economy.step(stages.year_inputs(economy))
    state = economy_api.spin_up_state(economy, outcome)
    top = sorted(captured["plot"].items(), key=lambda item: -item[1])[:3]
    print("  y%2d unmet/need %.3f output %.3g hired %.3g idle %.3g wage %.3f | plot hours: %s" % (
        year, state["unmet_need"] / max(state["food_need"], 1e-9), state["real_output"], state["hired_hours"], state["idle_hours"],
        outcome.wages.get(setup.unskilled_trade) or 0.0, {recipe: "%.3g" % hours for recipe, hours in top}), flush=True)

"""Scratch: the producers of one recipe at the opening and after each of the first years: capacity, expected sales, runs made, hours hired against
hours a run takes, and what they hold of each input and plant good against what a run takes.
usage: recipe_makers_probe.py <tree> <civ> <rule set> <years> <recipe>"""
import random, sys
tree, civ, rules_name, years, recipe_id = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["hired"] = ledger.hours_hired.as_plain()
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
recipe = setup.recipes[recipe_id]
run_hours = sum(recipe.labour_hours.values())
print("recipe %s: outputs %s inputs %s plant %s hours %s" % (recipe_id, dict(recipe.outputs), dict(recipe.inputs), dict(recipe.plant_goods), dict(recipe.labour_hours)))
def show(label):
    makers = sorted((producer_id, producer) for producer_id, producer in record.producers.items() if producer.recipe_id == recipe_id)
    capacity = sum(p.capacity_runs for _i, p in makers); sales = sum(p.expected_sales for _i, p in makers); last = sum(getattr(p, "last_runs", 0.0) or 0.0 for _i, p in makers)
    hired = sum(sum((captured.get("hired", {}).get(i) or {}).values()) for i, _p in makers)
    held = {good: sum(record.book.stock(i, good, p.tile) for i, p in makers) for good in list(recipe.inputs) + list(recipe.plant_goods)}
    coin = sum(record.book.balance(i, setup.currency_id) for i, _p in makers)
    print("%s makers %d capacity %.4g expected sales %.4g last runs %.4g | hours hired %.4g = runs %.4g | held %s | runs the held inputs cover %s | coin %.3g" % (
        label, len(makers), capacity, sales, last, hired, hired / run_hours if run_hours else 0.0, {g: "%.3g" % q for g, q in held.items()},
        {g: "%.4g" % (held[g] / per_run) for g, per_run in recipe.inputs.items() if per_run > 0}, coin), flush=True)
show("opening:")
for year in range(years):
    economy.step(stages.year_inputs(economy))
    show("after y%d:" % year)

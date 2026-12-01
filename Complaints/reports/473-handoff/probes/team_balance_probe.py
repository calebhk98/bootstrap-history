"""Scratch: plough teams by year: what households' plots want held (tool_wear.plant_stock_wanted over the hours they worked), what they hold after the
year, what producers hold, the price over the wage, and the plots' hours. usage: team_balance_probe.py <tree> <civ> <rule set> <years> [good]"""
import random, sys
tree, civ, rules_name, years = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
good = sys.argv[5] if len(sys.argv) > 5 else "draught_animal_kg"
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module, tool_wear
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["plot"] = {agent: dict(hours) for agent, hours in ledger.own_plot_hours.items()}
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
def held_by(agents):
    return sum(record.book.stock(agent_id, good, agent.tile) for agent_id, agent in agents.items())
print("at the opening: households hold %.4g, producers hold %.4g of %s" % (held_by(record.cohorts), held_by(record.producers), good))
makers = {producer_id: producer for producer_id, producer in record.producers.items() if setup.recipes[producer.recipe_id].outputs.get(good, 0.0) > 0.0}
print("   makers %d, capacity a year %.4g units" % (len(makers), sum(producer.capacity_runs * setup.recipes[producer.recipe_id].outputs[good] for producer in makers.values())))
users = {producer_id: producer for producer_id, producer in record.producers.items() if setup.recipes[producer.recipe_id].plant_goods.get(good, 0.0) > 0.0}
print("   producers whose plant holds it: %d, their plant at capacity %.4g units" % (len(users), sum(producer.capacity_runs * setup.recipes[producer.recipe_id].plant_goods[good] for producer in users.values())))
for year in range(years):
    outcome = economy.step(stages.year_inputs(economy))
    wage = outcome.wages.get(setup.unskilled_trade); view = economy.view()
    wanted = 0.0; hours_total = {}
    for cohort_id, hours in captured["plot"].items():
        for recipe_id, amount in hours.items():
            hours_total[recipe_id] = hours_total.get(recipe_id, 0.0) + amount
            wanted += tool_wear.plant_stock_wanted(setup.recipes[recipe_id], amount, setup.specs).get(good, 0.0)
    makers = {producer_id: producer for producer_id, producer in record.producers.items() if setup.recipes[producer.recipe_id].outputs.get(good, 0.0) > 0.0}
    capacity = sum(producer.capacity_runs * setup.recipes[producer.recipe_id].outputs[good] for producer in makers.values())
    tile = next(iter(setup.tiles)); price = view.price(good, view.area_of(good, tile))
    print("y%2d plots want held %.4g, households hold %.4g, producers hold %.4g | makers' capacity %.4g a year | price/wage %s | plot hours %s" % (
        year, wanted, held_by(record.cohorts), held_by(record.producers), capacity, "none" if not price else "%.2f" % (price / wage),
        {recipe: "%.3g" % amount for recipe, amount in sorted(hours_total.items(), key=lambda item: -item[1])[:2]}), flush=True)

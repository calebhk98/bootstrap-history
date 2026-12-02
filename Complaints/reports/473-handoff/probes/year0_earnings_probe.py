"""after the first year, producers' revenue and earnings by recipe against what the opening sized them for (expected sales at opening prices
less the variable cost of those runs at opening prices and wages). Units: opening wage times a million hours. usage: <tree> <civ> <rules> [year]"""
import random, sys, collections
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
year_shown = int(sys.argv[4]) if len(sys.argv) > 4 else 0
sys.path.insert(0, tree)
from sim.economy import api as economy_api, unit_cost
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
scale = setup.opening_wages[setup.unskilled_trade] * 1e6
planned = {}
for p in record.producers.values():
    recipe = setup.recipes[p.recipe_id]
    revenue = unit_cost.revenue_per_run(recipe, setup.opening_prices) * p.yield_factor * p.expected_sales
    cost = unit_cost.variable_cost_per_run(recipe, setup.opening_prices, setup.opening_wages) * p.expected_sales
    planned[p.agent_id] = (revenue, cost, p.expected_sales, p.capacity_runs)
for year in range(year_shown + 1):
    economy.step(stages.year_inputs(economy))
rows = collections.defaultdict(lambda: [0.0] * 8)
for p in record.producers.values():
    if p.agent_id not in planned:
        continue
    plan_revenue, plan_cost, plan_runs, plan_capacity = planned[p.agent_id]
    row = rows[p.recipe_id]
    row[0] += plan_revenue; row[1] += plan_cost
    row[2] += p.revenue_history[-1] if p.revenue_history else 0.0
    row[3] += p.net_earnings_history[-1] if p.net_earnings_history else 0.0
    row[4] += plan_runs; row[5] += (p.last_runs or 0.0); row[6] += (p.staffed_runs or 0.0); row[7] += record.capital_markets.last_dividends.get(p.agent_id, 0.0)
total = [sum(row[i] for row in rows.values()) for i in range(8)]
print("all recipes: planned revenue %.1f planned variable cost %.1f planned margin %.1f | revenue %.1f earnings %.1f dividends %.1f" % (
    total[0] / scale, total[1] / scale, (total[0] - total[1]) / scale, total[2] / scale, total[3] / scale, total[7] / scale))
print("%-26s %9s %9s %9s | %9s %9s | %8s %8s %8s" % ("recipe", "plan rev", "plan cost", "plan marg", "revenue", "earnings", "plan run", "last run", "staffed"))
for recipe_id, row in sorted(rows.items(), key=lambda item: item[1][3] - (item[1][0] - item[1][1]))[:34]:
    print("%-26s %9.1f %9.1f %9.1f | %9.1f %9.1f | %8.3g %8.3g %8.3g" % (recipe_id[:26], row[0] / scale, row[1] / scale, (row[0] - row[1]) / scale, row[2] / scale, row[3] / scale, row[4], row[5], row[6]))

"""one producer's land demand, cash and plan budget in chosen years. usage: <tree> <civ> <rules> <years,comma> <producer id>  (MEMBER env for the twin)"""
import os, random, sys
tree, civ, rules_name, years, shown = sys.argv[1], sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")], sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, land_bid_year, land_market
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
if os.environ.get("MEMBER"):
    from sim.markets.spin_up_ensemble import perturb_household_cash, cash_factor
    perturb_household_cash(economy, cash_factor(int(os.environ["MEMBER"])))
state = {"year": -1}
real = land_bid_year.firm_land_bids
def probe(setup, record, view, wanted_runs, budgets):
    bids = real(setup, record, view, wanted_runs, budgets)
    if state["year"] in years:
        producer = record.producers[shown]
        demands = [d for d in land_market.demands_of(setup, record, view, wanted_runs) if d.agent_id == shown]
        cash = record.book.balance(shown, setup.currency_id)
        print("year %d wanted runs %r budget %r cash %r free %r capacity %r land cap %r expected sales %r last runs %r idle %r" % (
            state["year"], wanted_runs.get(shown), budgets.get(shown), cash, cash - budgets.get(shown, 0.0), producer.capacity_runs,
            producer.land_run_cap, producer.expected_sales, producer.last_runs, producer.idle_years))
        for d in demands:
            print("   demand hectares %r value %r other cost %r" % (d.hectares, d.output_value_per_hectare, d.other_cost_per_hectare))
        for bid in bids:
            if bid.buyer == shown:
                print("   bid budget %r top %r flexible %r" % (bid.budget, bid.maximum_price, bid.flexible_quantity))
    return bids
land_bid_year.firm_land_bids = probe
for year in range(max(years) + 1):
    state["year"] = year
    economy.step(stages.year_inputs(economy))

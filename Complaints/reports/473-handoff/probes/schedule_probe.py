"""the labour bids one producer's schedule writes in one year, with the figures behind them. usage: <tree> <civ> <rules> <year> <producer id>..."""
import random, sys
tree, civ, rules_name, shown_year = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
shown = set(sys.argv[5:])
sys.path.insert(0, tree)
from sim.economy import api as economy_api, labour_demand
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
state = {"year": -1}
original = labour_demand.schedule
def patched(producer, recipe, view, cash, coin_charge=0.0, room_for_hours=labour_demand.room_for_hours_as_it_is_worth):
    most, bids = original(producer, recipe, view, cash, coin_charge, room_for_hours)
    if state["year"] == shown_year and producer.agent_id in shown:
        print("==", producer.agent_id, "capacity %.6g most %.6g cash %.6g expected sales %.6g bids %d hours per run %r" % (
            producer.capacity_runs, most, cash, producer.expected_sales, len(bids), dict(recipe.labour_hours)))
        for bid in bids:
            print("   %-12s %-28s hours %.8g cap %.12g" % (bid.trade, bid.area, bid.hours, bid.maximum_wage))
    return most, bids
labour_demand.schedule = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
for year in range(shown_year + 1):
    state["year"] = year
    economy.step(stages.year_inputs(economy))

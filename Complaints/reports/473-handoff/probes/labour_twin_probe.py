"""Two economies a rounding error apart stepped side by side; for one labour market (trade, area) and one year, print both twins' bids
(employer, cap, hours), the wage, the floor, the hours offered, and the hours each employer was given.
usage: labour_twin_probe.py <tree> <civ> <rule set> <difference> <year> <trade> <area>"""
import random, sys
tree, civ, rules_name, eps, shown_year, shown_trade, shown_area = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
from sim.markets.spin_up_ensemble import perturb_household_cash
from sim.labour.market import clearing_value
seen = []
original = clearing_value.clear_one_at_one_wage
def patched(state, inputs, trade, area, bids, import_costs):
    before = state.wages.get(area, {}).get(trade)
    result = original(state, inputs, trade, area, bids, import_costs)
    if trade == shown_trade and area == shown_area:
        seen.append((before, result, sorted((bid.employer, bid.maximum_wage, bid.hours) for bid in bids)))
    return result
clearing_value.clear_one_at_one_wage = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
twins = []
for factor in (1.0, 1.0 + eps):
    economy = economy_api.blank_economy(setup)
    economy_api.begin_spin_up(economy)
    if factor != 1.0:
        perturb_household_cash(economy, factor)
    twins.append(economy)
for year in range(shown_year + 1):
    kept = []
    for economy in twins:
        del seen[:]
        economy.step(stages.year_inputs(economy))
        kept.append(list(seen))
    if year == shown_year:
        for name, records in zip(("first", "twin"), kept):
            for before, result, bids in records:
                print("==", name, "wage before %r now %r target %r offered %r wanted %r hired %r" % (
                    before, result.wage, result.target_wage, result.hours_offered, result.hours_wanted, result.hours_hired))
                for employer, cap, hours in bids:
                    print("   bid %-44s cap %.12g hours %.10g" % (employer, cap, hours))
                for employer, hours in sorted(result.hired_by_employer.items()):
                    print("   hired %-42s %.10g" % (employer, hours))

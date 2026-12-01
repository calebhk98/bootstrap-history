"""Scratch: every bid of one good in one year, by buyer. usage: civ_market_bids.py <tree> <civ> <rule set> <year> <good>   (MEMBER env)"""
import os, random, sys
tree, civ, rules_name, year_asked, good_asked = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.economy import goods_clear_one_price as one_price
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
real = one_price.at_one_price
def probe(context, good, area, last_price, bids, offers):
    out = real(context, good, area, last_price, bids, offers)
    if good == good_asked and state["year"] == year_asked:
        got = {}
        for fill in out[1].fills:
            if fill.side == "buy":
                got[(fill.agent, fill.tile)] = got.get((fill.agent, fill.tile), 0.0) + fill.quantity
        print("market", area, "last", repr(last_price), "price", repr(out[1].price))
        for bid in sorted(bids, key=lambda bid: (str(bid.buyer), str(bid.tile))):
            print("  bid %-44s floor %.9g flexible %.9g reference %.9g budget %.9g top %.9g got %.9g" % (
                bid.buyer, bid.floor_quantity, bid.flexible_quantity, bid.reference_price, bid.budget, bid.maximum_price, got.get((bid.buyer, bid.tile), 0.0)))
        for offer in sorted(offers, key=lambda offer: str(offer.seller)):
            print("  offer %-42s quantity %.9g reservation %.9g" % (offer.seller, offer.quantity, offer.reservation_price))
    return out
one_price.at_one_price = probe
for year in range(year_asked + 1):
    state["year"] = year
    economy.step(stages.year_inputs(economy))

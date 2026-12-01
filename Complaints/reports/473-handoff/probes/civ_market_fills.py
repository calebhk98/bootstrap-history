"""Scratch: one good's markets in the first years, area by area: last price, cleared price, units sold, what each kind of buyer wanted and
got, and the tops of the bids. usage: civ_market_fills.py <tree> <civ> <rule set> <years> <good>   (MEMBER env: the ensemble member)"""
import os, random, sys
tree, civ, rules_name, years, good_asked = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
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
def kind_of(agent):
    text = str(agent)
    return text.split(":", 1)[0] if ":" in text else text
real = one_price.at_one_price
real_top = one_price.bid_top_at
def probe(context, good, area, last_price, bids, offers):
    seen = {}
    def top_probe(top_bids, price):
        found = real_top(top_bids, price)
        seen["top"] = (price, found)
        return found
    one_price.bid_top_at = top_probe
    out = real(context, good, area, last_price, bids, offers)
    one_price.bid_top_at = real_top
    if good == good_asked:
        result = out[1]
        wanted, got = {}, {}
        for bid in bids:
            kind = kind_of(bid.buyer)
            wanted[kind] = wanted.get(kind, 0.0) + bid.floor_quantity + bid.flexible_quantity
        for fill in result.fills:
            if fill.side == "buy":
                kind = kind_of(fill.agent)
                got[kind] = got.get(kind, 0.0) + fill.quantity
        tops = sorted({round(bid.maximum_price, 6) for bid in bids if bid.maximum_price != float("inf")})
        print("year %d %-14s last %.10g price %.10g sold %.6g offered %.6g | wanted %s | got %s | tops %s | top check %s" % (
            state["year"], area, last_price or -1, result.price or -1, result.quantity, sum(offer.quantity for offer in offers),
            {kind: "%.6g" % value for kind, value in sorted(wanted.items())}, {kind: "%.6g" % value for kind, value in sorted(got.items())},
            tops[:3], seen.get("top")))
    return out
one_price.at_one_price = probe
for year in range(years):
    state["year"] = year
    economy.step(stages.year_inputs(economy))

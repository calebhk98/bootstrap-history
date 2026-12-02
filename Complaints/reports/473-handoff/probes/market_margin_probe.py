"""one good's markets in one year: the price found and traded, the distinct reservations of posted offers near it, and units sold by kind of seller.
usage: <tree> <civ> <rules> <year> <good>   (MEMBER env for a twin)"""
import os, random, sys, collections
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
state = {"year": -1, "found": None}
real_price = one_price.clearing_price
def price_probe(buyers, curves, posted):
    state["found"] = real_price(buyers, curves, posted)
    state["curves"] = len(curves)
    return state["found"]
one_price.clearing_price = price_probe
real = one_price.at_one_price
def probe(context, good, area, last_price, bids, offers):
    out = real(context, good, area, last_price, bids, offers)
    if good == good_asked and state["year"] == year_asked:
        result = out[1]
        sold = collections.Counter()
        for fill in result.fills:
            if fill.side == "sell":
                sold[str(fill.agent).split(":")[0]] += fill.quantity
        offered = collections.Counter()
        reservations = collections.Counter()
        for offer in out[0]:
            kind = str(offer.seller).split(":")[0]
            offered[kind] += offer.quantity
            if abs(offer.reservation_price - result.price) <= 1e-6 * result.price:
                reservations[(kind, repr(offer.reservation_price))] += 1
        print("market", area, "last", repr(last_price), "found", repr(state["found"]), "price", repr(result.price), "curves", state["curves"],
              "traded %.9g" % result.quantity, [(name, getattr(result, name)) for name in ("demand", "supply", "wanted_quantity", "offered_quantity") if hasattr(result, name)])
        print("   offered", dict(offered)); print("   sold", dict(sold)); print("   reservations near the price", dict(reservations))
        tops = sorted({repr(bid.maximum_price) for bid in bids if abs(bid.maximum_price - result.price) <= 1e-6 * result.price})
        print("   bid tops near the price", tops)
    return out
one_price.at_one_price = probe
for year in range(year_asked + 1):
    state["year"] = year
    economy.step(stages.year_inputs(economy))

"""Scratch: the one-price clearing of a good's markets in chosen years: last year's price, the clearing price found, the year's price, the units
wanted and offered at it, the units traded, the curves' price range and the highest and lowest funded bid tops.
usage: one_price_trace.py <tree> <civ> <rule set> <years, comma separated> <good>"""
import math, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]; watched = sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, goods_clear_one_price as one_price, goods_market, stock_supply
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
state = {"year": -1, "wage": 1.0}
original = one_price.at_one_price
def traced(context, good, area, last_price, bids, offers):
    result = original(context, good, area, last_price, bids, offers)
    if good == watched and state["year"] in shown:
        buyers = goods_market.Buyers(bids, last_price)
        curves, posted = stock_supply.curves_and_posted(context.setup, context.record, context.view, good, offers, context.stock_floor)
        found = one_price.clearing_price(buyers, curves, posted)
        base = one_price.price_moved_from(last_price, curves, buyers)
        tops = sorted(bid.maximum_price for bid in bids if bid.budget > 0.0)
        outcome = result[1]
        wage = state["wage"]
        print("   y%d %s last %s found %s year's price %s | wanted at it %.3g offered %.3g traded %.3g | curves %d price range %s | posted %d | funded bid tops %s to %s (%d bids, coin %.3g)" % (
            state["year"], area[-16:], last_price and round(last_price / wage, 3), found and round(found / wage, 3), getattr(outcome, "price", None) and round(outcome.price / wage, 3),
            buyers.schedule.total_at(outcome.price) if getattr(outcome, "price", None) else float("nan"),
            one_price.supply_at(outcome.price, curves, posted) if getattr(outcome, "price", None) else float("nan"), getattr(outcome, "quantity", float("nan")),
            len(curves), (round(min(c.lowest_price for c in curves) / wage, 3), round(max(c.highest_price for c in curves) / wage, 3)) if curves else None, len(posted),
            tops and round(tops[0] / wage, 3), tops and round(tops[-1] / wage, 3), len(tops), sum(bid.budget for bid in bids) / wage))
    return result
one_price.at_one_price = traced
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
for year in range(max(shown) + 1):
    state["year"] = year
    outcome = economy.step(stages.year_inputs(economy))
    state["wage"] = outcome.wages.get(setup.unskilled_trade)

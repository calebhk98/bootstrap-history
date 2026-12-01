"""Scratch: a good's markets in chosen years: by market area the units bid for (floor, flexible), the coin behind them, the units offered,
and what the memory shows buyers afterwards (price, offered price, quote kind, years since a trade).
usage: good_markets_probe.py <tree> <civ> <rule set> <years, comma separated> <good>"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]; good = sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module
from sim.economy.market_memory import KEY_SEPARATOR
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original_orders = economy_module.merchant_orders
def patched_orders(setup, record, view, area_map, carriage, order_book, ledger=None):
    result = original_orders(setup, record, view, area_map, carriage, order_book, ledger)
    captured["book"] = order_book
    return result
economy_module.merchant_orders = patched_orders
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
for year in range(max(shown) + 1):
    outcome = economy.step(stages.year_inputs(economy))
    if year not in shown: continue
    wage = outcome.wages.get(setup.unskilled_trade); book = captured["book"]; view = economy.view(); memory = record.memory
    wanted = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
    for bid in book.bids_of(range(book.bid_count())):
        if bid.good == good:
            entry = wanted[bid.area][bid.buyer.split(":")[0]]
            entry[0] += bid.floor_quantity; entry[1] += bid.flexible_quantity; entry[2] += bid.budget
    offered = collections.defaultdict(lambda: collections.defaultdict(float))
    for offer in book.offers_of(range(book.offer_count())):
        if offer.good == good:
            offered[offer.area][offer.seller.split(":")[0]] += offer.quantity
    tiles_of = collections.defaultdict(list)
    for tile in sorted(setup.tiles):
        tiles_of[view.area_of(good, tile)].append(tile)
    print("== year %d %s (wage %.3f); producers' orders are in the book only if posted before the merchants'" % (year, good, wage))
    for area in sorted(set(wanted) | set(offered) | set(tiles_of)):
        key = good + KEY_SEPARATOR + area
        price, seen = memory.price(key) if hasattr(memory, "price") else None, memory.offered_price(key)
        print("   %-34s tiles %d | bid: %s | offered: %s | price/wage %s, shown to buyers %s" % (
            area[-34:], len(tiles_of.get(area, [])), {kind: "floor %.3g flex %.3g coin/wage %.3g" % (row[0], row[1], row[2] / wage) for kind, row in wanted[area].items()},
            {kind: "%.3g" % units for kind, units in offered[area].items()},
            "none" if not price else "%.3f" % (price / wage), "none" if seen is None else "%.3f" % (seen / wage)))

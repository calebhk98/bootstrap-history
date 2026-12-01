"""Scratch: the first year's land market on chosen tiles: the supply, the plots' claim, and each use's hectares asked, bid a hectare and hectares
granted, summed by recipe. usage: land_grants_probe.py <tree> <civ> <rule set> <tiles, comma separated>"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
tiles = set(sys.argv[4].split(","))
sys.path.insert(0, tree)
from sim.economy import api as economy_api, land_market
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
state = {"wage": 1.0, "calls": 0}
original = land_market._split_land
def traced(supply, own, demands, own_value):
    granted, own_kept, ceded = original(supply, own, demands, own_value)
    tile = demands[0].tile if demands else None
    if tile in tiles and state["calls"] < 2 * len(tiles):
        state["calls"] += 1
        rows = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
        for demand, got in zip(demands, granted):
            recipe = demand.agent_id.split(":")[1].split("@")[0] if ":" in demand.agent_id else demand.agent_id
            row = rows[recipe]
            row[0] += demand.hectares; row[1] += got; row[2] = max(row[2], land_market._bid_per_hectare(demand))
        print("tile %s: supply %.4g ha; plots claim %.4g at %s a hectare and keep %.4g; uses ask %.4g and get %.4g" % (
            tile, supply, own, "no figure" if own_value is None else "%.3g" % own_value, own_kept, sum(d.hectares for d in demands), sum(granted)))
        for recipe, (asked, got, bid) in sorted(rows.items(), key=lambda item: -item[1][2]):
            print("     %-22s asks %10.4g gets %10.4g (%.2f) bids %.4g a hectare" % (recipe, asked, got, got / asked if asked else 0.0, bid))
    return granted, own_kept, ceded
land_market._split_land = traced
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
state["calls"] = 0
economy.step(stages.year_inputs(economy))

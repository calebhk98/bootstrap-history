"""Scratch: replay a civilisation's hidden years and pickle every year's row. usage: dump_rows.py <tree> <civ> <rule set> <cash factor> <out>"""
import pickle, random, sys
tree, civ, rules_name, factor, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5]
sys.path.insert(0, tree)
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
watched, rows = markets_api.spin_up_stages(game, cash_factor=factor, with_flows=True)
kept = []
for row in rows:
    kept.append(row)
    pickle.dump({"watched": watched, "rows": kept}, open(out + ".part", "wb"))
import os
os.replace(out + ".part", out)
print("done", len(kept))

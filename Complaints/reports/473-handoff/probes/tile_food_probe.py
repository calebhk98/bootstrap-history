"""Scratch: by tile in chosen years: fertility, plot and sold hours a worker, food grown, bought and eaten a head, coin a head, local prices.
usage: tile_food_probe.py <tree> <civ> <rule set> <years, comma separated>"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module, titles_plots
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["plot"] = {agent: dict(hours) for agent, hours in ledger.own_plot_hours.items()}
    captured["sold"] = dict(ledger.hours_sold)
    captured["wages"] = dict(ledger.wages_in)
    captured["spare"] = ledger.spare_hours
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
for year in range(max(shown) + 1):
    outcome = economy.step(stages.year_inputs(economy))
    if year not in shown: continue
    view = economy.view()
    accounts = {account.cohort: account for account in outcome.accounts.cohorts}
    rows = collections.defaultdict(lambda: collections.defaultdict(float))
    for cohort in record.cohorts.values():
        account = accounts.get(cohort.agent_id)
        if account is None: continue
        row = rows[cohort.tile]
        row["people"] += cohort.people; row["working"] += cohort.working_people
        row["plot"] += sum(captured["plot"].get(cohort.agent_id, {}).values()); row["sold"] += captured["sold"].get(cohort.agent_id, 0.0)
        row["wages"] += captured["wages"].get(cohort.agent_id, 0.0)
        row["spare"] += captured["spare"].get(cohort.agent_id, 0.0)
        row["coin"] += record.book.balance(cohort.agent_id, setup.currency_id)
        row["eaten"] += account.eaten_per_head * account.people; row["need"] += account.need_per_head * account.people
        row["bought"] += account.bought_per_head * account.people; row["grown"] += account.own_plot_per_head * account.people
    wage = outcome.wages.get(setup.unskilled_trade)
    print("== year %d  unskilled wage %.3f" % (year, wage))
    print("   tile fertility people(1e3) | a worker: plot h, sold h, spare h, wage income/wage (h) | a head: grown bought eaten/need coin/wage (h) | hours of wage a unit: wheat flour bread meat")
    for tile in sorted(rows, key=lambda name: rows[name]["eaten"] / max(rows[name]["need"], 1e-9)):
        row = rows[tile]; people, working = row["people"], max(row["working"], 1e-9)
        def price(good):
            value = view.price(good, view.area_of(good, tile))
            return "  -  " if not value else "%5.2f" % (value / wage)
        print("   %-18s %.2f %7.0f | %5.0f %5.0f %5.0f %6.0f | %6.1f %6.1f %5.2f %7.0f | %s %s %s %s" % (
            tile, setup.tiles[tile].fertility, people / 1e3, row["plot"] / working, row["sold"] / working, row["spare"] / working, row["wages"] / working / wage,
            row["grown"] / people, row["bought"] / people, row["eaten"] / max(row["need"], 1e-9), row["coin"] / people / wage,
            price("wheat_kg"), price("flour_kg"), price("bread_kg"), price("meat_kg")))

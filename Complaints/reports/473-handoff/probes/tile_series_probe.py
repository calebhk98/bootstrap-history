"""Scratch: chosen tiles through chosen years: plot, sold, spare and household hours a worker, food grown, bought and eaten a head, coin, the
means held a head, the local wage over the national one, and the tile's makers (how many, hours hired, coin).
usage: tile_series_probe.py <tree> <civ> <rule set> <years, comma separated> <tiles, comma separated>"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]
watched = sys.argv[5].split(",")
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
    captured["work"] = dict(getattr(self, "_work_hours", {}) or {})
    captured["hired"] = ledger.hours_hired.as_plain()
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
    for cohort in record.cohorts.values():
        row = rows[cohort.tile]
        row["work"] += captured["work"].get(cohort.agent_id, 0.0)
        for good in ("draught_animal_kg", "iron_tools_kg", "wooden_tools_kg", "flint_tool_kg"):
            row[good] += record.book.stock(cohort.agent_id, good, cohort.tile)
    makers = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for producer_id, producer in record.producers.items():
        entry = makers[producer.tile]
        entry[0] += producer.capacity_runs > 0.0
        entry[1] += sum((captured["hired"].get(producer_id) or {}).values())
        entry[2] += record.book.balance(producer_id, setup.currency_id)
    for tile in watched:
        row = rows[tile]; people, working = row["people"], max(row["working"], 1e-9)
        local = view.wage(setup.unskilled_trade, view.area_of(setup.unskilled_trade, tile)) if hasattr(view, "wage") else float("nan")
        print("y%2d %-18s a worker: plot %4.0f sold %4.0f spare %4.0f home %4.0f | a head: grown %5.1f bought %5.1f eaten/need %.2f coin %6.0f h | held a head: team %5.1f iron %5.2f wood %5.2f | local wage/national %.2f | makers %3d hiring %.3g h coin %.3g h" % (
            year, tile, row["plot"] / working, row["sold"] / working, row["spare"] / working, row["work"] / working, row["grown"] / people, row["bought"] / people,
            row["eaten"] / max(row["need"], 1e-9), row["coin"] / people / wage, row["draught_animal_kg"] / people, row["iron_tools_kg"] / people, row["wooden_tools_kg"] / people,
            (local or 0.0) / wage, makers[tile][0], makers[tile][1], makers[tile][2] / wage))

"""Scratch: one tile's hour supply in chosen years: each cohort's whole hours, plan, household work, plot rule numbers, hours kept, sold, and its markets' wages.
usage: tile_hours_probe.py <tree> <civ> <rule set> <years> <tile>"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]; tile_name = sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module, household_hours_year
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original_supply = economy_module.Economy._hour_supply
def patched_supply(self, everyone, view):
    supply = original_supply(self, everyone, view)
    captured["supply"] = supply
    return supply
economy_module.Economy._hour_supply = patched_supply
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["plot"] = {agent: dict(hours) for agent, hours in ledger.own_plot_hours.items()}
    captured["sold"] = dict(ledger.hours_sold)
    captured["wages"] = dict(ledger.wages_in)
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
    view = economy.view(); supply = captured["supply"]
    national = outcome.wages.get(setup.unskilled_trade)
    print("== year %d national unskilled wage %.3f" % (year, national))
    offers_of = collections.defaultdict(list)
    for offer in supply.rows().objects() if hasattr(supply.rows(), "objects") else supply.offers:
        offers_of[offer.worker].append(offer)
    count = 0
    for cohort in sorted(record.cohorts.values(), key=lambda each: each.agent_id):
        if cohort.tile != tile_name: continue
        count += 1
        if count > 3: continue
        working = max(cohort.working_people, 1e-9)
        mine = offers_of.get(cohort.agent_id, [])
        whole = sum(offer.hours for offer in mine)
        parameters = supply._parameters.get(cohort.agent_id)
        by_market = collections.defaultdict(float)
        for offer in mine: by_market[(offer.trade, offer.area)] += offer.hours
        top = sorted(by_market.items(), key=lambda item: -item[1])[:4]
        print("  %s people %.3g working %.3g | a worker: whole %.0f plan %.0f home %.0f kept %.0f sold %.0f plot worked %.0f | wage income/national wage %.0f h" % (
            cohort.agent_id, cohort.people, cohort.working_people, whole / working, supply.plan_hours.get(cohort.agent_id, 0.0) / working,
            supply.work_hours.get(cohort.agent_id, 0.0) / working, supply.kept.get(cohort.agent_id, 0.0) / working, captured["sold"].get(cohort.agent_id, 0.0) / working,
            sum(captured["plot"].get(cohort.agent_id, {}).values()) / working, captured["wages"].get(cohort.agent_id, 0.0) / working / national))
        if parameters is not None:
            schedule = household_hours_year.plot_schedule(*parameters)
            print("     plot rule: hours a worker %.0f, return %.4g (over national wage %.3f), usable %.0f | kept at national wage %.0f, at 3x %.0f, at 30x %.0f" % (
                parameters[0], parameters[1], parameters[1] / national, parameters[2], schedule(national), schedule(3 * national), schedule(30 * national)))
        print("     offers (trade, area, hours a worker, wage there/national, reservation/national): %s" % [
            (trade, area[-22:], round(hours / working), round((view.wage(trade, area) or 0.0) / national, 2)) for (trade, area), hours in top])
        print("     reservation wages over national: %s" % sorted({round(offer.reservation_wage / national, 2) for offer in mine})[:6])
    print("  cohorts on the tile:", count)

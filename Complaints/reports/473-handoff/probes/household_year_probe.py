"""Scratch: a civilisation's households in the first years: by income class the people, working people, plot land, plot hours, hours sold,
hours of household work, food eaten over need, bought and grown a head, real income a head. usage: household_year_probe.py <tree> <civ> <rule set> [years]"""
import collections, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
years = int(sys.argv[4]) if len(sys.argv) > 4 else 2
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
    captured["grown"] = dict(getattr(ledger, "grown", {}) or {})
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
print("working hours a year a worker:", setup.working_hours_per_year)
for year in range(years):
    outcome = economy.step(stages.year_inputs(economy))
    held = titles_plots.hectares_held(setup, record)
    classes = collections.defaultdict(lambda: collections.defaultdict(float))
    recipes_hours = collections.defaultdict(float)
    for cohort in record.cohorts.values():
        row = classes[cohort.income_class]
        row["people"] += cohort.people; row["working"] += cohort.working_people
        row["land"] += held.get(cohort.agent_id, 0.0)
        plot = captured["plot"].get(cohort.agent_id, {})
        row["plot_hours"] += sum(plot.values()); row["sold"] += captured["sold"].get(cohort.agent_id, 0.0)
        row["cash"] += record.book.money(cohort.agent_id, setup.currency_id) if hasattr(record.book, "money") else 0.0
        for recipe, hours in plot.items():
            recipes_hours[recipe] += hours
    accounts = {(account.cohort): account for account in outcome.accounts.cohorts} if outcome.accounts is not None else {}
    eaten = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0.0])
    for cohort in record.cohorts.values():
        account = accounts.get(cohort.agent_id)
        if account is None: continue
        row = eaten[cohort.income_class]
        row[0] += account.eaten_per_head * account.people; row[1] += account.bought_per_head * account.people
        row[2] += account.own_plot_per_head * account.people; row[3] += account.need_per_head * account.people
        row[4] += account.real_income_per_head * account.people
    total_working = sum(row["working"] for row in classes.values()); total_people = sum(row["people"] for row in classes.values())
    print("== year %d: people %.4g working %.4g (%.2f of people); hours they have %.4g; plot hours by recipe %s" % (
        year, total_people, total_working, total_working / total_people, total_working * setup.working_hours_per_year,
        {recipe: "%.3g" % hours for recipe, hours in sorted(recipes_hours.items(), key=lambda item: -item[1])[:5]}))
    print("   class people(1e6) plot land ha/head plot h/worker sold h/worker | eaten/need bought grown (units a head) real income a head")
    for income_class in sorted(classes):
        row, food = classes[income_class], eaten[income_class]
        people = row["people"]
        print("   %5d %8.3f %10.3f %10.0f %10.0f | %6.2f %7.1f %7.1f %8.2f" % (income_class, people / 1e6, row["land"] / people, row["plot_hours"] / row["working"], row["sold"] / row["working"],
              food[0] / food[3] if food[3] else 0.0, food[1] / people, food[2] / people, food[4] / people))
    state = economy_api.spin_up_state(economy, outcome)
    print("   hired %.4g idle %.4g unmet/need %.3f wage %.3f" % (state["hired_hours"], state["idle_hours"], state["unmet_need"] / state["food_need"], outcome.wages.get(setup.unskilled_trade)))

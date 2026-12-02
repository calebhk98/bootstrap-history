"""households' coin against their own rule, at the opening and after chosen years: the coin held, the cash target the close set, the
income the purse was struck from against the coin income the year paid (wages and property income), what they own of producers, and
producers' coin against the coin the close keeps. Totals over cohorts, in units of the year's unskilled wage times a thousand million hours.
usage: purse_probe.py <tree> <civ> <rule set> <years, comma separated>"""
import random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["wages"] = dict(ledger.wages_in)
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
money = setup.currency_id
def line(label, wage):
    cohorts = list(record.cohorts.values())
    coin = sum(record.book.balance(c.agent_id, money) for c in cohorts)
    target = sum((getattr(c, "cash_target", 0.0) or 0.0) for c in cohorts)
    income = sum((getattr(c, "last_year_income", 0.0) or 0.0) for c in cohorts)
    shares = sum((getattr(c, "share_wealth", 0.0) or 0.0) for c in cohorts)
    expected = sum((getattr(c, "expected_spending", 0.0) or 0.0) for c in cohorts)
    wages = sum(captured.get("wages", {}).get(c.agent_id, 0.0) for c in cohorts)
    property_income = sum(record.capital_markets.property_income.get(c.agent_id, 0.0) for c in cohorts)
    producers = sum(record.book.balance(i, money) for i in record.producers)
    scale = wage * 1e9
    print("%-9s wage %.3f | households: coin %.2f target %.2f | income on record %.2f, wages paid in coin %.2f, property income %.2f | own of producers %.2f | expected spending %.2f | producers' coin %.2f" % (
        label, wage, coin / scale, target / scale, income / scale, wages / scale, property_income / scale, shares / scale, expected / scale, producers / scale), flush=True)
line("opening", setup.opening_wages[setup.unskilled_trade])
for year in range(max(shown) + 1):
    outcome = economy.step(stages.year_inputs(economy))
    if year in shown:
        line("after y%d" % year, outcome.wages.get(setup.unskilled_trade))

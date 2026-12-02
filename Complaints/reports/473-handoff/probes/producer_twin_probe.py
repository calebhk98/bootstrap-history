"""one producer year by year in two twins a rounding error apart: money, loans owed, dividend, runs, earnings, expected sales, capacity.
usage: <tree> <civ> <rules> <last year> <producer id>"""
import random, sys, dataclasses
tree, civ, rules_name, last_year, shown = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
from sim.markets.spin_up_ensemble import perturb_household_cash
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
twins = []
for factor in (1.0, 1.0 + 1e-9):
    economy = economy_api.blank_economy(setup)
    economy_api.begin_spin_up(economy)
    if factor != 1.0:
        perturb_household_cash(economy, factor)
    twins.append(economy)
def line(economy):
    record = economy.record
    producer = record.producers[shown]
    loans = [loan for loan in record.credit.loans if getattr(loan, "borrower", None) == shown]
    owed = sum(getattr(loan, "principal", 0.0) for loan in loans)
    requests = [request for request in record.credit.loan_requests if getattr(request, "borrower", None) == shown]
    asked = [(getattr(r, "kind", None), getattr(r, "amount", None)) for r in requests]
    fields = {name: getattr(producer, name) for name in ("capacity_runs", "expected_sales", "last_runs", "staffed_runs", "cash_target", "idle_years", "years_of_loss")
              if hasattr(producer, name)}
    return "money %r owed %r asked %r dividend %r earnings %r revenue %r %r stock %r" % (
        record.book.balance(shown, setup.currency_id), owed, asked, record.capital_markets.last_dividends.get(shown),
        producer.net_earnings_history[-1:] , producer.revenue_history[-1:], fields,
        {good: record.book.goods_of(shown).get(good) for good in ()} )
for year in range(last_year + 1):
    for economy in twins:
        economy.step(stages.year_inputs(economy))
    print("== year", year)
    for name, economy in zip(("first", "twin "), twins):
        print("  ", name, line(economy)[:600])

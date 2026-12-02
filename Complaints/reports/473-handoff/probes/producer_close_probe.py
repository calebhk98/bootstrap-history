"""producers' coin against their close's rule, opening and chosen years: coin at year start, the cash target, earnings on record, dividends paid,
households' property income; totals in units of the opening wage times a thousand million hours. usage: <tree> <civ> <rules> <years,comma>"""
import random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
money = setup.currency_id
scale = setup.opening_wages[setup.unskilled_trade] * 1e9
def line(label):
    producers = list(record.producers.values())
    coin = sum(record.book.balance(p.agent_id, money) for p in producers)
    target = sum(p.cash_target for p in producers)
    earnings = sum(p.net_earnings_history[-1] for p in producers if p.net_earnings_history)
    gains = sum(max(0.0, p.net_earnings_history[-1]) for p in producers if p.net_earnings_history)
    revenue = sum(p.revenue_history[-1] for p in producers if p.revenue_history)
    dividends = sum(record.capital_markets.last_dividends.values())
    cohorts = set(record.cohorts)
    property_income = sum(v for k, v in record.capital_markets.property_income.items() if k in cohorts)
    other_income = sum(v for k, v in record.capital_markets.property_income.items() if k not in cohorts)
    idle = sum(1 for p in producers if p.idle_years > 0)
    print("%-9s producers: coin %.3f target %.3f | revenue %.3f earnings %.3f (gains alone %.3f) dividends %.3f | property income: households %.3f others %.3f | idle producers %d of %d" % (
        label, coin / scale, target / scale, revenue / scale, earnings / scale, gains / scale, dividends / scale, property_income / scale, other_income / scale, idle, len(producers)), flush=True)
line("opening")
for year in range(max(shown) + 1):
    economy.step(stages.year_inputs(economy))
    if year in shown:
        line("after y%d" % year)

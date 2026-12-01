"""Scratch: one cohort's year: income, coin, its bids by need (units, price, budget, ceiling), what it bought and what stayed unmet.
usage: cohort_orders_probe.py <tree> <civ> <rule set> <years, comma separated> <cohort id>"""
import collections, json, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
shown = [int(x) for x in sys.argv[4].split(",")]; who = sys.argv[5]
sys.path.insert(0, tree)
from sim.economy import api as economy_api, economy as economy_module, goods_order_book
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages
goods = json.load(open(tree + "/data/world/needs.json")).get("goods", {})
def need_of(good):
    satisfies = (goods.get(good) or {}).get("satisfies") or {}
    return max(satisfies, key=satisfies.get) if satisfies else "?"
captured = {}
original = economy_module.Economy._outcome
def patched(self, ledger, *rest):
    captured["ledger"] = ledger
    return original(self, ledger, *rest)
economy_module.Economy._outcome = patched
original_orders = economy_module.cohort_orders
def patched_orders(setup, record, view, ledger, order_book, own_options=None):
    funds = original_orders(setup, record, view, ledger, order_book, own_options)
    captured["book"] = order_book
    captured["cash"] = record.book.balance(who, setup.currency_id)
    return funds
economy_module.cohort_orders = patched_orders
_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
economy = economy_api.blank_economy(setup)
economy_api.begin_spin_up(economy)
record = economy.record
for year in range(max(shown) + 1):
    if year in shown:
        before = {good: record.book.stock(who, good, record.cohorts[who].tile) for good in goods}
    outcome = economy.step(stages.year_inputs(economy))
    if year not in shown: continue
    cohort = record.cohorts[who]; ledger = captured["ledger"]; wage = outcome.wages.get(setup.unskilled_trade)
    account = next(each for each in outcome.accounts.cohorts if each.cohort == who)
    people = cohort.people
    print("== year %d %s people %.3g | a head, in hours of the unskilled wage: wage income %.0f, coin before orders %.0f, coin now %.0f | food eaten/need %.2f grown %.1f bought %.1f need %.1f" % (
        year, who, people, ledger.wages_in.get(who, 0.0) / people / wage, captured["cash"] / people / wage, record.book.balance(who, setup.currency_id) / people / wage,
        account.eaten_per_head / account.need_per_head, account.own_plot_per_head, account.bought_per_head, account.need_per_head))
    print("   account fields:", {name: round(getattr(account, name), 3) for name in dir(account) if not name.startswith("_") and isinstance(getattr(account, name), float)})
    book = captured["book"]
    book.flush()
    bids = [bid for bid in book.bids_of(range(book.bid_count())) if bid.buyer == who]
    by_need = collections.defaultdict(lambda: [0.0, 0.0, []])
    for bid in bids:
        entry = by_need[need_of(bid.good)]
        entry[0] += bid.budget; entry[1] += (bid.floor_quantity + bid.flexible_quantity) * bid.reference_price
        entry[2].append((bid.good, round((bid.floor_quantity) / people, 2), round(bid.flexible_quantity / people, 2), round(bid.reference_price / wage, 3), round(bid.budget / people / wage, 1), round(bid.maximum_price / wage, 3)))
    print("   bids by need (budget a head in wage hours; then good, floor units a head, flexible units a head, price, budget, ceiling):")
    for need, (budget, value, rows) in sorted(by_need.items(), key=lambda item: -item[1][0]):
        print("     %-18s budget %7.1f | %s" % (need, budget / people / wage, sorted(rows, key=lambda row: -row[4])[:5]))
    unmet = getattr(cohort, "unmet_floor_by_need", None)
    print("   unmet floors by need (units a head):", {need: round(units / people, 2) for need, units in (unmet or {}).items() if units > 0})
    print("   own plan by need (units a head):", {need: round(units / people, 1) for need, units in (cohort.own_plan_by_need or {}).items()})

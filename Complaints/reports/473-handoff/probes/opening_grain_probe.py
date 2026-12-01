"""Scratch: why an opening builds (or does not build) a grain chain. Wraps the opening's steps and prints, for the last pass of the
opening solve: the final demand for food goods, the ranking and runs of the grain chain, the producers' capacity by recipe after
placement, after the fit to supply and after the fit to land, the land claims and grants by recipe, and what the first year's plots grew.
usage: opening_grain_probe.py <tree> <civ> <rule set>"""
import collections, json, random, sys
tree, civ, rules_name = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, tree)
from sim.economy import api as economy_api
from sim.economy import land_priority, opening, opening_land_fit, opening_runs
from sim.engine.ui_port import Sim, load, load_civ
from sim.markets import api as markets_api
from sim.markets import spin_up_stages as stages

needs = json.load(open(tree + "/data/world/needs.json"))
FOOD = {good: entry["satisfies"]["food"] for good, entry in needs["goods"].items() if "food" in (entry.get("satisfies") or {})}
CHAIN = ("wheat_kg", "millet_kg", "flour_kg", "bread_kg", "cooked_meal_kg", "vegetable_kg", "fish_kg", "salted_fish_kg", "meat_kg", "nightsoil_kg")
seen = {}

def capacity_by_recipe(record):
    totals = collections.defaultdict(lambda: [0.0, 0.0, 0, 0.0])
    for producer in record.producers.values():
        row = totals[producer.recipe_id]
        row[0] += producer.capacity_runs
        row[1] += producer.expected_sales
        row[2] += 1
        cap = getattr(producer, "land_run_cap", None)
        row[3] += cap if cap is not None and cap == cap else 0.0
    return {recipe: tuple(row) for recipe, row in totals.items()}

real_country = opening._open_country_producers
def country(setup, record, area_map, carriage, priced_goods, final_by_tile, country_id):
    final = collections.defaultdict(float)
    for tile, demand in final_by_tile.items():
        for good, quantity in demand.items():
            final[good] += quantity
    seen["final"] = {good: final.get(good, 0.0) for good in FOOD}
    seen["prices"] = {good: priced_goods.get(good) for good in list(FOOD) + ["nightsoil_kg"]}
    seen["setup"] = setup
    seen.setdefault("countries", []).append(country_id)
    return real_country(setup, record, area_map, carriage, priced_goods, final_by_tile, country_id)
opening._open_country_producers = country

real_choose = opening_runs.choose_recipes
def choose(final_by_tile, recipes, prices, wages, rate, ceilings=None, yields=None, *rest):
    ranked, runs = real_choose(final_by_tile, recipes, prices, wages, rate, ceilings, yields, *rest)
    costs = opening_runs.unit_costs(recipes, prices, wages, rate, None, yields)
    seen["ranked"] = {good: [(recipe_id, round(cost, 4)) for cost, recipe_id in costs.get(good, [])] for good in CHAIN}
    seen["runs"] = {recipe_id: runs.get(recipe_id, 0.0) for recipe_id in recipes if any(good in recipes[recipe_id].outputs for good in CHAIN)}
    seen["ceilings"] = {recipe_id: value for recipe_id, value in (ceilings or {}).items() if any(good in recipes[recipe_id].outputs for good in CHAIN)}
    seen["yields"] = {recipe_id: (yields or {}).get(recipe_id) for recipe_id in seen["runs"]}
    seen["recipes_ranked_over"] = len(recipes)
    return ranked, runs
opening_runs.choose_recipes = choose

real_supply = opening_runs.fit_to_supply
def supply(setup, record, *rest):
    if not rest:
        seen["placed"] = capacity_by_recipe(record)
    out = real_supply(setup, record, *rest)
    if not rest:
        seen["after_supply"] = capacity_by_recipe(record)
    return out
opening_runs.fit_to_supply = supply

real_land = opening_land_fit.fit_to_land
def land(setup, record):
    out = real_land(setup, record)
    seen["after_land"] = capacity_by_recipe(record)
    return out
opening_land_fit.fit_to_land = land

real_allocate = land_priority.allocate_by_bid
def allocate(supply_hectares, claims):
    granted = real_allocate(supply_hectares, claims)
    book = seen.setdefault("land", collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0]))
    seen["land_supply"] = seen.get("land_supply", 0.0) + supply_hectares
    for claimant, bid, hectares in claims:
        text = str(claimant)
        kind = text.split("@")[0] if text.startswith("producer:") else text.split(":")[0]
        row = book[kind]
        row[0] += hectares; row[1] += granted.get(claimant, 0.0); row[2] += bid * hectares; row[3] += 1
    return granted
land_priority.allocate_by_bid = allocate

real_open = opening._open
def opened(setup, replacement, plans=None, start=None):
    for key in ("land", "land_supply"):
        seen.pop(key, None)
    seen["passes"] = seen.get("passes", 0) + 1
    return real_open(setup, replacement, plans, start)
opening._open = opened

_t, _p, nodes, _w, _g = load()
game = Sim(nodes, [], random.Random(1), events=False, manual=True, civ=load_civ(civ), cfg=markets_api.rule_set_configuration(rules_name))
setup = game.view("agent_opening_setup")()
print("recipes in the setup:", len(setup.recipes), "| countries:", sorted(setup.recipes_by_country) if setup.recipes_by_country else None)
for name in ("millet_kg", "flour_kg_millet", "flour_kg_millet_wholemeal", "flour_kg", "flour_kg_wholemeal", "wheat_kg", "wheat_hoe_kg", "vegetable_kg"):
    home = [country for country, allowed in (setup.recipes_by_country or {}).items() if name in allowed]
    print("   %-28s in setup %-5s allowed in %s" % (name, name in setup.recipes, home))
print("opening prices:", {good: setup.opening_prices.get(good) for good in ("millet_kg", "wheat_kg", "flour_kg", "bread_kg", "vegetable_kg", "fish_kg", "nightsoil_kg")})
economy = economy_api.blank_economy(setup)
print("opening passes:", seen.get("passes"), "countries placed in the last pass:", seen.get("countries", [])[-3:])
print("final demand (last pass), food goods, with opening price and price over food value:")
for good, quantity in sorted(seen["final"].items(), key=lambda item: -item[1] * FOOD[item[0]]):
    price = seen["prices"].get(good)
    if quantity > 0.0 or good in CHAIN:
        print("   %-18s demand %.4g  food units %.4g  price %s  price a food unit %s" % (good, quantity, quantity * FOOD[good], "%.4f" % price if price else None, "%.3f" % (price / FOOD[good]) if price else None))
print("ranking (recipe, unit cost) and runs chosen; recipes ranked over:", seen["recipes_ranked_over"])
for good in CHAIN:
    print("   %-16s %s" % (good, seen["ranked"].get(good)))
print("   runs:", {recipe: "%.4g" % value for recipe, value in sorted(seen["runs"].items())})
print("   ceilings:", {recipe: "%.4g" % value for recipe, value in sorted(seen["ceilings"].items())})
print("   yields:", {recipe: (round(value, 3) if value else value) for recipe, value in sorted(seen["yields"].items())})
print("capacity runs by recipe (producers): placed -> after fit to supply -> after fit to land (land run cap summed)")
recipes = sorted(set(seen["placed"]) | set(seen["after_land"]))
for recipe in recipes:
    if any(good in setup.recipes[recipe].outputs for good in CHAIN):
        placed, after_supply, after_land = (seen[key].get(recipe, (0, 0, 0, 0)) for key in ("placed", "after_supply", "after_land"))
        print("   %-28s %10.4g -> %10.4g -> %10.4g   producers %d  land cap %.4g" % (recipe, placed[0], after_supply[0], after_land[0], after_land[2], after_land[3]))
print("land (last opening pass): supply over the calls %.4g hectares; by claimant kind: asked, granted, mean bid a hectare, claims" % seen.get("land_supply", 0.0))
for kind, (asked, granted, bid_value, count) in sorted(seen.get("land", {}).items(), key=lambda item: -item[1][0])[:16]:
    print("   %-34s asked %10.4g granted %10.4g mean bid %10.4g claims %d" % (kind, asked, granted, bid_value / asked if asked else 0.0, count))
economy_api.begin_spin_up(economy)
outcome = economy.step(stages.year_inputs(economy))
accounts = getattr(outcome, "accounts", None)
print("first year: unmet need", economy_api.spin_up_state(economy, outcome).get("unmet_need"))
if accounts is not None:
    grown = {good: figures.production_grown for good, figures in accounts.goods.items() if getattr(figures, "production_grown", 0.0)}
    print("   grown on plots by good:", {good: "%.4g" % value for good, value in sorted(grown.items(), key=lambda item: -item[1])[:10]})
    heads = [(cohort.own_plot_per_head, cohort.bought_per_head) for cohort in accounts.cohorts]
    print("   cohorts: mean own-plot food a head %.4g, bought a head %.4g (need units)" % (sum(h[0] for h in heads) / len(heads), sum(h[1] for h in heads) / len(heads)))
else:
    print("   the outcome carries no accounts")

"""Scratch: read a saved-rows pickle: the economy by year, households' market spending by need, a head figures, hours a unit."""
import json, pickle, sys
path, repo = sys.argv[1], sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 5
a = pickle.load(open(path, "rb"))["rows"]
goods = json.load(open(repo + "/data/world/needs.json")).get("goods", {})
def need_of(good):
    satisfies = (goods.get(good) or {}).get("satisfies") or {}
    return max(satisfies, key=satisfies.get) if satisfies else "?"
people = a[0]["food_need"] / 236.33
print("people about %.2fe6; years %d" % (people / 1e6, len(a)))
print("yr price_level wage hh coin prod coin output hours idle unmet/need | hh market spending by need (1e9) | a head: steel kg, firewood t, coal t, grain+flour+bread kg bought")
for index in sorted(set(list(range(0, len(a), step)) + [len(a) - 1])):
    r = a[index]
    spend = {}
    for good, kinds in r["flows"]["bought"].items():
        value = kinds.get("household", 0.0) * (r["all_prices"].get(good) or 0.0)
        if value: spend[need_of(good)] = spend.get(need_of(good), 0.0) + value
    total = sum(spend.values())
    top = sorted(spend.items(), key=lambda item: -item[1])[:6]
    bought = lambda good: (r["flows"]["bought"].get(good) or {}).get("household", 0.0)
    print("%2d %.3f %.3f %.2f %.2f %.2f %.3f %.3f %.3f | %.2f: %s | %.1f %.2f %.2f %.0f" % (index, r["price_level"], r["wage"], r["money_households"] / 1e9, r["money_producers"] / 1e9,
          r["real_output"] / 1e9, r["hired_hours"] / 1e9, r["idle_hours"] / 1e9, r["unmet_need"] / r["food_need"], total / 1e9, " ".join("%s %.2f" % (need[:8], value / 1e9) for need, value in top),
          bought("steel_noric_kg") / people, bought("firewood_kg") / people / 1000, bought("coal_kg") / people / 1000, (bought("wheat_kg") + bought("millet_kg") + bought("flour_kg") + bought("bread_kg")) / people))
r = a[min(60, len(a) - 1)]
print("late year hours of the unskilled wage a unit:", {good: round(r["all_prices"][good] / r["wage"], 3) for good in ("wheat_kg", "millet_kg", "flour_kg", "bread_kg", "meat_kg", "vegetable_kg", "cloth_kg", "steel_noric_kg", "iron_bar_kg", "firewood_kg") if r["all_prices"].get(good)})
last = a[-11:]
print("largest yearly change in the last ten years:", {key: round(max(abs(second[key] - first[key]) / max(abs(first[key]), 1e-12) for first, second in zip(last, last[1:])), 4) for key in ("price_level", "rate", "real_output", "hired_hours", "inventory_value")})

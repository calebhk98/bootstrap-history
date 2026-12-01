"""Scratch: for named goods, by year: price over wage and the units sold and bought by kind of agent, from a saved-rows pickle (saved_rows_replay.py). usage: goods_by_year.py <pickle> <goods, comma separated> <years, comma separated>"""
import pickle, sys
path = sys.argv[1]; goods = sys.argv[2].split(","); years = [int(x) for x in sys.argv[3].split(",")]
a = pickle.load(open(path, "rb"))["rows"]
print("flows keys:", list(a[0]["flows"].keys()))
for good in goods:
    print("==", good)
    for year in years:
        if year >= len(a): continue
        r = a[year]; flows = r["flows"]
        price = r["all_prices"].get(good)
        line = "%2d price/wage %s" % (year, "None" if price is None else "%.4f" % (price / r["wage"]))
        for key, table in flows.items():
            value = table.get(good)
            if value is None: continue
            if isinstance(value, dict):
                line += " | %s: %s" % (key, " ".join("%s %.3g" % (kind, amount) for kind, amount in sorted(value.items()) if amount))
            else:
                line += " | %s %.3g" % (key, value)
        print(line)

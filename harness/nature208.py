"""exp208 — PDF APPLY P8 (PDF pages 351-400 = random_walk tail (Malkiel) + stock_investing_individuals + stock_market_genius (Greenblatt)).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, causal):
  A. January effect (Malkiel): Jan entries vs rest — seasonality family ext (exp203 tested Q1-Q4/Dec only)
  B. Weekday / weekend effect (Malkiel): Mon..Fri buckets — never formally tested (tod baked, dow NA)
Closed (documented, no test): index-funds/buy-and-hold vs stock-picking (universe NA + engine is intraday),
retirement/asset-allocation 1926-2017 tables (portfolio NA), intrinsic value/red-herring/AGM/annual-report
research (single-stock fundamental NA), concentrated-portfolio 40%-sector caps (sizing exp109), averaging
down (exp109), "don't sell on small moves" hold-forever (exit geometry exp172/173), Greenblatt spinoffs/
rights-offerings/recaps/merger-securities/restructurings (event-driven single-stock NA-on-index; exp200
vision note), bargain-stock neglect effect (universe NA), P/E valuation bands (fundamental NA).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp208_nature.json")
MIN_N = 30

t0 = time.time()
with open(CSV) as f:
    f.readline()
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
print(f"bars {len(rows)} {rows[0][0][:10]} -> {rows[-1][0][:10]} ({time.time()-t0:.0f}s)", flush=True)

DAYS = {}
for i, r in enumerate(rows):
    DAYS.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAYS)

import datetime
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri"]
BUCKETS = ["jan", "rest"] + [f"dow_{w}" for w in WEEKDAYS]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    dt = datetime.date(int(d[0:4]), int(d[5:7]), int(d[8:10]))
    month = int(d[5:7])
    wd = WEEKDAYS[dt.weekday()]

    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        if j < 20:
            continue
        prev_px = rows[i - 1][4]
        if not (prev_px < ema_prev and px > ema9):
            continue
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        fwd = (rows[i + 12][4] - px) / px * 10000.0
        n_entries += 1
        era = "old" if d < ERA_SPLIT else "new"
        for ck, cond in (("jan", month == 1), ("rest", month != 1), (f"dow_{wd}", True)):
            if cond:
                res[era][ck].append(fwd); both[ck].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 208, "chunk": "PDF p351-400 random_walk-tail + stock_investing_individuals + stock_market_genius",
       "entries": n_entries, "entry": "EMA9 pullback-cross causal j>=20 fwd12 same-day bps",
       "buckets": {}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["buckets"], indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)

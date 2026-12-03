"""exp210 — PDF APPLY P10 FINAL (PDF pages 451-494 = trading_in_the_zone tail + super_trader (Van Tharp) + trade_and_grow_rich + trend_following_covel).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, causal):
  A. rv20_regime (Van Tharp "market type" + exp204 VIX-context proxy): rolling 20-day close-to-close
     realized-vol terciles (prior days only, causal) — low/mid/high vol regime at entry.
Closed (documented, no test — prior evidence):
  - Turtle/Donchian channel-breakout proximity: covered by exp209 pb_depth (near-20d-high = shallow
    flat, near-20d-low = deep flat) + exp201 darvas box-break (±0.0 DEAD).
  - Van Tharp 110-day channel breakout (box family exp201/203), percent-risk/CPR sizing (exp109),
    R-multiple expectancy (methodology = bake bar itself), timid/bold trader rule (sizing exp109).
  - trade_and_grow_rich: trend-direction-only (multi-day trend REJECT exp187), hammer/harami confirm
    (candle family 6x dead), golden-rule holding (exit geometry exp172/173), techno-funda (fundamental NA),
    backtesting discipline (validates our bake bar).
  - Douglas five-truths/zone (psychology = emo-gates baked), Covel portfolio/risk mgmt + tactical macro
    (portfolio NA, table reference), "stay with winners" (trailing exits DEAD exp167/172).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp210_nature.json")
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
day_c = {d: rows[idxs[-1]][4] for d, idxs in DAYS.items()}

BUCKETS = ["rv20_lo", "rv20_mid", "rv20_hi"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

day_rets = []  # daily close-to-close pct returns, one per completed day (causal: prior days only)
rv20_hist = []  # trailing history of rv20 values (causal: prior days only)

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20 or k < 1:
        continue
    rets = list(day_rets[-20:])
    rv20 = statistics.pstdev(rets) if len(rets) >= 20 else None
    if len(rets) >= 20:
        rv20_hist.append(rv20)
        if len(rv20_hist) > 252:
            rv20_hist.pop(0)
    if len(rets) >= 20 and len(rv20_hist) >= 100:
        h_sorted = sorted(rv20_hist)
        r_lo = h_sorted[len(h_sorted) // 3]
        r_hi = h_sorted[(2 * len(h_sorted)) // 3]
    else:
        rv20 = None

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
        if rv20 is not None:
            ck = "rv20_lo" if rv20 <= r_lo else ("rv20_hi" if rv20 >= r_hi else "rv20_mid")
            res[era][ck].append(fwd); both[ck].append(fwd)

    day_rets.append((day_c[d] / day_c[day_keys[k - 1]] - 1.0) * 100.0)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 210, "chunk": "PDF p451-494 FINAL: zone-tail + super_trader + trade_and_grow_rich + covel",
       "entries": n_entries, "entry": "EMA9 pullback-cross causal j>=20 fwd12 same-day bps",
       "buckets": {}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["buckets"], indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)

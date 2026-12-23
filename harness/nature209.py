"""exp209 — PDF APPLY P9 (PDF pages 401-450 = stock_market_genius tail + stock_market_wizard (Minervini flipbook) + subtle_art_intraday start + Van Tharp marble + trading_in_the_zone start).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, causal):
  A. pb_depth (Minervini stage-2 shallow pullback vs deep correction): px vs 20d-high (prior days,
     causal) — shallow <=3% below, mid 3-7%, deep >7% below. Multi-day trend was REJECT (exp187 dd)
     but depth-axis never tested.
  B. vol_dry (Minervini base volume-reduction): bar volume vs running 20-bar mean (prev bars, causal)
     — dry <0.7, norm, hot >=2. Low-volume filter documented-closed (exp204); formal causal closure.
Closed (documented, no test): Greenblatt glossary/index (reference), market-leaders/earnings-growth
(fundamental NA-on-index), P/E cycle timing (fundamental NA), cheat-area scale-in (sizing exp109),
risk-management line-in-the-sand + 70% 1R losers marble expectancy (sizing exp109, dd exp169),
"market of stocks not stock market" (universe NA), wedge-75%-into-supply (VCP/stage family exp206),
gap-fill futures (gap gates baked), iron condor/options (data NA), MIS/broker mechanics (NA),
Mark Douglas zone psychology (emo-gates baked).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp209_nature.json")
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
day_h = {d: max(rows[i][2] for i in idxs) for d, idxs in DAYS.items()}

BUCKETS = ["pb_shallow", "pb_mid", "pb_deep", "vol_dry", "vol_norm", "vol_hot"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

hi20 = []          # rolling 20-day highs (prior days, causal)
vol_sums = []      # running 20-bar volume window (up to prev bar at check time)
run_sum = 0.0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20 or k < 20:
        continue
    hi20.append(day_h[d])
    if len(hi20) > 20:
        hi20.pop(0)
    if len(hi20) < 2:
        continue
    hi_ref = max(hi20[:-1])

    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        vol = rows[i][5]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        mean20_prev = run_sum / len(vol_sums) if vol_sums else None
        vol_sums.append(vol); run_sum += vol
        if len(vol_sums) > 20:
            run_sum -= vol_sums.pop(0)
        if j < 20 or not mean20_prev or mean20_prev <= 0:
            continue
        prev_px = rows[i - 1][4]
        if not (prev_px < ema_prev and px > ema9):
            continue
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        fwd = (rows[i + 12][4] - px) / px * 10000.0
        n_entries += 1
        era = "old" if d < ERA_SPLIT else "new"

        dd_pct = (hi_ref - px) / hi_ref * 100.0
        if dd_pct <= 3.0:
            ck = "pb_shallow"
        elif dd_pct <= 7.0:
            ck = "pb_mid"
        else:
            ck = "pb_deep"
        res[era][ck].append(fwd); both[ck].append(fwd)

        vr = vol / mean20_prev
        if vr < 0.7:
            vk = "vol_dry"
        elif vr >= 2.0:
            vk = "vol_hot"
        else:
            vk = "vol_norm"
        res[era][vk].append(fwd); both[vk].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 209, "chunk": "PDF p401-450 stock_market_genius-tail + stock_market_wizard + subtle_art_start + tharp/zone",
       "entries": n_entries, "entry": "EMA9 pullback-cross causal j>=20 fwd12 same-day bps",
       "buckets": {}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["buckets"], indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)

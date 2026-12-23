"""exp204 — PDF APPLY P4 (PDF pages 151-200 = kaufman book pages ~510-1080).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps):
  A. Kaufman days-of-the-month pattern: DOM 1-5 / 6-24 / 25-31 buckets
  B. Kaufman event-shock aftermath: RUNNING day range (up to entry bar, causal) vs 20-day mean
     day range (expansion >=1.5x / normal) — shock±0.4 rule ka intraday proxy
Closed (documented, no test): intraday first-hour H/L patterns (exp201 ORB dead), afternoon/midday
trigger zones (tod gates baked), VIX-forecast context (IV family closed exp197/197b + VIX data NA),
low-volume filtering (vol gates baked), post-shock sizing (emo/gap mults baked), spreads/arbitrage
(cross-asset data NA), FFT/cycles (noise-family, entry-rule NA), VaR/robustness methodology
(hamare bake-bar ka validation — documented).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp204_nature.json")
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
day_range = {}
for d, idxs in DAYS.items():
    day_range[d] = max(rows[i][2] for i in idxs) - min(rows[i][3] for i in idxs)

BUCKETS = ["dom_1_5", "dom_mid", "dom_25_31",
           "rng_expand", "rng_norm"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    dom = int(d[8:10])
    if k >= 21:
        last20 = [day_range[day_keys[m]] for m in range(k - 20, k)]
        m20 = statistics.mean(last20)
    else:
        m20 = None

    ema9 = rows[idxs[0]][1]
    run_hi = rows[idxs[0]][2]
    run_lo = rows[idxs[0]][3]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        run_hi = max(run_hi, rows[i][2])
        run_lo = min(run_lo, rows[i][3])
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
        dk = "dom_1_5" if dom <= 5 else "dom_25_31" if dom >= 25 else "dom_mid"
        res[era][dk].append(fwd); both[dk].append(fwd)
        if m20 is not None:
            rz = (run_hi - run_lo) / m20 if m20 > 0 else 0.0
            rk = "rng_expand" if rz >= 1.5 else "rng_norm"
            res[era][rk].append(fwd); both[rk].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"_comment": "exp204 PDF-P4 nature: kaufman day-of-month + prev-day range-expansion vs engine entry-moment fwd12 bps, era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)

"""exp203 — PDF APPLY P3 (PDF pages 101-150 = grimes tail + kaufman_systems_methods pages ~13-500).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps):
  A. Kaufman seasonality: month-of-year buckets (Q1..Q4 + Dec year-end)
  B. Kaufman band position (z-score): (px - SMA50_5m) / std50 buckets (z<=-2 / z>=+2 / mid)
Closed (documented, no test): RSI Wilder 70/30-too-close (exp201 RSI extremes sub-threshold),
MA-cross daily systems (dot-map multi-day trend tested-reject), Dow theory (P2-audit robustness-revert),
triangles/P&F/swing-index/price-channel (box/darvas family dead, exp202), volatility targeting
(vol families baked: vol_rising/high_vol gates, IV-crush closed exp197/197b), linear regression/ARIMA
(system-building methods, not entry-moment rules), fixed-fractional/futures learning-capital (exp109 family),
grimes pairs-relationship (cross-asset data NA).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp203_nature.json")
MIN_N = 30
W = 50

t0 = time.time()
with open(CSV) as f:
    f.readline()
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
print(f"bars {len(rows)} {rows[0][0][:10]} -> {rows[-1][0][:10]} ({time.time()-t0:.0f}s)", flush=True)

csum = [0.0] * (len(rows) + 1)
csq = [0.0] * (len(rows) + 1)
for i, r in enumerate(rows):
    csum[i + 1] = csum[i] + r[4]
    csq[i + 1] = csq[i] + r[4] * r[4]

def roll_stats(i):
    a = i - W + 1
    s = csum[i + 1] - csum[a]
    q = csq[i + 1] - csq[a]
    mean = s / W
    var = q / W - mean * mean
    return mean, (var ** 0.5 if var > 0 else 0.0)

DAYS = {}
for i, r in enumerate(rows):
    DAYS.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAYS)

BUCKETS = ["q1", "q2", "q3", "q4", "yearend", "z_lo", "z_hi", "z_mid"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
    ema9 = rows[idxs[0]][1]
    for j, i in enumerate(idxs):
        px = rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        if j < 20 or i < W - 1:
            continue
        prev_px = rows[i - 1][4]
        if not (prev_px < ema_prev and px > ema9):
            continue
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        fwd = (rows[i + 12][4] - px) / px * 10000.0
        n_entries += 1
        era = "old" if d < ERA_SPLIT else "new"
        month = int(d[5:7])
        qk = f"q{(month - 1) // 3 + 1}"
        res[era][qk].append(fwd); both[qk].append(fwd)
        if month == 12:
            res[era]["yearend"].append(fwd); both["yearend"].append(fwd)
        mean, sd = roll_stats(i)
        z = (px - mean) / sd if sd > 0 else 0.0
        zk = "z_lo" if z <= -2.0 else "z_hi" if z >= 2.0 else "z_mid"
        res[era][zk].append(fwd); both[zk].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"_comment": "exp203 PDF-P3 nature: kaufman seasonality + band z-score vs engine entry-moment fwd12 bps, era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)

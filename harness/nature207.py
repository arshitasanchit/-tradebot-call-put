"""exp207 — PDF APPLY P7 (PDF pages 301-350 = pivot_boss rest + price_action_trading_simple + random_walk).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps, causal):
  A. Camarilla L3/H3 reversal zones (pivot_boss core trade): levels from PREV day H/L/C
     (L3 = C - R*1.1/4, H3 = C + R*1.1/4); entry within 10bps of L3 or H3 vs mid
Closed (documented, no test): opening-print breakout (gap gates baked), multiple-pivot hot zones
(confluence = knife-edge family; PDL dead exp202), morning star/harami at support (candle family dead
exp201/206), trail-SL (exit geometry exp172/173), 10%-capital-per-trade (sizing exp109), bear trap
(false_brk sub-threshold exp201), Dogs-of-Dow/CAPM/diversification/risk-parity (portfolio-level NA),
behavioral finance (emo-gates baked).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp207_nature.json")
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
day_l = {d: min(rows[i][3] for i in idxs) for d, idxs in DAYS.items()}
day_c = {d: rows[idxs[-1]][4] for d, idxs in DAYS.items()}

BUCKETS = ["cam_near_L3", "cam_near_H3", "cam_mid"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20 or k < 1:
        continue
    pd_ = day_keys[k - 1]
    R = day_h[pd_] - day_l[pd_]
    C = day_c[pd_]
    L3 = C - R * 1.1 / 4.0
    H3 = C + R * 1.1 / 4.0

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
        if abs(px - L3) / px <= 0.001:
            ck = "cam_near_L3"
        elif abs(px - H3) / px <= 0.001:
            ck = "cam_near_H3"
        else:
            ck = "cam_mid"
        res[era][ck].append(fwd); both[ck].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"_comment": "exp207 PDF-P7 nature: Camarilla L3/H3 reversal zones vs engine entry-moment fwd12 bps (causal), era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)

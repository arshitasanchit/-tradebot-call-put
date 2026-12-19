"""exp202 — PDF APPLY P2 (PDF pages 51-100 = darvas rest + grimes_technical_analysis + market_wizards start).

Testable learnings on engine entry-moment (EMA9 pullback-cross, +12-bar fwd bps):
  A. darvas higher-box momentum: entry price percentile vs rolling same-day range (near-high / mid / near-low)
  B. darvas year-range filter: rolling 252-day (high-low)/low ratio >=2 (expansion) vs <1.5 — day context
  C. grimes overextension: (px - ema9) / ATR14 buckets at entry (extended / normal / against)
  D. grimes S/R zone: entry within 15bps of prior-day high/low (zone) vs mid
Closed (documented, no test): grimes swing-far pullback (P2-audit dd-explode reject), failure-pullback
(crook/sweep baked + exp201 false_brk sub-threshold), partial profits / fixed-fractional / stop-structure
(already-optimal: exp109/172/173), breakout-pay-up (vol_rising baked, exp184 stoprun continuation=0),
market_wizards psychology (emo-gates baked).
"""
import csv, json, os, statistics, time

CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp202_nature.json")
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
day_high = {d: max(rows[i][2] for i in idxs) for d, idxs in DAYS.items()}
day_low = {d: min(rows[i][3] for i in idxs) for d, idxs in DAYS.items()}

BUCKETS = ["pct_near_hi", "pct_mid", "pct_near_lo",
           "yrexp_hi", "yrexp_lo", "yrexp_mid",
           "ext_at", "ext_norm", "ext_against",
           "pdl_zone", "pdl_mid"]
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for k, d in enumerate(day_keys):
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue

    if k >= 252:
        lows = [day_low[day_keys[m]] for m in range(k - 252, k)]
        highs = [day_high[day_keys[m]] for m in range(k - 252, k)]
        yl = min(lows)
        yratio = (max(highs) - yl) / yl if yl > 0 else 0.0
    else:
        yratio = None
    pdh = day_high[day_keys[k - 1]] if k >= 1 else None
    pdl = day_low[day_keys[k - 1]] if k >= 1 else None

    ema9 = rows[idxs[0]][1]
    tr_acc = None
    seen = []
    for j, i in enumerate(idxs):
        o, h, l, px = rows[i][1], rows[i][2], rows[i][3], rows[i][4]
        ema_prev = ema9
        ema9 = ema9 + (2.0 / 9.0) * (px - ema9)
        tr = max(h - l, abs(h - rows[i - 1][4]), abs(l - rows[i - 1][4])) if i > 0 else h - l
        tr_acc = tr if tr_acc is None else tr_acc + (tr - tr_acc) / 14.0
        seen.append(i)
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

        rng_hi = max(rows[x][2] for x in seen)
        rng_lo = min(rows[x][3] for x in seen)
        pct = (px - rng_lo) / (rng_hi - rng_lo) if rng_hi > rng_lo else 0.5
        key = "pct_near_hi" if pct >= 0.7 else "pct_near_lo" if pct <= 0.3 else "pct_mid"
        res[era][key].append(fwd); both[key].append(fwd)

        if yratio is not None:
            yk = "yrexp_hi" if yratio >= 2.0 else "yrexp_lo" if yratio < 1.5 else "yrexp_mid"
            res[era][yk].append(fwd); both[yk].append(fwd)

        ext = (px - ema9) / tr_acc if tr_acc and tr_acc > 0 else 0.0
        ek = "ext_at" if ext >= 1.0 else "ext_against" if ext <= -1.0 else "ext_norm"
        res[era][ek].append(fwd); both[ek].append(fwd)

        if pdh and pdl:
            near = (abs(px - pdh) / px <= 0.0015) or (abs(px - pdl) / px <= 0.0015)
            zk = "pdl_zone" if near else "pdl_mid"
            res[era][zk].append(fwd); both[zk].append(fwd)


def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}


out = {"_comment": "exp202 PDF-P2 nature: darvas/grimes learnings vs engine entry-moment fwd12 bps, era-split 2022",
       "entries_scored": n_entries}
for bk in BUCKETS:
    out[bk] = {"old": pack(res["old"][bk]), "new": pack(res["new"][bk]), "both": pack(both[bk])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_") and k != "entries_scored"}, indent=1))
print(f"entries {n_entries} | done {time.time()-t0:.0f}s -> {OUT}", flush=True)

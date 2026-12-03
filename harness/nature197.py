"""exp197 — IV-CONTEXT NATURE STUDY (DoltHub volatility_history unlock, GammaSquid P1).

Naya data: SPY EOD IV/HV per day (DoltHub post-no-preference/options, no key,
2019+ coverage; 10y bars 2016-12 se hain par IV overlap = 2019-01 -> 2026-12).
Study (sab causal, EOD snapshot of D-1 hi day-D context me use hota hai — no lookahead):
  1. iv_rank (publisher year low/high bounds) bucket -> next-day fade-edge (down-day reversal)
  2. iv_chg1d (crush = big drop) -> next-day behaviour
  3. iv_hv_spread (variance premium) bucket -> next-day fade-edge
Target: humare engine ka bread-and-butter = extreme-move fade (PUT entries).
Metric: down-day ke agle din open->close aur 12-bar EMA9 pullback-cross fade edge (bps),
era-split 2022-01-01, MIN_N=30, both-era bar.
"""
import csv, json, os, statistics, sys, time
CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
IVCSV = os.environ.get("IV_CSV", "/tmp/spy_iv_history.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp197_nature.json")
MIN_N = 30

t0 = time.time()
with open(IVCSV) as f:
    iv_rows = sorted(csv.DictReader(f), key=lambda r: r["date"])
IV = {}
prev = None
for r in iv_rows:
    try:
        iv = float(r["iv_current"]); hv = float(r["hv_current"])
        yh = float(r["iv_year_high"]); yl = float(r["iv_year_low"])
    except (TypeError, ValueError):
        continue
    iv_rank = (iv - yl) / (yh - yl) if yh > yl else 0.0
    IV[r["date"]] = {
        "iv": iv, "hv": hv, "iv_rank": iv_rank,
        "iv_chg": (iv - prev[0]) if prev else None,
        "iv_hv_spread": iv - hv,
    }
    prev = (iv,)
print(f"iv days {len(IV)} {min(IV)} -> {max(IV)}", flush=True)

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


def day_ctx(d, k):
    prev_key = day_keys[k - 1]
    c = IV.get(prev_key)
    if not c or c["iv_chg"] is None:
        return None
    idxs = DAYS[prev_key]
    if len(idxs) < 13:
        return None
    pc = rows[idxs[0]][1]
    prev_close = rows[idxs[-1]][4]
    return {"prev_down": prev_close < pc, "ctx": c}


def fade_edge(d):
    """next-day EMA9 pullback-cross fade edge (bps) — engine ke entry DNA ka proxy."""
    idxs = DAYS[d]
    if len(idxs) < 13:
        return None
    ema = rows[idxs[0]][1]
    entries = []
    for i in idxs:
        px = rows[i][4]
        ema = ema + (2.0 / 9.0) * (px - ema)
        prev_px = rows[i - 1][4] if i > 0 else px
        prev_ema = ema - (2.0 / 9.0) * (px - ema)
        if prev_px < prev_ema and px > ema:
            entries.append(i)
    if not entries:
        return None
    out = []
    for i in entries:
        if i + 12 >= len(rows) or rows[i + 12][0][:10] != d:
            continue
        out.append((rows[i + 12][4] - rows[i][4]) / rows[i][4] * 10000.0)
    if not out:
        return None
    return statistics.mean(out)


res = {}
buckets = {"iv_rank_lo": [], "iv_rank_mid": [], "iv_rank_hi": [],
           "iv_crush": [], "iv_normal": [],
           "spread_lo": [], "spread_hi": []}
for era in ("old", "new"):
    res.setdefault(era, {k: [] for k in buckets})

n_days = 0
for k in range(1, len(day_keys)):
    d = day_keys[k]
    if d not in IV and day_keys[k - 1] not in IV:
        continue
    dc = day_ctx(d, k)
    if not dc:
        continue
    fe = fade_edge(d)
    if fe is None:
        continue
    era = "old" if d < ERA_SPLIT else "new"
    c = dc["ctx"]
    n_days += 1
    key = ("iv_rank_lo" if c["iv_rank"] < 0.33 else
           "iv_rank_mid" if c["iv_rank"] < 0.67 else "iv_rank_hi")
    res[era][key].append(fe)
    buckets[key].append(fe)
    (res[era]["iv_crush"] if c["iv_chg"] <= -0.020 else res[era]["iv_normal"]).append(fe)
    (res[era]["spread_lo"] if c["iv_hv_spread"] < 0 else res[era]["spread_hi"]).append(fe)


def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}


out = {"_comment": "exp197 nature study: IV context (D-1 EOD) vs next-day fade edge (bps), era-split 2022",
       "days_scored": n_days, "iv_coverage": {"from": min(IV), "to": max(IV), "days": len(IV)}}
for k in buckets:
    out[k] = {"old": pack(res["old"][k]), "new": pack(res["new"][k]),
              "both": pack(buckets[k])}
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if not k.startswith("_")}, indent=1))
print(f"done {time.time()-t0:.0f}s -> {OUT}", flush=True)

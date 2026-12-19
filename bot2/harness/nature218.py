"""exp218 — DXY + OIL CONTEXT PROBE (exp187 data-NA buttons unlock).

exp187 dot-map ke 3 data-NA buttons me se 2 ab FRED se unlock (VIX method, exp214):
  DXY/dollar   -> DTWEXBGS broad dollar index (2968 vals, 2015->2026-11-27)
  Commodities  -> DCOILWTICO WTI daily (2975 vals, 2015->2026-12-01)

CAUSAL: sirf PREV trading day ka close (bar-0 rule). Buckets: trailing-252d
percentile terciles + move-spike (DXY |chg|>=1.0%, WTI |chg|>=2.5%).

Pre-registered rule (exp211/214): bridge EXISTS iff koi bucket dono-era same-sign
|mean|>=1.0bps, n>=30. NEW MANDATORY LAYER (exp215/216): bridge mile to pehle
instrument-direction check (PUT/CALL split) — block/boost decide baad me.
Output -> harness/data/exp218_nature.json
"""
import csv, json, os, statistics, time

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(BASE, "data", "exp218_nature.json")
MIN_N = 30

def load_series(fn, spike_th):
    p = os.path.join(BASE, "data", fn)
    out, hist = {}, []
    with open(p) as f:
        f.readline()
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 2 or len(parts[0]) < 8 or not parts[0][:4].isdigit():
                continue
            v = parts[1].strip()
            if not v:
                continue
            v = float(v)
            if hist:
                window = hist[-252:]
                s = sorted(window)
                pct = sum(1 for x in s if x <= v) / len(s)
                out[parts[0]] = {"pct": pct, "spike": abs(v - hist[-1]) >= spike_th}
            hist.append(v)
    return out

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

DXY = load_series("fred_dxy.csv", 1.0)
WTI = load_series("fred_wti.csv", 2.5)

BUCKETS = ("dxy_lo", "dxy_mid", "dxy_hi", "dxy_spike", "oil_lo", "oil_mid", "oil_hi", "oil_spike")
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0

for d in day_keys:
    dx = DXY.get(d)
    oi = WTI.get(d)
    idxs = DAYS[d]
    if len(idxs) < 20:
        continue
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
        if dx is not None:
            b = "dxy_lo" if dx["pct"] <= 1 / 3 else ("dxy_hi" if dx["pct"] >= 2 / 3 else "dxy_mid")
            res[era][b].append(fwd); both[b].append(fwd)
            if dx["spike"]:
                res[era]["dxy_spike"].append(fwd); both["dxy_spike"].append(fwd)
        if oi is not None:
            b = "oil_lo" if oi["pct"] <= 1 / 3 else ("oil_hi" if oi["pct"] >= 2 / 3 else "oil_mid")
            res[era][b].append(fwd); both[b].append(fwd)
            if oi["spike"]:
                res[era]["oil_spike"].append(fwd); both["oil_spike"].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 218, "probe": "DXY+OIL context (exp187 data-NA unlock, prev-day causal)",
       "decision_rule": "bridge iff bucket dono-era same-sign |mean|>=1.0, n>=30; bridge mile to instrument-direction check MANDATORY (exp215/216 layer)",
       "entries": n_entries, "buckets": {}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["buckets"], indent=1))
print(f"entries {n_entries} total {time.time()-t0:.0f}s -> {OUT}", flush=True)

"""exp214 — VIX-CONTEXT PROBE (GAP #2): FRED VIXCLS unlock (data-NA watchlist item).

exp187 dot-map me "VIX-boost" button DATA-NA tha (dd -39.2 proxy-test me, actual VIX
data nahi tha). Ab FRED VIXCLS daily close hai (2016-01-04 -> 2026-12-01, 2778 values,
69 holiday-missing). CAUSAL usage: sirf PREV trading day ka VIX close entry-moment pe
(aaj ka close din khatam hone pe banta hai — bar-0 rule).

Indicators (prev-day VIX close, sab causal):
  vix_pct  = percentile of prev-VIX within trailing 252 trading days (exp210 rv20 style)
  buckets: vix_lo (pct<=33), vix_mid, vix_hi (pct>=67) + vix_spike (prev dVIX >= +3pts)

Pre-registered rule (same as exp211/213): bridge EXISTS iff koi bucket dono-era
mean >= +1.0bps same-sign (ya <= -1.0), n>=30. Warna NO BRIDGE.
Output -> harness/data/exp214_nature.json
"""
import csv, json, os, statistics, time

BASE = os.path.dirname(os.path.abspath(__file__))
CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
VIX_CSV = os.path.join(BASE, "data", "fred_vixcls.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(BASE, "data", "exp214_nature.json")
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

VIX = {}
d_prev_vix = None
with open(VIX_CSV) as f:
    f.readline()
    hist = []
    for line in f:
        p = line.strip().split(",")
        if len(p) < 2 or not p[0][:4].isdigit():
            continue
        d, v = p[0], p[1].strip()
        if not v:
            continue
        v = float(v)
        if hist:
            window = hist[-252:]
            s = sorted(window)
            pct = sum(1 for x in s if x <= v) / len(s)
            VIX[d] = {"pct": pct, "spike": (v - hist[-1]) >= 3.0}
        hist.append(v)

BUCKETS = ("vix_lo", "vix_mid", "vix_hi", "vix_spike")
res = {era: {k: [] for k in BUCKETS} for era in ("old", "new")}
both = {k: [] for k in BUCKETS}
n_entries = 0
n_novix = 0

for k, d in enumerate(day_keys):
    vx = VIX.get(d)
    if vx is None:
        n_novix += 1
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
        if vx is None:
            continue
        era = "old" if d < ERA_SPLIT else "new"
        p = vx["pct"]
        b = "vix_lo" if p <= 1 / 3 else ("vix_hi" if p >= 2 / 3 else "vix_mid")
        res[era][b].append(fwd); both[b].append(fwd)
        if vx["spike"]:
            res[era]["vix_spike"].append(fwd); both["vix_spike"].append(fwd)

def pack(a):
    if len(a) < MIN_N:
        return {"n": len(a), "mean": None, "pos": None}
    return {"n": len(a), "mean": round(statistics.mean(a), 1),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

out = {"exp": 214, "probe": "VIX-CONTEXT PROBE — FRED VIXCLS prev-day close (data-NA unlock)",
       "decision_rule": "bridge EXISTS iff koi bucket dono-era same-sign |mean|>=1.0, n>=30",
       "entries": n_entries, "days_no_vix": n_novix, "buckets": {}}
for ck in BUCKETS:
    out["buckets"][ck] = {"old": pack(res["old"][ck]), "new": pack(res["new"][ck]), "both": pack(both[ck])}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out["buckets"], indent=1))
print(f"entries {n_entries} no-vix-days {n_novix} total {time.time()-t0:.0f}s -> {OUT}", flush=True)

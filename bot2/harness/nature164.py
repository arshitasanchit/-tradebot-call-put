"""exp164 — 10Y CANDLE-NATURE STUDY (reverse cause-effect catalogue).

Sawal (user): chart/candles ki nature ko reverse study karke "blocks" banane
hain jo chart me fit ho. Pehla kadam: har behaviour ka CAUSE-EFFECT table
10y full data pe — trigger ke baad agle 3/6/12 bars me kya hota hai
(probability distribution, binary nahi). Era-split (purane vs 2022+) mandatory
(exp163 lesson: blocks window-specific hote hain).

Behaviours (trigger closed bar i pe, outcome bars i+1..i+N):
  doji        |c-o|/(h-l) < 0.25 (baked doji_body_frac)
  gap_up/dn   open vs prev close > 0.3%
  body_up/dn  body/range > 0.7 (strong conviction candle)
  sweep_hi/dn 12-bar extreme chhua, wapas close andar (baked sweep family)
  round_near  close $-level ke 10c andar (baked round_near)
  compress    range/price < 0.12% (tight, breakout se pehle)
  vol_spike   volume > 2x prior-12 avg
Outcome: ret3/6/12 (bps), %positive, maxUp12/maxDn12. Era split 2022-01-01.
Anti-stuck: in-process (210k bars, no engine), staged json, background.
"""
import os, json, time, statistics
from datetime import datetime

CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
STAGE = "/tmp/nature164_results.json"
ERA_SPLIT = "2022-01-01"

t0 = time.time()
rows = []
with open(CSV10) as f:
    next(f)
    for line in f:
        p = line.strip().split(",")
        rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), int(p[5])))
n = len(rows)
print(f"bars {n} ({rows[0][0][:10]} .. {rows[-1][0][:10]}) load {time.time()-t0:.1f}s", flush=True)

O = [r[1] for r in rows]; H = [r[2] for r in rows]
L = [r[3] for r in rows]; C = [r[4] for r in rows]; V = [r[5] for r in rows]
ERA = [r[0][:10] >= ERA_SPLIT for r in rows]

def trig_doji(i):
    rg = H[i] - L[i]
    return rg > 0 and abs(C[i] - O[i]) / rg < 0.25

def mk_gap(k):
    def f(i):
        return (O[i] > C[i-1] * (1 + k)) if k > 0 else (O[i] < C[i-1] * (1 + k))
    return f

def mk_body(up):
    def f(i):
        rg = H[i] - L[i]
        if rg <= 0:
            return False
        body = (C[i] - O[i]) if up else (O[i] - C[i])
        return body / rg > 0.7
    return f

def mk_sweep(up):
    def f(i):
        lo = max(0, i - 12)
        if up:
            m = max(H[lo:i])
            return i > 12 and H[i] > m and C[i] < m
        m = min(L[lo:i])
        return i > 12 and L[i] < m and C[i] > m
    return f

def trig_round(i):
    return abs(C[i] - round(C[i])) <= 0.10

def trig_compress(i):
    return (H[i] - L[i]) / C[i] < 0.0012

def trig_volspike(i):
    lo = max(1, i - 12)
    return i > 12 and V[i] > 2.0 * (sum(V[lo:i]) / (i - lo))

BEHAV = {
    "doji": trig_doji,
    "gap_up": mk_gap(0.003), "gap_dn": mk_gap(-0.003),
    "body_up": mk_body(True), "body_dn": mk_body(False),
    "sweep_hi": mk_sweep(True), "sweep_dn": mk_sweep(False),
    "round_near": trig_round,
    "compress": trig_compress,
    "vol_spike": trig_volspike,
}

NS = (3, 6, 12)

def outcome(i):
    c0 = C[i]
    r = {f"ret{N}": (C[i+N] - c0) / c0 * 1e4 for N in NS}
    r["up12"] = (max(H[i+1:i+13]) / c0 - 1) * 1e4
    r["dn12"] = (min(L[i+1:i+13]) / c0 - 1) * 1e4
    return r

METRICS = ("ret3", "ret6", "ret12", "up12", "dn12")

def table_for(fn):
    tb = {}
    cnt = [0, 0]
    for i in range(13, n - 12):
        if not fn(i):
            continue
        e = 1 if ERA[i] else 0
        cnt[e] += 1
        o = outcome(i)
        for key, val in o.items():
            for tag, idx in (("ALL", None), ("old", 0), ("new", 1)):
                if idx is not None and e != idx:
                    continue
                k = f"{key}_{tag}"
                tb.setdefault(k, {m: [] for m in METRICS})
                tb[k][key].append(val)
    return cnt, tb

def summarize(tb, keys):
    out = {}
    for k, keys_ in tb.items():
        pass
    return out

results = {}
for name, fn in BEHAV.items():
    cnt, tb = table_for(fn)
    ent = {"n_all": cnt[0] + cnt[1], "n_old": cnt[0], "n_new": cnt[1]}
    for metric in METRICS:
        for tag in ("ALL", "old", "new"):
            arr = tb[f"{metric}_{tag}"][metric]
            if arr:
                ent[f"{metric}_{tag}"] = {
                    "mean_bps": round(statistics.mean(arr), 2),
                    "median_bps": round(statistics.median(arr), 2),
                    "pos_pct": round(100.0 * sum(1 for x in arr if x > 0) / len(arr), 1),
                    "n": len(arr)}
    results[name] = ent
    line = (f"{name:10s} n={ent['n_all']:6d} (old {ent['n_old']:6d} / new {ent['n_new']:6d})  "
            f"ret6 ALL {ent.get('ret6_ALL',{}).get('mean_bps',0):+7.2f}bps "
            f"pos {ent.get('ret6_ALL',{}).get('pos_pct',0):5.1f}%  | "
            f"ret6 OLD {ent.get('ret6_old',{}).get('mean_bps',0):+7.2f}  "
            f"NEW {ent.get('ret6_new',{}).get('mean_bps',0):+7.2f}")
    print(line, flush=True)

json.dump(results, open(STAGE, "w"), indent=1)
print(f"\nSTAGED {STAGE} ({time.time()-t0:.1f}s total)", flush=True)
print("NATURE164 DONE", flush=True)

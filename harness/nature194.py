"""exp194 — EMOTION-BRIDGE Stage A (user order: nature me emotion addon).

Emotion = behavioral state jo OHLCV se causally naapa ja sakta hai.
Gap = aisi states jo existing bakes (gap_dn/vol_spike/doji/breadth) me
NAHI hain. Har state pe NEXT-bar ret6/ret12 (bps), era-split, MIN_N 300.
Causal: sab inputs closed bars tak (i bar khud closed assume, outcome
i+6/i+12 C). 13-bar warmup.
"""
import json, os, statistics, sys, time
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, "harness"))

CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
ERA_SPLIT = "2022-01-01"
STAGE = os.path.join(_REPO, "harness", "data", "exp194_stageA.json")
MIN_N = 300

t0 = time.time()
with open(CSV10) as f:
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
TS = [r[0] for r in rows]
O = [r[1] for r in rows]; H = [r[2] for r in rows]
L = [r[3] for r in rows]; C = [r[4] for r in rows]; V = [r[5] for r in rows]
n = len(rows)
ERA = [r[0][:10] >= ERA_SPLIT for r in rows]
print(f"bars {n} ({TS[0]} .. {TS[-1]})", flush=True)

DAY = {}
for i, r in enumerate(rows):
    DAY.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAY)
day_open_idx = {k: v[0] for k, v in DAY.items()}

def vr(i):
    lo = max(1, i - 12)
    avg = sum(V[lo:i]) / max(1, i - lo)
    return V[i] / avg if avg else 0.0

def streak(i):
    s = 0; up = C[i] > C[i - 1]
    for j in range(i, 12, -1):
        if (C[j] > C[j - 1]) == up:
            s += 1
        else:
            break
    return s, up

def body(i):
    rng = H[i] - L[i]
    return abs(C[i] - O[i]) / rng if rng else 0.0

def prevday_gap(i):
    d = TS[i][:10]
    k = day_keys.index(d)
    if k == 0:
        return 0.0
    pc = C[DAY[day_keys[k - 1]][-1]]
    return (O[day_open_idx[d]] / pc - 1.0) * 100.0

EMO = {}
EMO["PANIC"] = lambda i: vr(i) >= 2.0 and (C[i] - O[i]) < 0 and (O[i] - C[i]) / (H[i] - L[i] + 1e-9) > 0.5
EMO["EUPHORIA"] = lambda i: (lambda s, up: up and s >= 3 and vr(i) >= 1.2)(streak(i)[0], streak(i)[1])
EMO["EXHAUST_UP"] = lambda i: (lambda s, up: up and s >= 3 and vr(i) < 0.8)(streak(i)[0], streak(i)[1])
EMO["EXHAUST_DN"] = lambda i: (lambda s, up: (not up) and s >= 3 and vr(i) < 0.8)(streak(i)[0], streak(i)[1])
EMO["RELIEF"] = lambda i: (lambda s, up: up and s == 1 and (lambda p, pu: (not pu) and p >= 3)(*streak(i - 1)))(streak(i)[0], streak(i)[1])
EMO["CAPITULATION"] = lambda i: (lambda s, up: (not up) and s == 1 and (lambda p, pu: pu and p >= 3)(*streak(i - 1)))(streak(i)[0], streak(i)[1])
EMO["HESITATION_UP"] = lambda i: C[i] > C[i - 6] * 1.001 and body(i) < 0.35
EMO["HESITATION_DN"] = lambda i: C[i] < C[i - 6] * 0.999 and body(i) < 0.35
EMO["FEARGAP"] = lambda i: prevday_gap(i) <= -0.5 and i - day_open_idx[TS[i][:10]] <= 2
EMO["GREEDGAP"] = lambda i: prevday_gap(i) >= 0.5 and i - day_open_idx[TS[i][:10]] <= 2
EMO["BLINK_UP"] = lambda i: vr(i) >= 1.5 and body(i) >= 0.7 and C[i] > O[i]
EMO["BLINK_DN"] = lambda i: vr(i) >= 1.5 and body(i) >= 0.7 and C[i] < O[i]

def outcomes(cond):
    res = {"ALL": [], "old": [], "new": []}
    for i in range(13, n - 13):
        if not cond(i):
            continue
        r6 = (C[i + 6] - C[i]) / C[i] * 1e4
        res["ALL"].append(r6)
        res["new" if ERA[i] else "old"].append(r6)
    return res

def pack(a):
    if not a:
        return {"n": 0, "mean": 0.0, "pos": 0.0}
    return {"n": len(a), "mean": round(statistics.mean(a), 2),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

results = {}
for name, fn in EMO.items():
    p = {k: pack(v) for k, v in outcomes(fn).items()}
    a, o, w = p["ALL"], p["old"], p["new"]
    stable = o["n"] >= 30 and w["n"] >= 30 and o["mean"] > 0 and w["mean"] > 0
    results[name] = {**p, "era_stable_pos": stable}
    print(f"{name:14s} n={a['n']:6d} ALL {a['mean']:+7.2f}bps/{a['pos']:5.1f}%  "
          f"OLD {o['mean']:+7.2f}/{o['pos']:5.1f}%  NEW {w['mean']:+7.2f}/{w['pos']:5.1f}%  "
          f"{'STABLE+' if stable else ''}", flush=True)

json.dump(results, open(STAGE, "w"), indent=1)
print(f"\nStage A done {time.time()-t0:.0f}s -> {STAGE}", flush=True)

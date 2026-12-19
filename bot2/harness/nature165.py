"""exp165 — 2ND-ORDER NATURE STUDY (behaviour combos, 10y full).

exp164 ne 1st-order nature tables diye (gap_dn bounce strongest, vol_spike
era-stable). Ab combos: kya 2 behaviours saath hone par edge strong/stable
hota hai? Ye "ready-to-fit block" candidates ka asli source hai.

Combos:
  same-bar : A[i] AND B[i]
  context  : A[i] AND B[i-1..i-3] me kahin (context condition pehle hui)
Ranking: n>=200, era-stability (dono eras same sign), |ret6| magnitude.
Jo combo existing baked block me NAHI hai aur strong+stable ho -> official
stack gate-scan candidate (scan165).
"""
import os, json, time, itertools, statistics

CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
STAGE = "/tmp/nature165_results.json"
ERA_SPLIT = "2022-01-01"
MIN_N = 200

t0 = time.time()
rows = []
with open(CSV10) as f:
    next(f)
    for line in f:
        p = line.strip().split(",")
        rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), int(p[5])))
n = len(rows)
O = [r[1] for r in rows]; H = [r[2] for r in rows]
L = [r[3] for r in rows]; C = [r[4] for r in rows]; V = [r[5] for r in rows]
ERA = [r[0][:10] >= ERA_SPLIT for r in rows]
print(f"bars {n} load {time.time()-t0:.1f}s", flush=True)

def arr(fn):
    out = [False] * n
    for i in range(13, n - 12):
        out[i] = fn(i)
    return out

def trig_doji(i):
    rg = H[i] - L[i]
    return rg > 0 and abs(C[i] - O[i]) / rg < 0.25

def mk_gap(k):
    def f(i):
        return (O[i] > C[i-1] * (1 + k)) if k > 0 else (O[i] < C[i-1] * (1 + k))
    return f

def mk_sweep(up):
    def f(i):
        lo = max(0, i - 12)
        if up:
            m = max(H[lo:i])
            return H[i] > m and C[i] < m
        m = min(L[lo:i])
        return L[i] < m and C[i] > m
    return f

T = {
    "doji": arr(trig_doji),
    "gap_up": arr(mk_gap(0.003)), "gap_dn": arr(mk_gap(-0.003)),
    "sweep_hi": arr(mk_sweep(True)), "sweep_dn": arr(mk_sweep(False)),
    "round_near": arr(lambda i: abs(C[i] - round(C[i])) <= 0.10),
    "compress": arr(lambda i: (H[i] - L[i]) / C[i] < 0.0012),
    "vol_spike": arr(lambda i: V[i] > 2.0 * (sum(V[max(1, i-12):i]) / max(1, i - max(1, i-12)))),
}
print(f"trigger arrays {time.time()-t0:.1f}s", flush=True)

NAMES = list(T)

def outcomes_for(cond):
    res = {"ALL": [], "old": [], "new": []}
    for i in range(13, n - 12):
        if not cond(i):
            continue
        r6 = (C[i+6] - C[i]) / C[i] * 1e4
        res["ALL"].append(r6)
        res["new" if ERA[i] else "old"].append(r6)
    return res

def pack(res):
    def s(a):
        if not a:
            return {"n": 0, "mean": 0.0, "pos": 0.0}
        return {"n": len(a), "mean": round(statistics.mean(a), 2),
                "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}
    return {k: s(v) for k, v in res.items()}

results = {}
pairs = list(itertools.combinations(NAMES, 2))
print(f"{len(pairs)} pairs x 2 modes", flush=True)
for a, b in pairs:
    for mode in ("same", "ctx"):
        if mode == "same":
            cond = lambda i, a=a, b=b: T[a][i] and T[b][i]
        else:
            def cond(i, a=a, b=b):
                if not T[a][i]:
                    return False
                lo = max(13, i - 3)
                return any(T[b][j] for j in range(lo, i))
        r = outcomes_for(cond)
        p = pack(r)
        if p["ALL"]["n"] < MIN_N:
            continue
        key = f"{a}+{b}({mode})"
        m_all, m_old, m_new = p["ALL"], p["old"], p["new"]
        stable = (m_old["n"] >= 30 and m_new["n"] >= 30 and
                  m_old["mean"] > 0 and m_new["mean"] > 0)
        results[key] = {**p, "era_stable_pos": stable}
        print(f"{key:34s} n={m_all['n']:6d} ALL {m_all['mean']:+7.2f}bps/{m_all['pos']:5.1f}%  "
              f"OLD {m_old['mean']:+7.2f}  NEW {m_new['mean']:+7.2f}  "
              f"{'STABLE+' if stable else ''}", flush=True)

json.dump(results, open(STAGE, "w"), indent=1)
best = sorted(results.items(), key=lambda kv: -kv[1]["ALL"]["mean"])[:8]
print("\n=== TOP 8 by ALL ret6 ===", flush=True)
for k, v in best:
    print(f"{k:34s} ALL {v['ALL']['mean']:+7.2f}/{v['ALL']['pos']:5.1f}% "
          f"OLD {v['old']['mean']:+7.2f} NEW {v['new']['mean']:+7.2f} "
          f"stable={v['era_stable_pos']}", flush=True)
stable_list = [(k, v) for k, v in results.items() if v["era_stable_pos"]]
print(f"\nera-stable positive combos: {len(stable_list)}", flush=True)
print(f"STAGED {STAGE} ({time.time()-t0:.1f}s total)", flush=True)
print("NATURE165 DONE", flush=True)

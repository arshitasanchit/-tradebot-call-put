"""exp195 — PRE-MARKET ILM STUDY (Alpaca keys se unlock, exp111 watchlist).

Naya data: 10y SPY 5m WITH pre-market (09:00 UTC = 4:00 ET start).
Sessions: PRE 09:00-13:55 UTC, RTH 14:00-20:55 UTC (canonical window).
Study (sab causal): PRE session H/L aur uska RTH-open ke saath rishta —
  1. RTH open PRE-range ke andar/bahar kahan khulta hai
  2. PRE-high breakout (first 60 min) -> continuation ya fade
  3. PRE low-of-day bane ka probability (ILM claim: pre-low = support)
Era-split 2022. Outcome ret6/ret12 bps.
"""
import json, os, statistics, sys, time
CSV = os.environ.get("FULL_CSV", "/tmp/spy_10y_full_5m.csv")
ERA_SPLIT = "2022-01-01"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "exp195_stageA.json")

t0 = time.time()
with open(CSV) as f:
    f.readline()
    rows = []
    for line in f:
        p = line.strip().split(",")
        if len(p) >= 6 and p[0][0].isdigit():
            rows.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])))
print(f"bars {len(rows)} {rows[0][0][:10]} -> {rows[-1][0][:10]}", flush=True)

DAYS = {}
for i, r in enumerate(rows):
    DAYS.setdefault(r[0][:10], []).append(i)
day_keys = sorted(DAYS)

def sesh(idxs, lo, hi):
    sel = [i for i in idxs if lo <= int(rows[i][0][11:13]) * 60 + int(rows[i][0][14:16]) < hi]
    if not sel:
        return None
    ph = max(rows[i][2] for i in sel)
    pl = min(rows[i][3] for i in sel)
    return ph, pl, sel[-1]

def pack(a):
    if not a:
        return {"n": 0, "mean": 0.0, "pos": 0.0}
    return {"n": len(a), "mean": round(statistics.mean(a), 2),
            "pos": round(100.0 * sum(1 for x in a if x > 0) / len(a), 1)}

res = {"open_in_pre_range": {"old": [], "new": []},
       "open_above": {"old": [], "new": []},
       "open_below": {"old": [], "new": []},
       "prehigh_break_cont": {"old": [], "new": []},
       "prehigh_break_fade": {"old": [], "new": []},
       "prelow_break_cont": {"old": [], "new": []},
       "prelow_is_day_low": {"old": [], "new": [], "n": 0},
       "pre_range_narrow_ret": {"old": [], "new": []}}

for k in range(1, len(day_keys)):
    d = day_keys[k]
    idxs = DAYS[d]
    pre = sesh(idxs, 9 * 60, 14 * 60)
    rth = [i for i in idxs if int(rows[i][0][11:13]) * 60 + int(rows[i][0][14:16]) >= 14 * 60]
    if not pre or len(rth) < 13:
        continue
    ph, pl, pre_end = pre
    pre_rng = ph - pl
    if pre_rng <= 0:
        continue
    era = "new" if d >= ERA_SPLIT else "old"
    o = rows[rth[0]][1]
    c_open = rows[rth[0]][4]
    day_lo = min(rows[i][3] for i in rth)
    # 1. open position vs pre-range
    if pl <= o <= ph:
        res["open_in_pre_range"][era].append((rows[rth[6]][4] / c_open - 1) * 1e4)
    elif o > ph:
        res["open_above"][era].append((rows[rth[6]][4] / c_open - 1) * 1e4)
    else:
        res["open_below"][era].append((rows[rth[6]][4] / c_open - 1) * 1e4)
    # 2. pre-high breakout in first 12 RTH bars (60 min)
    hit = next((i for i in rth[:12] if rows[i][2] > ph), None)
    if hit is not None and hit + 6 < len(rows):
        r6 = (rows[hit + 6][4] / rows[hit][4] - 1) * 1e4
        res["prehigh_break_cont"][era].append(r6)
        # fade test: wapas pre-high ke neeche close in next 6 bars
        faded = any(rows[j][4] < ph for j in rth[rth.index(hit) + 1:rth.index(hit) + 7])
        if faded:
            res["prehigh_break_fade"][era].append(r6)
    # 3. pre-low break
    hitl = next((i for i in rth[:12] if rows[i][3] < pl), None)
    if hitl is not None and hitl + 6 < len(rows):
        res["prelow_break_cont"][era].append((rows[hitl + 6][4] / rows[hitl][4] - 1) * 1e4)
    # 4. pre-low == day-low probability
    res["prelow_is_day_low"][era].append(1.0 if abs(day_lo - pl) < 1e-9 else 0.0)
    # 5. narrow pre-range (compression) -> RTH move size
    if pre_rng / ph < 0.002:
        res["pre_range_narrow_ret"][era].append(abs(rows[rth[-1]][4] / c_open - 1) * 1e4)

out = {}
for k, v in res.items():
    out[k] = {e: pack(a) for e, a in v.items()}
json.dump(out, open(OUT, "w"), indent=1)
for k, v in out.items():
    o, w = v.get("old", {}), v.get("new", {})
    print(f"{k:22s} OLD n={o.get('n',0):5d} {o.get('mean',0):+8.2f}/{o.get('pos',0):5.1f}%   "
          f"NEW n={w.get('n',0):5d} {w.get('mean',0):+8.2f}/{w.get('pos',0):5.1f}%", flush=True)
print(f"\nStage A done {time.time()-t0:.0f}s -> {OUT}", flush=True)

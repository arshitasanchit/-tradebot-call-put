"""exp167 T-A — NR7/NR4 daily-squeeze breakout scan (book: Zerodha Varsity channel).

Tinka: pichla trading day apne pichle 7 (NR7) / 4 (NR4) dino me sabse
chhota range tha -> agle din us range ka breakout follow karta hai
(buy above prev-day high, sell below prev-day low).
Control: wahi breakout rule non-NR7 days pe -> delta hi edge hai.
Era-split 2022-01-01 mandatory (exp163 lesson).
Anti-stuck: in-process linear scan (no engine), staged json, background.
"""
import os, json, time
from datetime import datetime

CSV10 = os.environ.get("ERA_CSV", "/tmp/spy_10y_5m.csv")
STAGE = "/tmp/nature167_results.json"
ERA_SPLIT = "2022-01-01"

t0 = time.time()
days = {}
order = []
with open(CSV10) as f:
    next(f)
    for line in f:
        p = line.strip().split(",")
        d = p[0][:10]
        if d not in days:
            days[d] = {"O": float(p[1]), "H": float(p[2]), "L": float(p[3]),
                       "C": float(p[4]), "hi": float(p[2]), "lo": float(p[3]),
                       "bars": []}
            order.append(d)
        dd = days[d]
        dd["H"] = max(dd["H"], float(p[2])); dd["hi"] = max(dd["hi"], float(p[2]))
        dd["L"] = min(dd["L"], float(p[3])); dd["lo"] = min(dd["lo"], float(p[3]))
        dd["C"] = float(p[4])
        dd["bars"].append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])))
print(f"days {len(order)} ({order[0]} .. {order[-1]}) load {time.time()-t0:.1f}s", flush=True)

rng = {d: days[d]["hi"] - days[d]["lo"] for d in order}

def is_nr(d, k):
    i = order.index(d)
    if i < k: return False
    prevs = [rng[order[i - j]] for j in range(2, k + 2)]
    return rng[order[i - 1]] < min(prevs)

nr7 = {d: is_nr(d, 7) for d in order}
nr4 = {d: is_nr(d, 4) for d in order}
n7 = sum(1 for d in order if nr7.get(d)); n4 = sum(1 for d in order if nr4.get(d))
print(f"NR7 days {n7}, NR4 days {n4} of {len(order)}", flush=True)

# breakout scan: day d (flag day se agla din) me prev-day high/low cross
def scan(flag, label, max_hold=12, first60=False):
    out = {"NR": [], "CTRL": []}
    for k, d in enumerate(order[:-1]):
        nd = order[k + 1]
        if not flag.get(d, False) and flag is not None: continue
        if len(days[d]["bars"]) < 20: continue
        ph, pl = days[d]["hi"], days[d]["lo"]
        grp = "NR" if flag.get(d, False) else "CTRL"
        if flag is not None and grp == "CTRL" and flag is not None: pass
        bars = days[nd]["bars"]
        if first60 and len(bars) > 12: bars = bars[:12]
        hit = None
        for bi, (ts, o, h, l, c) in enumerate(bars):
            if h > ph and hit is None: hit = ("L", bi, ph)
            if l < pl and hit is None: hit = ("S", bi, pl)
            if hit: break
        if not hit: continue
        side, bi, lvl = hit
        entry = lvl
        j = min(bi + max_hold, len(bars) - 1)
        exit_px = bars[j][4]
        ret = (exit_px - entry) / entry * 10000 * (1 if side == "L" else -1)
        grp = "NR" if flag.get(d, False) else "CTRL"
        out[grp].append({"d": nd, "side": side, "ret": ret,
                         "era": nd >= ERA_SPLIT})
    return out

res = {}
for label, flag, maxh in [("nr7", nr7, 12), ("nr4", nr4, 12)]:
    ctrl_flag = {d: False for d in order}  # CTRL = sab non-flag days pe wahi rule
    r = {"NR": [], "CTRL": []}
    for k, d in enumerate(order[:-1]):
        nd = order[k + 1]
        if len(days[d]["bars"]) < 20: continue
        ph, pl = days[d]["hi"], days[d]["lo"]
        bars = days[nd]["bars"]
        hit = None
        for bi, (ts, o, h, l, c) in enumerate(bars):
            if h > ph: hit = ("L", bi); break
            if l < pl: hit = ("S", bi); break
        if not hit: continue
        side, bi = hit
        j = min(bi + maxh, len(bars) - 1)
        ret = (bars[j][4] - (ph if side == "L" else pl)) / (ph if side == "L" else pl) * 10000 * (1 if side == "L" else -1)
        grp = "NR" if flag.get(d, False) else "CTRL"
        r[grp].append({"ret": ret, "era": nd >= ERA_SPLIT})
    summ = {}
    for g in ("NR", "CTRL"):
        xs = r[g]
        if not xs: continue
        old = [x["ret"] for x in xs if not x["era"]]; new = [x["ret"] for x in xs if x["era"]]
        f = lambda a: (round(sum(a) / len(a), 2), round(100 * sum(1 for v in a if v > 0) / len(a), 1)) if a else None
        summ[g] = {"n": len(xs), "all": f([x["ret"] for x in xs]), "old": f(old), "new": f(new)}
    res[label] = summ
    print(label, summ, flush=True)

json.dump(res, open(STAGE, "w"))
print(f"STAGED {STAGE} ({time.time()-t0:.1f}s)", flush=True)

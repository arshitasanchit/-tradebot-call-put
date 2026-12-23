"""exp242 BARS-FRIEND — bars ke saath chalo (user: "bars ka hath pakad lo, dost bana lo").

exp241f me bars ne kaha: micro mean-reverting (next-bar continuation 49.04%,
big-red ke baad 47.94%). Is experiment me entries SIRF tab jab bars apni
ichchha dikhati hain — reversion context me:

  fA: big-RED bar (body>=0.10%) -> CALL (reversion-friend)
  fB: big-RED -> CALL + big-GREEN -> PUT (full reversion-friend)
  fC: 2 consecutive red bars -> CALL

Same paper-premium model as exp228 (entry 1.0, 8x lev proxy, SL -27% /
TP +9% / time-stop 18 bars & gain<2%). Flat-only sequential entries.
Baseline compare: andha-everything net -0.50 (zero), engine 522t +18,112.26.
"""
import csv
import glob
import json
import os
from concurrent.futures import ProcessPoolExecutor

OUT = "/tmp/exp242"
LEV = 8.0
TP = 0.09
SL = 0.27
TS_BARS = 18
TS_MIN_GAIN = 0.02
BIG_BODY = 0.0010  # 0.10% of price


def load_chunk(path):
    ts, o, c = [], [], []
    with open(path) as f:
        r = csv.reader(f)
        next(r)
        for row in r:
            ts.append(row[0])
            o.append(float(row[1]))
            c.append(float(row[4]))
    return ts, o, c


def entry_ok(o, c, i, variant):
    if i == 0:
        return None
    body = (c[i] - o[i]) / o[i]
    prev_red = (c[i - 1] - o[i - 1]) < 0
    prev_green = (c[i - 1] - o[i - 1]) > 0
    prev_body = abs(c[i - 1] - o[i - 1]) / o[i - 1]
    if variant == "fA":
        if prev_red and prev_body >= BIG_BODY:
            return "call"
        return None
    if variant == "fB":
        if prev_red and prev_body >= BIG_BODY:
            return "call"
        if prev_green and prev_body >= BIG_BODY:
            return "put"
        return None
    if variant == "fC":
        if i >= 2 and prev_red and (c[i - 2] - o[i - 2]) < 0:
            return "call"
        return None
    return None


def sim_friend(ts, o, c, variant):
    trades = []
    i = 1
    n = len(ts)
    while i < n - 1:
        side = entry_ok(o, c, i, variant)
        if side is None:
            i += 1
            continue
        sgn = -1.0 if side == "put" else 1.0
        ref = c[i]
        entry_ts = ts[i]
        exit_j = None
        exit_prem = None
        for j in range(i + 1, min(i + 1 + TS_BARS + 5, n)):
            move = c[j] / ref - 1.0
            prem = max(0.01, 1.0 + sgn * LEV * move)
            bars_held = j - i
            if prem <= 1.0 - SL:
                exit_j, exit_prem = j, prem
                break
            if prem >= 1.0 + TP:
                exit_j, exit_prem = j, prem
                break
            if bars_held >= TS_BARS and prem < 1.0 + TS_MIN_GAIN:
                exit_j, exit_prem = j, prem
                break
        if exit_j is None:
            j = min(i + 1 + TS_BARS, n - 1)
            move = c[j] / ref - 1.0
            exit_prem = max(0.01, 1.0 + sgn * LEV * move)
            exit_j = j
        pnl = (exit_prem - 1.0) * 100.0
        trades.append({
            "entry_ts": entry_ts, "side": side, "pnl": round(pnl, 2),
            "bars": exit_j - i,
        })
        i = exit_j
    return trades


def run_chunk(args):
    path, idx = args
    outp = f"{OUT}/friend_{idx:03d}.json"
    if os.path.exists(outp):
        return outp
    ts, o, c = load_chunk(path)
    res = {v: sim_friend(ts, o, c, v) for v in ("fA", "fB", "fC")}
    with open(outp, "w") as f:
        json.dump(res, f)
    return outp


def main():
    os.makedirs(OUT, exist_ok=True)
    chunks = sorted(glob.glob("/tmp/era163_*.csv"))
    jobs = [(p, i) for i, p in enumerate(chunks)]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for _ in ex.map(run_chunk, jobs):
            pass
    agg = {v: {"n": 0, "net": 0.0, "w": 0, "l": 0, "by_side": {"call": [0, 0.0], "put": [0, 0.0]}} for v in ("fA", "fB", "fC")}
    for f in sorted(glob.glob(f"{OUT}/friend_*.json")):
        res = json.load(open(f))
        for v in ("fA", "fB", "fC"):
            for t in res[v]:
                a = agg[v]
                a["n"] += 1
                a["net"] += t["pnl"]
                if t["pnl"] > 0:
                    a["w"] += 1
                else:
                    a["l"] += 1
                a["by_side"][t["side"]][0] += 1
                a["by_side"][t["side"]][1] += t["pnl"]
    out = {}
    for v in ("fA", "fB", "fC"):
        a = agg[v]
        wr = a["w"] / a["n"] * 100 if a["n"] else 0.0
        out[v] = {
            "n": a["n"], "net": round(a["net"], 2), "win_pct": round(wr, 1),
            "call": {"n": a["by_side"]["call"][0], "net": round(a["by_side"]["call"][1], 2)},
            "put": {"n": a["by_side"]["put"][0], "net": round(a["by_side"]["put"][1], 2)},
        }
        print(f"{v}: n={a['n']} net {a['net']:.2f} win {wr:.1f}% | call {a['by_side']['call'][0]}t {a['by_side']['call'][1]:.2f} | put {a['by_side']['put'][0]}t {a['by_side']['put'][1]:.2f}")
    print(f"baseline ref: andha-everything -0.50 | engine 522t +18,112.26")
    with open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp242_bars_friend.json", "w") as f:
        json.dump({"exp": "exp242_bars_friend", "variants": out,
                   "model": "exp228 premium model (8x lev, SL-27/TP+9/TS18-gain2)", "ref": {"andha": -0.50, "engine_10y": 18112.26}}, f, indent=1)


if __name__ == "__main__":
    main()

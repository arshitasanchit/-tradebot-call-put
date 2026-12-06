#!/usr/bin/env python3
"""exp291 NO-LOW AUDIT (user: exp289/290 seekh ko engine improve karne me use karo).
Seekh: new-low = mild down-continuation, new-high = reversal. Engine trades pe test:
kya put positions ko hold ke dauraan NAYA SESSION LOW milna hi unka paisa hai?
Cells (held trades n=790, side x NH/NL-during-hold). SIGMA-GATE on cells.
"""
import glob, json, math, collections

days = {}
for path in sorted(glob.glob("/tmp/era163_*.csv")):
    for line in open(path).read().splitlines()[1:]:
        p = line.split(",")
        if len(p) < 6: continue
        try: o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
        except ValueError: continue
        d = p[0][:10]; hm = int(p[0][11:13]) * 60 + int(p[0][14:16])
        days.setdefault(d, []).append((hm, o, h, l, c))
for d in days: days[d].sort(key=lambda x: x[0])

trades = []
for path in sorted(glob.glob("/tmp/exp274bsp1/bs0_*.json")):
    trades += json.load(open(path))

def z(v):
    n = len(v)
    if n < 2: return 0, 0
    m = sum(v) / n; sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0)

def era(pr):
    ds = sorted(p[0] for p in pr); mid = ds[len(ds) // 2]
    a = [x for dd, x in pr if dd < mid]; b = [x for dd, x in pr if dd >= mid]
    _, za = z(a); _, zb = z(b)
    return round(za, 2), round(zb, 2)

out = {"cells": {}}
rows = []
for t in trades:
    if not t.get("bars"): continue
    db = days.get(t["ts"])
    if not db: continue
    i = next((k for k, b in enumerate(db) if b[0] == t["tod"]), None)
    if i is None or i == 0: continue
    hold = t["bars"]
    win = db[i:i + hold]
    if not win: continue
    pre = db[:i]
    nh = max(b[2] for b in win) > max(b[2] for b in pre)
    nl = min(b[3] for b in win) < min(b[3] for b in pre)
    rows.append({"ts": t["ts"], "side": t["side"], "pnl": t["pnl"], "tod": t["tod"],
                 "bars": hold, "nh": nh, "nl": nl})
    out.setdefault("rows", []).append(rows[-1])

for side in ("call", "put"):
    for lab, f in (("NL", lambda r: r["nl"]), ("noNL", lambda r: not r["nl"]),
                   ("NH", lambda r: r["nh"]), ("clean", lambda r: not r["nh"] and not r["nl"])):
        v = [(r["ts"], r["pnl"]) for r in rows if r["side"] == side and f(r)]
        if len(v) < 8: continue
        m, zz = z([x for _, x in v]); ez = era(v)
        winp = sum(1 for _, x in v if x > 0) / len(v) * 100
        out["cells"][f"{side}_{lab}"] = {"n": len(v), "sum": round(sum(x for _, x in v), 2),
                                         "avg": round(m, 3), "z": round(zz, 2),
                                         "win_pct": round(winp, 1),
                                         "era_pre_z": ez[0], "era_post_z": ez[1]}
        print(f"{side:5s} {lab:6s} n={len(v):4d} sum={sum(x for _,x in v):9.2f} avg={m:7.3f} z={zz:6.2f} win={winp:.0f}% era({ez[0]}/{ez[1]})")

json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp291_nolow_audit.json", "w"), indent=1)

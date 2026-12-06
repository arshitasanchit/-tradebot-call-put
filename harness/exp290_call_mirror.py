#!/usr/bin/env python3
"""exp290 CALL MIRROR (user: 'jaise put ke liye dekha shuru se, ab call ki jagah dekho').
Mirror of exp289: new session HIGH momentum-continuation CALL. 8 pre-registered arms, 10y 5m, 8x,
theta prorated. Controls: PUT on same triggers (fade-the-high). SIGMA-GATE 2.8 family, era split.
"""
import glob, math, collections, datetime, json

CH = sorted(glob.glob("/tmp/era163_*.csv"))
LEV = 8.0

def is_edt(d):
    y = int(d[:4]); d2 = datetime.date(y, 3, 1); d2 += datetime.timedelta(days=(6 - d2.weekday()) % 7 + 7)
    n1 = datetime.date(y, 11, 1); n1 += datetime.timedelta(days=(6 - n1.weekday()) % 7)
    return datetime.date(y, int(d[5:7]), int(d[8:10])) >= d2 and datetime.date(y, int(d[5:7]), int(d[8:10])) < n1

def et_min(d, hh, mm):
    off = 4 if is_edt(d) else 5
    return (hh * 60 + mm - off * 60) % (24 * 60)

days = collections.defaultdict(list)
for path in CH:
    for line in open(path).read().splitlines()[1:]:
        p = line.split(",")
        if len(p) < 6: continue
        try: o, h, l, c, v = float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])
        except ValueError: continue
        days[p[0][:10]].append((p[0][11:16], o, h, l, c, v))

def z(v):
    n = len(v)
    if n < 2: return 0.0, 0.0
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0.0)

def era(pr):
    ds = sorted(p[0] for p in pr); mid = ds[len(ds) // 2]
    a = [x for dd, x in pr if dd < mid]; b = [x for dd, x in pr if dd >= mid]
    _, za = z(a); _, zb = z(b)
    return round(za, 2), round(zb, 2), round(sum(a), 1), round(sum(b), 1)

def scan(T=0.5, late_only=False, retrigger=False, volc=False, accel=False, side="call"):
    trades = []
    for d, bars in days.items():
        if len(bars) < 30: continue
        o_day = bars[0][1]; c_day = bars[-1][3]
        sess_high = o_day; vavg = 0.0; ntrig = 0
        for i, (hhmm, o, h, l, c, v) in enumerate(bars):
            hh, mm = int(hhmm[:2]), int(hhmm[3:5])
            et = et_min(d, hh, mm)
            if et < 570 or et > 960: continue
            vavg = (vavg * i + v) / (i + 1) if i else v
            new_high = h > sess_high
            sess_high = max(sess_high, h)
            up = (sess_high / o_day - 1) * 100
            if up < T: continue
            if late_only and et < 780: continue
            if volc and v <= 1.5 * vavg: continue
            bar_ret = (c / o - 1) * 100
            if accel and bar_ret < 0.25: continue
            if not (new_high or accel): continue
            if retrigger and ntrig >= 3: continue
            if not retrigger and ntrig >= 1: continue
            mins_left = 960 - et
            th = 1.2 * mins_left / 390.0
            move = (c_day / c - 1) * 100
            pnl = (move if side == "call" else -move) * LEV - th
            trades.append((d, pnl, et))
            ntrig += 1
    return trades

def arm(name, tr):
    if len(tr) < 20:
        print(f"{name:26s} TOO-FEW n={len(tr)}"); return None
    v = [(d, p) for d, p, _ in tr]
    m, zz = z([x for _, x in v]); ez = era(v)
    yrs = collections.Counter()
    for d, x in v: yrs[d[:4]] += x
    pos = sum(1 for y in yrs if yrs[y] > 0)
    print(f"{name:26s} n={len(v):5d} sum={sum(x for _,x in v):9.1f} avg={m:7.3f} z={zz:7.2f} era({ez[0]:6.2f}/{ez[1]:6.2f} sums {ez[2]:9.1f}/{ez[3]:9.1f}) posyr={pos}/{len(yrs)}")
    return {"n": len(v), "sum": round(sum(x for _, x in v), 1), "avg": round(m, 3), "z": round(zz, 2),
            "era_pre_z": ez[0], "era_post_z": ez[1], "pre_sum": ez[2], "post_sum": ez[3],
            "pos_years": f"{pos}/{len(yrs)}"}

out = {"arms": {}}
print("CALL MOMENTUM-CONTINUATION (new-high):")
for nm, kw in (("K1_newhigh+0.5", {}), ("K2_newhigh+1.0", {"T": 1.0}), ("K3_late13ET", {"late_only": True}),
               ("K4_retrigger3", {"retrigger": True}), ("K5_volconf", {"volc": True}),
               ("K6_accel", {"accel": True})):
    r = arm(nm, scan(side="call", **kw))
    if r: out["arms"][nm] = r
print()
print("CONTROLS (PUT on same triggers = fade-the-high):")
for nm, kw in (("P1_newhigh+0.5", {}), ("P2_newhigh+1.0", {"T": 1.0})):
    r = arm(nm, scan(side="put", **kw))
    if r: out["arms"][nm] = r

json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp290_call_mirror.json", "w"), indent=1)

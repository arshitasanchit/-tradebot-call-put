#!/usr/bin/env python3
"""exp289 REVERSE-PSYCHOLOGY PUT (user: 'reverse laychology se put concept try maro').

REVERSAL OF exp285: giri-day put hindsight tha (giri close pe pata hota hai). Ulta: giri SHURU hone pe
intraday momentum-continuation put pakdo - trigger LIVE hai, ex-ante tradeable.
PRE-REGISTERED ARMS (locked before results):
  R1: intraday dd from open <= -0.5% AND current bar = new session low -> PUT at bar close, exit day close
  R2: same, T=-1.0%
  R3: R1 + entry only ET 13:00 ke baad (late-day momentum)
  R4: R1 re-trigger (har new low, max 3/day)
  R5: R1 + volume confirm (bar vol > 1.5x running avg)
  R6: acceleration: bar ret <= -0.25% AND dd <= -0.5%
  Controls: CALL on R1/R2 trigger (bounce capture) - exp283 dead-area-bounce seekh ka intraday test.
Premium: 8x lev, ATM delta 1, theta prorated = 1.2% * minutes_left/390.
SIGMA-GATE: |z|>=2.8 family, era split dono-positive, pos-years.
"""
import glob, math, collections, datetime, json

CH = sorted(glob.glob("/tmp/era163_*.csv"))
LEV = 8.0

def is_edt(d):
    y = int(d[:4])
    d2 = datetime.date(y, 3, 1)
    d2 += datetime.timedelta(days=(6 - d2.weekday()) % 7 + 7)
    n1 = datetime.date(y, 11, 1)
    n1 += datetime.timedelta(days=(6 - n1.weekday()) % 7)
    return datetime.date(y, int(d[5:7]), int(d[8:10])) >= d2 and datetime.date(y, int(d[5:7]), int(d[8:10])) < n1

def utc_to_et_min(d, hh, mm):
    off = 4 if is_edt(d) else 5
    t = hh * 60 + mm - off * 60
    return t % (24 * 60)

days = collections.defaultdict(list)
for path in CH:
    for line in open(path).read().splitlines()[1:]:
        p = line.split(",")
        if len(p) < 6: continue
        try:
            o, h, l, c, v = float(p[1]), float(p[2]), float(p[3]), float(p[4]), float(p[5])
        except ValueError:
            continue
        days[p[0][:10]].append((p[0][11:16], o, h, l, c, v))

def z(v):
    n = len(v)
    if n < 2: return 0.0, 0.0
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0.0)

def era(pr):
    ds = sorted(p[0] for p in pr); mid = ds[len(ds) // 2]
    a = [v for dd, v in pr if dd < mid]; b = [v for dd, v in pr if dd >= mid]
    _, za = z(a); _, zb = z(b)
    return round(za, 2), round(zb, 2), round(sum(a), 1), round(sum(b), 1)

def scan(T=-0.5, late_only=False, retrigger=False, volc=False, accel=False, side="put"):
    trades = []
    for d, bars in days.items():
        if len(bars) < 30: continue
        o_day = bars[0][1]
        c_day = bars[-1][3]
        sess_low = o_day
        vavg = 0.0
        ntrig = 0
        for i, (hhmm, o, h, l, c, v) in enumerate(bars):
            hh, mm = int(hhmm[:2]), int(hhmm[3:5])
            et = utc_to_et_min(d, hh, mm)
            if et < 570 or et > 960: continue
            vavg = (vavg * i + v) / (i + 1) if i else v
            new_low = l < sess_low
            sess_low = min(sess_low, l)
            dd = (sess_low / o_day - 1) * 100
            if dd > T: continue
            if late_only and et < 780: continue
            if volc and v <= 1.5 * vavg: continue
            bar_ret = (c / o - 1) * 100
            if accel and bar_ret > -0.25: continue
            if not (new_low or accel): continue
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
        print(f"{name:26s} TOO-FEW n={len(tr)}")
        return
    v = [(d, p) for d, p, _ in tr]
    m, zz = z([x for _, x in v]); ez = era(v)
    yrs = collections.Counter()
    for d, x in v: yrs[d[:4]] += x
    pos = sum(1 for y in yrs if yrs[y] > 0)
    tod = sum(1 for *_, e in tr if e >= 780) / len(tr)
    print(f"{name:26s} n={len(v):5d} sum={sum(x for _,x in v):9.1f} avg={m:7.3f} z={zz:7.2f} era({ez[0]:6.2f}/{ez[1]:6.2f} sums {ez[2]:9.1f}/{ez[3]:9.1f}) posyr={pos}/{len(yrs)} late%={tod:.2f}")
    return {"n": len(v), "sum": round(sum(x for _, x in v), 1), "avg": round(m, 3), "z": round(zz, 2),
            "era_pre_z": ez[0], "era_post_z": ez[1], "pre_sum": ez[2], "post_sum": ez[3],
            "pos_years": f"{pos}/{len(yrs)}"}

out = {"arms": {}}
print("REVERSE-PSYCH PUT (momentum continuation):")
for nm, kw in (("R1_T-0.5", {}), ("R2_T-1.0", {"T": -1.0}), ("R3_late13ET", {"late_only": True}),
               ("R4_retrigger3", {"retrigger": True}), ("R5_volconf", {"volc": True}),
               ("R6_accel", {"accel": True})):
    r = arm(nm, scan(side="put", **kw))
    if r: out["arms"][nm] = r
print()
print("CONTROLS (CALL on same triggers = bounce):")
for nm, kw in (("C1_T-0.5", {}), ("C2_T-1.0", {"T": -1.0})):
    r = arm(nm, scan(side="call", **kw))
    if r: out["arms"][nm] = r

json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp289_reverse_put.json", "w"), indent=1)

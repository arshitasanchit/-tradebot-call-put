#!/usr/bin/env python3
"""exp288 NIGHT SESSION (user: 'raat bhar trade chalta rahe aur subah first micro-second se gardan pakadlo').

Idea: overnight drift ko hold-gap-risk ke bina pakdo - ES futures overnight session (18:00 ET entry,
09:30 ET exit) jahan STOP REAL HAI (GLOBEX raat me chalta hai, stop execute hota hai, gap-until-open nahi).
PRE-REGISTERED: stops s in {0.5, 1.0, 1.5, 2.0}%, stop-slippage variants 0 / 0.1%, RT cost 0.02%.
Unstopped hold = control. Data: /tmp/es1h.json (Yahoo ES=F 1h, 2024-07-16..2026-12-04, tz America/New_York).
LIMITATION (documented): Covid-type -11.5% gap is 2.4y sample me nahi; stop slippage variant usko proxy karta hai.
"""
import json, math, collections
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
d = json.load(open("/tmp/es1h.json"))
bars = []
for i, t in enumerate(d["ts"]):
    o, h, l, c = d["o"][i], d["h"][i], d["l"][i], d["c"][i]
    if not o or not h or not l or not c:
        continue
    dt = datetime.fromtimestamp(t, tz=timezone.utc).astimezone(ET)
    bars.append((dt, o, h, l, c))
bars.sort(key=lambda x: x[0])

COST = 0.02
def z(v):
    n = len(v)
    if n < 2: return 0.0, 0.0
    m = sum(v) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return m, (m / sd * math.sqrt(n) if sd > 0 else 0.0)

def sessions():
    out = []
    i = 0
    n = len(bars)
    while i < n:
        dt, o, h, l, c = bars[i]
        if dt.hour >= 18:
            sess = [bars[i]]
            j = i + 1
            while j < n:
                dt2 = bars[j][0]
                if dt2.hour >= 10 and dt2.hour < 18:
                    sess.append(bars[j])
                    break
                if dt2.hour >= 18 and dt2.date() != sess[0][0].date():
                    break
                sess.append(bars[j])
                j += 1
            if len(sess) >= 2:
                out.append(sess)
                i = j + 1
            else:
                i += 1
        else:
            i += 1
    return out

SESS = sessions()

def run(name, stop=None, slip=0.0):
    pnl = []
    stops_hit = 0
    for sess in SESS:
        entry = sess[0][1]
        exit_o = None
        hit = False
        for (dt, o, h, l, c) in sess[1:]:
            if stop is not None and l <= entry * (1 - stop / 100):
                pnl.append(-(stop + slip) - COST)
                stops_hit += 1
                hit = True
                break
            if dt.hour >= 10 and dt.hour < 18:
                exit_o = o
                break
        if hit:
            continue
        if exit_o is None:
            continue
        pnl.append((exit_o / entry - 1) * 100 - COST)
    m, zz = z(pnl)
    ds = [sess[0][0].date().isoformat() for sess in SESS][:len(pnl)]
    mid = sorted(ds)[len(ds) // 2]
    a = [v for (dd, _), v in zip([(x, 0) for x in ds], pnl) if dd < mid]
    b = [v for (dd, _), v in zip([(x, 0) for x in ds], pnl) if dd >= mid]
    _, za = z(a); _, zb = z(b)
    cum = 0.0; peak = 0.0; mdd = 0.0
    for x in pnl:
        cum += x; peak = max(peak, cum); mdd = min(mdd, cum - peak)
    yrs = collections.Counter()
    for (dd, _), v in zip([(x, 0) for x in ds], pnl):
        yrs[dd[:4]] += v
    pos = sum(1 for y in yrs if yrs[y] > 0)
    print(f"{name:26s} n={len(pnl):4d} sum={sum(pnl):8.2f}% avg={m:7.4f}% z={zz:6.2f} era({za:5.2f}/{zb:5.2f}) stops={stops_hit:3d} maxDD={mdd:7.2f}% worst={min(pnl):6.2f}% posyr={pos}/{len(yrs)}")
    return {"n": len(pnl), "sum": round(sum(pnl), 2), "avg": round(m, 4), "z": round(zz, 2),
            "era_pre_z": round(za, 2), "era_post_z": round(zb, 2), "stops_hit": stops_hit,
            "maxDD": round(mdd, 2), "worst": round(min(pnl), 2), "pos_years": f"{pos}/{len(yrs)}"}

out = {"meta": {"bars": len(bars), "sessions": len(SESS),
                "first": str(bars[0][0]), "last": str(bars[-1][0])}, "arms": {}}
print("meta:", out["meta"])
out["arms"]["HOLD_unstopped"] = run("HOLD_unstopped", None)
for s in (0.5, 1.0, 1.5, 2.0):
    out["arms"][f"STOP_{s}pct_slip0"] = run(f"STOP_{s}pct_slip0", s, 0.0)
for s in (0.5, 1.0, 1.5):
    out["arms"][f"STOP_{s}pct_slip0.1"] = run(f"STOP_{s}pct_slip0.1", s, 0.1)

json.dump(out, open("/workspace/github__arshitasanchit__-tradebot-call-put/harness/data/exp288_night_session.json", "w"), indent=1)

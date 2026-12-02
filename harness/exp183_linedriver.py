"""exp183 — LINE-DRIVER STUDY (line ka behavior kaun control karta hai).

Line = 5m SPY close-path. Jerkiness = next-bar |return|. Drivers (jo hum naap sakte hain):
  D1 vol_ratio   (participation — kitne log line khinch rahe hain)
  D2 breadth_pos (12-ETF agreement — crowd ek side hai ya bikhra hua)
  D3 body_frac   (candle conviction — line ka push asli hai ya wick-fake)
  D4 range_pct   (current bar ka stretch vs ATR)
  D5 time-of-day (session phase — kaunsi ghadi line jhagadti hai)
Analysis:
  A1: har driver ka quintile -> next-bar avg |ret| (kaun line control karta hai)
  A2: ret-sign autocorrelation (runs) -> line mean-revert karti hai ya trend karti hai
  A3: joint regime (vol_ratio x breadth) -> jerky vs calm line map
Output staged.
"""
import sys, os, json
from collections import defaultdict
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))
from verify84b import bars, naive, fracs_for

rows = []
prev_close = None
prev_vol = []
for i, bar in enumerate(bars):
    ts = naive(bar.timestamp)
    c = bar.close
    ret = (c / prev_close - 1.0) * 100 if prev_close else None
    rng = (bar.high - bar.low) / c * 100 if c else 0
    body = abs(bar.close - bar.open) / (bar.high - bar.low) if bar.high > bar.low else 0.5
    vols = [b.volume for b in bars[max(0, i - 13):i - 1]]
    vr = bar.volume / (sum(vols) / len(vols)) if vols and sum(vols) else None
    pf, nf = fracs_for(bar.timestamp)
    trs = None
    if i >= 14:
        b = bars[i]
        p = bars[i - 1]
        trs = max(b.high - b.low, abs(b.high - p.close), abs(b.low - p.close))
        ptrs = [max(b2.high - b2.low, abs(b2.high - p2.close), abs(b2.low - p2.close))
                for b2, p2 in zip(bars[i - 13:i + 1], bars[i - 14:i])]
        atr = sum(ptrs) / len(ptrs)
    else:
        atr = None
    rows.append(dict(ts=str(ts), ret=ret, rng=rng, body=body, vr=vr, pf=pf,
                     atr_rel=(rng and atr and rng / (atr / c * 100)) or None, tod=ts.hour + ts.minute / 60))
    prev_close = c

# next-bar |ret| as jerkiness target
for i in range(len(rows) - 1):
    r = rows[i]
    r["jerk"] = abs(rows[i + 1]["ret"]) if rows[i + 1]["ret"] is not None else None

def quintile_table(key, filt=None):
    xs = [r for r in rows if r.get(key) is not None and r.get("jerk") is not None and (filt is None or filt(r))]
    xs.sort(key=lambda r: r[key])
    n = len(xs)
    out = []
    for q in range(5):
        seg = xs[q * n // 5:(q + 1) * n // 5]
        if not seg:
            continue
        out.append((round(seg[0][key], 3), round(seg[-1][key], 3), len(seg),
                    round(sum(s["jerk"] for s in seg) / len(seg), 4)))
    return out

print("A1: DRIVER -> next-bar avg |ret%| (quintiles lo..hi, n, jerk)")
for k in ["vr", "pf", "body", "rng"]:
    print(f"  {k}: {quintile_table(k)}")
print("  tod:", [(f"{int(t)}h", n, j) for t, n, j in
      sorted(((t, n, j) for t, n, j in
              [(t, sum(1 for r in rows if r["tod"] // 1 == t and r.get('jerk') is not None),
                round(sum(r["jerk"] for r in rows if r["tod"] // 1 == t and r.get('jerk') is not None) /
                      max(1, sum(1 for r in rows if r["tod"] // 1 == t and r.get('jerk') is not None)), 4))
               for t in range(9, 17)]), key=lambda x: x[0])])

rets = [r["ret"] for r in rows if r["ret"] is not None]
same = sum(1 for a, b in zip(rets, rets[1:]) if (a > 0) == (b > 0) and a != 0 and b != 0)
opp = sum(1 for a, b in zip(rets, rets[1:]) if (a > 0) != (b > 0) and a != 0 and b != 0)
print(f"A2: ret-sign next-bar: SAME {same} vs OPPOSITE {opp} -> reversal-rate {100*opp/max(1,same+opp):.1f}% "
      f"({'MEAN-REVERT line' if opp > same else 'TREND line'})")

joint = defaultdict(list)
for r in rows:
    if r.get("vr") is None or r.get("pf") is None or r.get("jerk") is None:
        continue
    vq = "hot" if r["vr"] >= 1.5 else ("dead" if r["vr"] < 0.6 else "mid")
    bq = "agree" if (r["pf"] or 0.5) >= 0.65 or (r["pf"] or 0.5) <= 0.35 else "mixed"
    joint[(vq, bq)].append(r["jerk"])
print("A3: JOINT regime (vol x breadth) -> avg next-bar |ret%|, n")
for k in sorted(joint):
    v = joint[k]
    print(f"  {k}: n={len(v)} jerk={sum(v)/len(v):.4f}")

json.dump(dict(quintiles={k: quintile_table(k) for k in ["vr", "pf", "body", "rng"]},
               sign=dict(same=same, opp=opp),
               joint={f"{a}|{b}": dict(n=len(v), jerk=round(sum(v) / len(v), 5)) for k, v in joint.items() for a, b in [k]}),
          open("/tmp/exp183_linedriver.json", "w"), indent=1)
print("STAGED /tmp/exp183_linedriver.json", flush=True)
print("EXP183 LINE-DRIVER STUDY DONE", flush=True)

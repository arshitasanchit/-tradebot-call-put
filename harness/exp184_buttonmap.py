"""exp184 — BUTTON-MAP (controllers ke dimaag ka button kya hai).

Microstructure buttons (5m OHLCV se infer):
  BTN-PUSH (market orders): body >= 60% of range + vol_ratio >= 1.2 -> aggression direction
  BTN-WALL (limit absorb):  wick >= 50% of range on one side -> push absorb hua (wall jeeta)
  BTN-STOPRUN (stop cascade): prior bar high/low break + close wapas andar (crook) -> stops trigger hoke fade
  BTN-QUIET: kuch nahi
Measure: har button ke baad next-bar sign (P(up)) + |ret| -> kaun line le jaata hai.
Output staged.
"""
import sys, os, json
from collections import defaultdict
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))
from verify84b import bars, naive

recs = []
prev_close = None
for i, bar in enumerate(bars):
    ts = naive(bar.timestamp)
    c = bar.close
    ret = (c / prev_close - 1.0) * 100 if prev_close else None
    rng = bar.high - bar.low
    body = abs(c - bar.open)
    up_wick = bar.high - max(c, bar.open)
    dn_wick = min(c, bar.open) - bar.low
    vols = [b.volume for b in bars[max(0, i - 13):i - 1]]
    vr = bar.volume / (sum(vols) / len(vols)) if vols and sum(vols) else None
    btn = "QUIET"
    if rng > 0 and vr and vr >= 1.2 and body / rng >= 0.6:
        btn = "PUSH-UP" if c > bar.open else "PUSH-DN"
    elif rng > 0 and max(up_wick, dn_wick) / rng >= 0.5:
        btn = "WALL-DN" if up_wick > dn_wick else "WALL-UP"   # wick side = jahan push fail hua
    if rng > 0 and i >= 1:
        pb = bars[i - 1]
        if c > pb.high:
            btn = "STOPRUN-HI"
        elif c < pb.low:
            btn = "STOPRUN-LO"
    recs.append(dict(ts=str(ts), ret=ret, btn=btn, vr=vr))
    prev_close = c

for i in range(len(recs) - 1):
    recs[i]["next_ret"] = recs[i + 1]["ret"]

stats = defaultdict(lambda: dict(n=0, up=0, jerk=0.0, ret=0.0))
for r in recs:
    if r.get("next_ret") is None:
        continue
    s = stats[r["btn"]]
    s["n"] += 1
    s["jerk"] += abs(r["next_ret"])
    s["ret"] += r["next_ret"]
    if r["next_ret"] > 0:
        s["up"] += 1

out = {}
print("BTN -> next-bar: n, P(up), avg ret%, avg |ret%|")
for k in sorted(stats):
    s = stats[k]
    p_up = 100 * s["up"] / s["n"]
    ar = s["ret"] / s["n"]
    aj = s["jerk"] / s["n"]
    print(f"  {k:12s} n={s['n']:4d} P(up)={p_up:5.1f}% avg_ret={ar:+.4f} jerk={aj:.4f}")
    out[k] = dict(n=s["n"], p_up=round(p_up, 1), avg_ret=round(ar, 4), jerk=round(aj, 4))

json.dump(out, open("/tmp/exp184_buttonmap.json", "w"), indent=1)
print("STAGED /tmp/exp184_buttonmap.json", flush=True)
print("EXP184 BUTTON-MAP DONE", flush=True)

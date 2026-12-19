"""exp267 — TRENDLINE-LIQUIDITY SWEEP → CHoCH → FVG+GOLDEN-ZONE entry → fib-ext target
(manhdainhan gold-chart SMC reel, 9 screenshots — composite standalone test).

Claim (assembled from screenshots): downtrend holds under a descending trendline
(liquidity builds above it); price sweeps the trendline (liquidity grab), then
CHoCH = close beyond last confirmed pivot-high (reversal up); entry on pullback
into FVG ∩ golden zone (0.618 fib of sweep-low → CHoCH-high leg); SL below sweep
low; TP = fib extensions (1.0 leg-high / 1.272 / 1.618). One screenshot: R:R 2.09.

Method (causal, exp259/264/266 house conventions):
- 5m -> m15 bars; confirmed pivots lag K=3 (closed bars only).
- Trendline from last 2 confirmed swing highs (descending) / lows (ascending);
  sweep = wick pierces line, close back inside (liquidity grab, not BoS).
- CHoCH = close beyond last confirmed opposite pivot AFTER the sweep.
- Entry arms (limit, first touch within fill_to=40 m15 bars):
    GZ0618: overlap(bull FVG, fib 0.618 +-0.03 band)   [reel literal]
    OTE:    overlap(bull FVG, fib 0.618-0.786 window)  [wider confluence]
    FVGANY: any bull FVG retrace (no fib) — isolates fib value (exp259 Arm-B)
  FVG = 3-candle gap in impulse leg (bar1.high < bar3.low), nearest below price.
- SL = sweep extreme. TPs (separate arms, SL-first walk, hold 200):
    T10 = CHoCH level (1.0), T1272, T1618 = 1.618 ext.
- Skip if no FVG/fill. Tag side, arm, R, kill. Cap 2/day.
"""
import csv, json, sys, os
from collections import defaultdict
from datetime import datetime

K = 3
FILL_TO = 40
HOLD = 200
MAX_PER_DAY = 2


def load_bars(path):
    bars = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            bars.append((datetime.fromisoformat(row["timestamp"]),
                         float(row["open"]), float(row["high"]),
                         float(row["low"]), float(row["close"]),
                         float(row["volume"])))
    return bars


def to_m15(bars5):
    out = []
    cur = None
    for (ts, o, h, l, c, v) in bars5:
        key = ts.replace(minute=(ts.minute // 15) * 15, second=0)
        if cur is None or cur[0] != key:
            if cur:
                out.append(cur)
            cur = [key, o, h, l, c, v]
        else:
            cur[2] = max(cur[2], h)
            cur[3] = min(cur[3], l)
            cur[4] = c
            cur[5] += v
    if cur:
        out.append(cur)
    return [dict(ts=b[0], o=b[1], h=b[2], l=b[3], c=b[4], v=b[5]) for b in out]


def pivots(bars, k=K):
    highs, lows = [], []
    for i in range(k, len(bars) - k):
        if bars[i]["h"] == max(b["h"] for b in bars[i - k:i + k + 1]):
            highs.append((i, bars[i]["h"]))
        if bars[i]["l"] == min(b["l"] for b in bars[i - k:i + k + 1]):
            lows.append((i, bars[i]["l"]))
    return highs, lows


def fvg_in_leg(bars, lo_i, hi_i):
    gaps = []
    for i in range(max(lo_i, 1), min(hi_i, len(bars) - 1)):
        if bars[i - 1]["h"] < bars[i + 1]["l"]:
            gaps.append((bars[i - 1]["h"], bars[i + 1]["l"]))
    return gaps


def run(path, label):
    bars = to_m15(load_bars(path))
    ph, pl = pivots(bars)
    trades = []
    pi_h = pi_l = 0
    i = K + 2
    day_count = {}
    n = len(bars)
    while i < n - 1:
        b = bars[i]
        while pi_h < len(ph) and ph[pi_h][0] < i - K:
            pi_h += 1
        while pi_l < len(pl) and pl[pi_l][0] < i - K:
            pi_l += 1
        recent_h = ph[max(0, pi_h - 2):pi_h]
        recent_l = pl[max(0, pi_l - 2):pi_l]
        if len(recent_h) >= 2:
            (i1, h1), (i2, h2) = recent_h[-2], recent_h[-1]
            if h2 < h1:
                slope = (h2 - h1) / max(1, i2 - i1)
                line_at = h2 + slope * (i - i2)
                if b["h"] >= line_at and b["c"] < line_at:
                    sweep_i, sweep_lo = i, b["l"]
                    choch_ref = recent_h[-1][1]
                    j = i + 1
                    choch_i = None
                    while j < min(i + 60, n):
                        if bars[j]["c"] > choch_ref:
                            choch_i = j
                            break
                        if bars[j]["l"] < sweep_lo:
                            break
                        j += 1
                    if choch_i:
                        leg_lo, leg_hi = sweep_lo, bars[choch_i]["c"]
                        gaps = fvg_in_leg(bars, sweep_i, choch_i)
                        gaps = [g for g in gaps if g[0] < bars[choch_i]["c"]]
                        day = bars[choch_i]["ts"].date().isoformat()
                        if day_count.get(day, 0) < MAX_PER_DAY and gaps:
                            leg = leg_hi - leg_lo
                            for arm, lo_f, hi_f in [("GZ0618", 0.588, 0.648),
                                                    ("OTE", 0.618, 0.786),
                                                    ("FVGANY", 0.0, 1.0)]:
                                zone = [(g[0], g[1]) for g in gaps
                                        if g[0] <= leg_hi - lo_f * leg and g[1] >= leg_hi - hi_f * leg]
                                if not zone:
                                    continue
                                z_lo = max(g[0] for g in zone)
                                z_hi = min(g[1] for g in zone)
                                entry = z_hi
                                sl = leg_lo
                                if entry - sl <= 0:
                                    continue
                                for tp_name, tp_f in [("T10", 1.0), ("T1272", 1.272), ("T1618", 1.618)]:
                                    tgt = leg_lo + tp_f * leg
                                    filled = False
                                    r, kill = None, "HOLD"
                                    k2 = choch_i + 1
                                    filled_at = None
                                    while k2 < min(choch_i + FILL_TO, n):
                                        if bars[k2]["l"] <= entry:
                                            filled_at = k2
                                            filled = True
                                            break
                                        k2 += 1
                                    if not filled:
                                        continue
                                    for w in bars[filled_at:min(filled_at + HOLD, n)]:
                                        if w["l"] <= sl:
                                            r, kill = -1.0, "SL"
                                            break
                                        if w["h"] >= tgt:
                                            r, kill = (tgt - entry) / (entry - sl), "TP"
                                            break
                                    if r is None:
                                        r = (bars[min(filled_at + HOLD, n - 1)]["c"] - entry) / (entry - sl)
                                    trades.append(dict(day=day, side="L", arm=arm, tp=tp_name,
                                                       r=round(r, 3), kill=kill,
                                                       entry=round(entry, 2), sl=round(sl, 2),
                                                       tgt=round(tgt, 2)))
                            day_count[day] = day_count.get(day, 0) + 1
                    i = (choch_i or j) + 1
                    continue
        i += 1
    out = dict(label=label, n=len(trades))
    if trades:
        rs = [t["r"] for t in trades]
        wins = [r for r in rs if r > 0]
        by_arm = defaultdict(list)
        for t in trades:
            by_arm[(t["arm"], t["tp"])].append(t["r"])
        arms = {f"{a}|{t}": dict(n=len(v), win=round(100 * sum(1 for x in v if x > 0) / len(v), 1),
                                 sum_r=round(sum(v), 1), avg_r=round(sum(v) / len(v), 3))
                for (a, t), v in sorted(by_arm.items())}
        out.update(win=round(100 * len(wins) / len(rs), 1), sum_r=round(sum(rs), 1),
                   avg_r=round(sum(rs) / len(rs), 3), months=len({t["day"][:7] for t in trades}),
                   arms=arms, kills={k: sum(1 for t in trades if t["kill"] == k)
                                     for k in ("SL", "TP", "HOLD")},
                   trades=trades)
        print(f"{label}: n={out['n']} sumR {out['sum_r']:+.1f} months {out['months']} kills {out['kills']}")
        for a, s in arms.items():
            print(f"   {a}: n={s['n']} win {s['win']}% sumR {s['sum_r']:+.1f} avgR {s['avg_r']:+.3f}")
    else:
        print(f"{label}: 0 trades")
    return out


if __name__ == "__main__":
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = os.path.join(REPO, "harness", "data")
    res = {}
    for path, lab in [(os.path.join(D, "spy_60d_5m.csv"), "60d"),
                      (os.path.join(D, "spy_4y_5m.csv"), "4y"),
                      (os.path.join(D, "spy_10y_5m.csv"), "10y")]:
        if os.path.exists(path):
            res[lab] = run(path, lab)
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/exp267_scan.json"
    for lab in res:
        res[lab].pop("trades", None)
    json.dump(res, open(out, "w"), indent=1)
    print("staged", out)

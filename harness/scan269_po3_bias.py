"""exp269 — Po3/AMD CANDLE-ANATOMY -> NEXT-SESSION BIAS audit (trade_with_israt reel
"4H POWER OF 3" + observe-list item #1: daily-candle accumulation/manipulation/distribution).

Claim: ONE higher-TF candle (4H / daily) — accumulation (small body) ->
manipulation (long wick sweep) -> distribution (close at extreme) — changes
market bias for the next session.

Method (causal, house conventions):
- 5m -> daily candles AND 4H blocks (9:30-13:29, 13:30-15:59).
- Anatomy classes (range normalized):
    MANIP_LOW : lower wick >= 40% range, close in top 30% (sweep low -> bull bias)
    MANIP_HIGH: upper wick >= 40% range, close in bottom 30% (bear bias)
    EXPANS_UP : body >= 70% range, c > o (continuation bull)
    EXPANS_DN : body >= 70% range, c < o (continuation bear)
    DOJI-ish  : body <= 20% range (pure accumulation, no wick call)
- Forward: daily -> next day (open->close); 4H -> next 4H block (incl. next-day
  first block). All strictly next-session (no same-candle info).
- Report per class: n, P(fwd up), avg fwd %, premium-translated avg (x8 lev,
  exp257 convention; theta/spread EXCLUDED = conservative in scheme's favor... 
  actually generous to scheme — noted), era split (pre/post 2022), yearly sign.
- Baseline reference: unconditional P(fwd up) + avg fwd %.
"""
import csv, json, sys, os
from collections import defaultdict
from datetime import datetime


def load_bars(path):
    rows = []
    with open(path) as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append((datetime.fromisoformat(row["timestamp"]),
                         float(row["open"]), float(row["high"]),
                         float(row["low"]), float(row["close"]),
                         float(row["volume"])))
    return rows


def day_of(ts):
    return ts.date().isoformat()


def candles(bars, mode):
    if mode == "daily":
        days = defaultdict(list)
        for b in bars:
            days[day_of(b[0])].append(b)
        out = []
        for d in sorted(days):
            bs = days[d]
            out.append(dict(key=d, o=bs[0][1], h=max(x[2] for x in bs),
                            l=min(x[3] for x in bs), c=bs[-1][4]))
        return out
    blocks = defaultdict(list)
    for (ts, o, h, l, c, v) in bars:
        blk = 0 if (ts.hour < 13 or (ts.hour == 13 and ts.minute < 30)) else 1
        blocks[(day_of(ts), blk)].append((ts, o, h, l, c))
    out = []
    for k in sorted(blocks, key=lambda x: (x[0], x[1])):
        bs = blocks[k]
        out.append(dict(key=f"{k[0]}#{k[1]}", day=k[0], blk=k[1],
                        o=bs[0][1], h=max(x[2] for x in bs),
                        l=min(x[3] for x in bs), c=bs[-1][4]))
    return out


def classify(cd):
    rng = cd["h"] - cd["l"]
    if rng <= 0:
        return "ZERO"
    body = abs(cd["c"] - cd["o"]) / rng
    up_wick = (cd["h"] - max(cd["o"], cd["c"])) / rng
    dn_wick = (min(cd["o"], cd["c"]) - cd["l"]) / rng
    close_pos = (cd["c"] - cd["l"]) / rng
    if dn_wick >= 0.40 and close_pos >= 0.70:
        return "MANIP_LOW"
    if up_wick >= 0.40 and close_pos <= 0.30:
        return "MANIP_HIGH"
    if body >= 0.70:
        return "EXPANS_UP" if cd["c"] > cd["o"] else "EXPANS_DN"
    if body <= 0.20:
        return "DOJIISH"
    return "OTHER"


def run(path, label):
    bars = load_bars(path)
    out = {}
    for mode in ("daily", "4h"):
        cds = candles(bars, mode)
        classes = [classify(c) for c in cds]
        fwd = []
        if mode == "daily":
            for i in range(len(cds) - 1):
                nxt = cds[i + 1]
                fwd.append((nxt["c"] / nxt["o"] - 1.0) * 100.0)
        else:
            for i in range(len(cds) - 1):
                nxt = cds[i + 1]
                fwd.append((nxt["c"] / nxt["o"] - 1.0) * 100.0)
        stats = defaultdict(list)
        for cls, f in zip(classes[:-1], fwd):
            if f is not None:
                stats[cls].append(f)
        base = stats.get("OTHER", []) + stats.get("DOJIISH", [])
        all_f = [f for v in stats.values() for f in v]
        res = dict(baseline=dict(n=len(all_f),
                                 p_up=round(100 * sum(1 for x in all_f if x > 0) / len(all_f), 1),
                                 avg=round(sum(all_f) / len(all_f), 4)))
        day_of_candle = [c["day"] if mode == "4h" else c["key"] for c in cds]
        for cls in ("MANIP_LOW", "MANIP_HIGH", "EXPANS_UP", "EXPANS_DN", "DOJIISH"):
            v = stats.get(cls, [])
            if not v:
                continue
            days_cls = [day_of_candle[i] for i, c in enumerate(classes[:-1]) if c == cls]
            pre = [x for x, d in zip(v, days_cls) if d < "2022-01-01"]
            post = [x for x, d in zip(v, days_cls) if d >= "2022-01-01"]
            yr = defaultdict(list)
            for x, d in zip(v, days_cls):
                yr[d[:4]].append(x)
            res[cls] = dict(n=len(v), p_up=round(100 * sum(1 for x in v if x > 0) / len(v), 1),
                            avg_pct=round(sum(v) / len(v), 4),
                            prem_x8_avg_pct=round(sum(v) / len(v) * 8, 4),
                            pre=dict(n=len(pre), sum_pct=round(sum(pre), 2)),
                            post=dict(n=len(post), sum_pct=round(sum(post), 2)),
                            pos_years=f"{sum(1 for y in yr if sum(yr[y]) > 0)}/{len(yr)}")
        out[mode] = res
        print(f"[{label}:{mode}] baseline P_up {res['baseline']['p_up']}% avg {res['baseline']['avg']:+.4f}%")
        for cls in ("MANIP_LOW", "MANIP_HIGH", "EXPANS_UP", "EXPANS_DN", "DOJIISH"):
            if cls in res:
                r = res[cls]
                print(f"   {cls}: n={r['n']} P_up {r['p_up']}% avg {r['avg_pct']:+.4f}% "
                      f"prem_x8 {r['prem_x8_avg_pct']:+.3f}% pre {r['pre']['sum_pct']:+.1f} "
                      f"post {r['post']['sum_pct']:+.1f} yrs {r['pos_years']}")
    return out


if __name__ == "__main__":
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = os.path.join(REPO, "harness", "data")
    res = {}
    for path, lab in [(os.path.join(D, "spy_60d_5m.csv"), "60d"),
                      (os.path.join(D, "spy_10y_5m.csv"), "10y")]:
        if os.path.exists(path):
            res[lab] = run(path, lab)
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/exp269_scan.json"
    json.dump(res, open(out, "w"), indent=1)
    print("staged", out)

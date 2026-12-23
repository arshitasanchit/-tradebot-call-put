"""EXP368 — missing-era intraday premise test (histdata SPX 1-min, 2010-2015).

Jugaad source: histdata.com SPXUSD M1 (FREE, 2010-2015 complete, volume=0).
1-min -> 5m bars (RTH only, 09:30-16:00 ET = 13:30-20:00 UTC on file stamps).

BAKE #56 ka INTRADAY mechanism, pehli baar missing era pe 5m-level:
  P5i: 20-bar new-LOW break vs new-HIGH break -> agle 6 bars (30min) |move|
  Same test REAL SPY 5m (2016-2025) pe era-consistency bridge ke liye.

Usage: python3 harness/exp368_intraday_missing_era.py
Output: harness/data/exp368_intraday_missing_era.json
"""
import csv
import json
import glob
import os
from datetime import datetime, timedelta

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "harness", "data", "exp368_intraday_missing_era.json")


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def load_spx_5m():
    bars = []
    for fp in sorted(glob.glob("/tmp/histdata_test/DAT_ASCII_SPXUSD_M1_20*.csv")):
        for line in open(fp):
            parts = line.strip().split(";")
            if len(parts) < 5:
                continue
            ts = datetime.strptime(parts[0], "%Y%m%d %H%M%S")
            hhmm = parts[0][9:13]
            if not ("09:35" <= hhmm <= "16:00"):
                continue
            bars.append((ts, float(parts[1]), float(parts[2]), float(parts[3]), float(parts[4])))
    bars.sort(key=lambda b: b[0])
    agg = {}
    for ts, o, h, l, c in bars:
        key = ts.replace(minute=(ts.minute // 5) * 5, second=0)
        if key not in agg:
            agg[key] = [o, h, l, c]
        else:
            a = agg[key]
            a[1] = max(a[1], h)
            a[2] = min(a[2], l)
            a[3] = c
    return sorted(agg.items())


def test_break(bars, name):
    lb, hb = [], []
    for i in range(20, len(bars) - 6):
        win = bars[i - 20:i]
        hh = max(b[1][1] for b in win)
        ll = min(b[1][2] for b in win)
        _, h, l, _ = bars[i][1]
        nxt = [b[1] for b in bars[i + 1:i + 7]]
        if not nxt:
            continue
        fut_h = max(x[1] for x in nxt)
        fut_l = min(x[1] for x in nxt)
        base = bars[i][1][3]
        m30 = max(abs(fut_h - base), abs(fut_l - base)) / base
        if l < ll:
            lb.append(m30)
        elif h > hh:
            hb.append(m30)
    return {name + "_low_break": {"n": len(lb), "move30m_med_pct": round(100 * med(lb), 3) if lb else None},
            name + "_high_break": {"n": len(hb), "move30m_med_pct": round(100 * med(hb), 3) if hb else None},
            name + "_ratio": round(med(lb) / med(hb), 2) if lb and hb and med(hb) else None}


def main():
    bars5 = load_spx_5m()
    res = {"spx_5m_bars": len(bars5),
           "range": "%s -> %s" % (bars5[0][0].date(), bars5[-1][0].date())}
    res.update(test_break(bars5, "SPX_2010_2015"))
    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

"""EXP367 — 30-year reality study (user-directed deep research, free-data max).

Reality: free 5m bars 1996-2015 ke liye KOI source nahi (Alpaca 2016+ confirmed;
Kibot/Polygon/Databento paid). Toh 30y test daily-level hai — engine ke DAILY
premises 1996-2026 poore history pe, 4 era-split ke saath:

  E1: 1996-2009 (dot-com + GFC + 1998 LTCM)  — engine ke liye bilkul naya era
  E2: 2010-2015 (ODX era)
  E3: 2016-2025 (5m engine era)
  E4: 2026 partial

Tests:
  P5-B30: BAKE #56 ka premise — 20d low-break vs high-break -> next-day |ret|
  P6-B30: al_hot premise REAL VIX ke saath — VIX trailing percentile -> next-day |ret|
  P4-B30: deep gap-down -> next-day |ret|
  VIX>30 crisis days -> next-day |ret| + direction share

Usage: python3 harness/exp367_30y_reality.py
Output: harness/data/exp367_30y_reality.json
"""
import csv
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "harness", "data", "exp367_30y_reality.json")
ERAS = (("E1_1996-2009", "1996-01-01", "2009-12-31"),
        ("E2_2010-2015", "2010-01-01", "2015-12-31"),
        ("E3_2016-2025", "2016-01-01", "2025-12-31"),
        ("E4_2026-partial", "2026-01-01", "2026-12-31"))


def era_of(d):
    for name, lo, hi in ERAS:
        if lo <= d <= hi:
            return name
    return None


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def main():
    spy = list(csv.DictReader(open("/tmp/spy_daily_30y.csv")))
    vix = {r["Date"]: float(r["Close"]) for r in csv.DictReader(open("/tmp/vix_daily_30y.csv"))}
    dates = [r["Date"] for r in spy]
    o = {r["Date"]: float(r["Open"]) for r in spy}
    h = {r["Date"]: float(r["High"]) for r in spy}
    l = {r["Date"]: float(r["Low"]) for r in spy}
    c = {r["Date"]: float(r["Close"]) for r in spy}

    def next_absret(i):
        if i + 1 >= len(dates):
            return None
        return abs((c[dates[i + 1]] / c[dates[i]]) - 1.0)

    res = {"n_days": len(dates), "eras": {}}

    # P5-B30: 20d break asymmetry (BAKE #56 premise)
    lb, hb = [], []
    for i in range(20, len(dates) - 1):
        d = dates[i]
        win = spy[i - 20:i]
        hh = max(float(r["High"]) for r in win)
        ll = min(float(r["Low"]) for r in win)
        nr = next_absret(i)
        if nr is None:
            continue
        rec = {"era": era_of(d), "absret": nr,
               "dir": 1 if c[dates[i + 1]] > c[d] else 0}
        if l[d] < ll:
            lb.append(rec)
        elif h[d] > hh:
            hb.append(rec)
    for era, _, _ in ERAS:
        el = [r for r in lb if r["era"] == era]
        eh = [r for r in hb if r["era"] == era]
        if not el or not eh:
            continue
        res["eras"].setdefault(era, {})["P5_break"] = {
            "low_break": {"n": len(el), "next_absret_med_pct": round(100 * med([r["absret"] for r in el]), 3)},
            "high_break": {"n": len(eh), "next_absret_med_pct": round(100 * med([r["absret"] for r in eh]), 3)},
            "ratio_low_over_high": round(med([r["absret"] for r in el]) / med([r["absret"] for r in eh]), 2),
            "low_break_continuation": round(sum(r["dir"] for r in el) / len(el), 3),
        }

    # P6-B30: VIX trailing percentile (252d) -> next-day |ret|
    vx = []
    for i in range(len(dates)):
        d = dates[i]
        if d not in vix:
            continue
        vx.append((d, vix[d]))
    p6 = []
    for j in range(252, len(vx)):
        d, v = vx[j]
        past = [x[1] for x in vx[j - 252:j]]
        pct = sum(1 for x in past if x <= v) / 252.0
        idx = dates.index(d) if d in dates else None
        if idx is None or idx + 1 >= len(dates):
            continue
        p6.append({"era": era_of(d), "pct": pct,
                   "absret": next_absret(idx), "dir": 1 if c[dates[idx + 1]] > c[d] else 0})
    for era, _, _ in ERAS:
        sub = [r for r in p6 if r["era"] == era]
        if len(sub) < 100:
            continue
        lo3 = [r for r in sub if r["pct"] < 0.33]
        hi3 = [r for r in sub if r["pct"] >= 0.67]
        res["eras"].setdefault(era, {})["P6_vix"] = {
            "low_vix": {"n": len(lo3), "next_absret_med_pct": round(100 * med([r["absret"] for r in lo3]), 3)},
            "high_vix": {"n": len(hi3), "next_absret_med_pct": round(100 * med([r["absret"] for r in hi3]), 3)},
            "ratio_high_over_low": round(med([r["absret"] for r in hi3]) / med([r["absret"] for r in lo3]), 2),
        }

    # P4-B30: deep gap-down
    gaps = []
    for i in range(1, len(dates) - 1):
        d = dates[i]
        gap = (o[d] / c[dates[i - 1]]) - 1.0
        nr = next_absret(i)
        if gap <= -0.005 and nr is not None:
            gaps.append({"era": era_of(d), "absret": nr})
    for era, _, _ in ERAS:
        e = [g for g in gaps if g["era"] == era]
        if len(e) < 20:
            continue
        res["eras"].setdefault(era, {})["P4_deep_gap_dn"] = {
            "n": len(e), "next_absret_med_pct": round(100 * med([g["absret"] for g in e]), 3)}

    # VIX>30 crisis days
    cr = []
    for i in range(len(dates) - 1):
        d = dates[i]
        if vix.get(d, 0) > 30:
            cr.append({"era": era_of(d), "absret": next_absret(i),
                       "dir": 1 if c[dates[i + 1]] > c[d] else 0})
    for era, _, _ in ERAS:
        e = [r for r in cr if r["era"] == era and r["absret"] is not None]
        if len(e) < 10:
            continue
        res["eras"].setdefault(era, {})["VIX_gt_30"] = {
            "n": len(e), "next_absret_med_pct": round(100 * med([r["absret"] for r in e]), 3),
            "up_share": round(sum(r["dir"] for r in e) / len(e), 3)}

    json.dump(res, open(OUT, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

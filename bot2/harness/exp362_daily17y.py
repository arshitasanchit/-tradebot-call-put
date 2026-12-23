"""EXP362 — 17-year honest daily deep-study (free-data maximum).

2010-2015 5m bars free me available nahi (Alpaca 2016+ confirmed), toh ye
daily-level maximum-accuracy test hai — poora engine backtest NAHI, premise
tests hain (jaise exp361, par gehra + full OHLC ke saath):

  P4 gap_dn: overnight gap buckets -> same-day drift + next-day |ret| (dono eras)
  P5 new-high/new-low asymmetry: 20d break -> agle-din reversal/continuation
  P6 IV regime: iv1 (ODX) trailing-percentile -> next-day |ret| (al_hot deep)
  P7 skew: ATM put_iv - call_iv (2010-15 raw chains) -> next-day |ret|

Accuracy bridge: har test 2016-25 pe bhi chalta hai jahan 5m engine results
hain — daily premise engine-era ke saath consistent ya nahi, turant dikhta hai.

Usage: python3 harness/exp362_daily17y.py
Output: harness/data/exp362_daily17y.json + stdout.
"""
import csv
import json
import gzip
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAILY = "/tmp/spy_daily_yahoo.csv"
FEATS = os.path.join(REPO, "harness", "data", "spy_odx_eod_feats.json.gz")
OUT = os.path.join(REPO, "harness", "data", "exp362_daily17y.json")


def med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def era_of(d):
    return "2010-15" if d < "2016-01-01" else "2016-25"


def main():
    rows = list(csv.DictReader(open(DAILY)))
    dates = [r["Date"] for r in rows]
    idx = {d: i for i, d in enumerate(dates)}
    o = {r["Date"]: float(r["Open"]) for r in rows}
    h = {r["Date"]: float(r["High"]) for r in rows}
    l = {r["Date"]: float(r["Low"]) for r in rows}
    c = {r["Date"]: float(r["Close"]) for r in rows}
    feats = json.load(gzip.open(FEATS, "rt"))

    res = {"n_days": len(rows), "tests": {}}

    # P4: gap_dn
    gaps = []
    for i in range(1, len(rows)):
        d = dates[i]
        if d not in feats:
            continue
        gap = (o[d] / c[dates[i - 1]]) - 1.0
        next_d = dates[i + 1] if i + 1 < len(rows) else None
        gaps.append({
            "date": d, "era": era_of(d), "gap": gap,
            "close_ret": (c[d] / o[d]) - 1.0,
            "next_absret": abs((c[next_d] / c[d]) - 1.0) if next_d else None,
        })
    for name, lo, hi in (("deep_gap_dn", -1.0, -0.005), ("mild_gap_dn", -0.005, -0.002),
                          ("flat", -0.002, 0.002), ("gap_up", 0.002, 1.0)):
        sub = [g for g in gaps if lo <= g["gap"] < hi]
        by_era = {}
        for era in ("2010-15", "2016-25"):
            e = [g for g in sub if g["era"] == era]
            by_era[era] = {
                "n": len(e),
                "same_day_close_ret_med_pct": round(100 * med([g["close_ret"] for g in e]), 3) if e else None,
                "next_day_absret_med_pct": round(100 * med([g["next_absret"] for g in e if g["next_absret"] is not None]), 3) if e else None,
                "same_day_recover_share": round(sum(1 for g in e if g["close_ret"] > 0) / len(e), 3) if e else None,
            }
        res["tests"]["P4_%s" % name] = by_era

    # P5: 20d new-high/new-low break asymmetry
    breaks = {"high": [], "low": []}
    for i in range(20, len(rows) - 1):
        d = dates[i]
        win = rows[i - 20:i]
        if d not in feats:
            continue
        hh = max(float(r["High"]) for r in win)
        ll = min(float(r["Low"]) for r in win)
        next_d = dates[i + 1]
        rec = {"date": d, "era": era_of(d),
               "next_absret": abs((c[next_d] / c[d]) - 1.0),
               "next_dir": 1 if c[next_d] > c[d] else 0}
        if h[d] > hh:
            breaks["high"].append(rec)
        elif l[d] < ll:
            breaks["low"].append(rec)
    for kind, recs in breaks.items():
        by_era = {}
        for era in ("2010-15", "2016-25"):
            e = [r for r in recs if r["era"] == era]
            by_era[era] = {
                "n": len(e),
                "next_absret_med_pct": round(100 * med([r["next_absret"] for r in e]), 3) if e else None,
                "continuation_share": round(sum(r["next_dir"] for r in e) / len(e), 3) if e else None,
            }
        res["tests"]["P5_new_%s_break" % kind] = by_era
    res["tests"]["P5_asymmetry_note"] = (
        "fitrat premise: high-break -> reversal (continuation < 0.5), low-break -> mild continuation (>= 0.5)")

    # P6: iv1 trailing percentile (252d) -> next-day |ret|
    iv_days = sorted(d for d in feats if feats[d].get("iv1") and d in idx)
    p6 = []
    for j, d in enumerate(iv_days):
        if j < 252:
            continue
        past = [feats[x]["iv1"] for x in iv_days[j - 252:j]]
        pct = sum(1 for v in past if v <= feats[d]["iv1"]) / 252.0
        next_d = dates[idx[d] + 1] if idx[d] + 1 < len(rows) else None
        if not next_d:
            continue
        p6.append({"date": d, "era": era_of(d), "pct": pct,
                   "next_absret": abs((c[next_d] / c[d]) - 1.0)})
    for name, lo, hi in (("low_iv", 0.0, 0.33), ("mid_iv", 0.33, 0.67), ("high_iv", 0.67, 1.01)):
        by_era = {}
        for era in ("2010-15", "2016-25"):
            e = [r for r in p6 if lo <= r["pct"] < hi and r["era"] == era]
            by_era[era] = {
                "n": len(e),
                "next_absret_med_pct": round(100 * med([r["next_absret"] for r in e]), 3) if e else None,
            }
        res["tests"]["P6_%s" % name] = by_era

    # P7: skew from 2010-15 raw chains (ATM put_iv - call_iv)
    skew = {}
    raw_dir = "/tmp/odx_x_flat"
    if os.path.isdir(raw_dir):
        import pandas as pd
        for fn in sorted(os.listdir(raw_dir)):
            df = pd.read_csv(os.path.join(raw_dir, fn))
            df.columns = [cl.strip("[] ").strip() for cl in df.columns]
            for cl in ["UNDERLYING_LAST", "DTE", "STRIKE", "C_IV", "P_IV"]:
                df[cl] = pd.to_numeric(df[cl], errors="coerce")
            df = df.dropna(subset=["UNDERLYING_LAST", "STRIKE", "DTE", "C_IV", "P_IV"])
            df = df[df["DTE"] >= 1]
            mind = df.groupby("QUOTE_DATE")["DTE"].transform("min")
            df = df[df["DTE"] == mind].copy()
            df["dist"] = (df["STRIKE"] - df["UNDERLYING_LAST"]).abs()
            amd = df.loc[df.groupby("QUOTE_DATE")["dist"].idxmin()]
            for _, r in amd.iterrows():
                d = str(r["QUOTE_DATE"]).strip()
                skew[d] = round(float(r["P_IV"]) - float(r["C_IV"]), 5)
    p7 = []
    for d, sk in sorted(skew.items()):
        if d not in idx or idx[d] + 1 >= len(rows):
            continue
        next_d = dates[idx[d] + 1]
        p7.append({"date": d, "skew": sk,
                   "next_absret": abs((c[next_d] / c[d]) - 1.0)})
    sk_vals = [r["skew"] for r in p7]
    res["tests"]["P7_skew_2010_15"] = {
        "n": len(p7),
        "skew_med": med(sk_vals),
        "skew_p10": sorted(sk_vals)[len(sk_vals) // 10] if sk_vals else None,
        "skew_p90": sorted(sk_vals)[9 * len(sk_vals) // 10] if sk_vals else None,
        "high_skew_next_absret_med_pct": round(100 * med([r["next_absret"] for r in p7 if r["skew"] >= med(sk_vals)]), 3),
        "low_skew_next_absret_med_pct": round(100 * med([r["next_absret"] for r in p7 if r["skew"] < med(sk_vals)]), 3),
    }

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

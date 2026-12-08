"""exp299 — BOOK#5 KAUFMAN b10 (CH18 Price Distribution p800-832 + CH19 Multi
Time Frames p833-844 + CH20 Advanced Techniques p845-903) testable cells K5-J.

Zero-miss read complete (PDF p812-925). Cells below are the chapter's engine-
testable claims, all CAUSAL (closed daily bars only, window[:-1] style).

Data: daily SPY aggregated from data/spy_10y_5m.csv; VIX close from
data/fred_vixcls.csv (2016-01..2026-12, overlaps full 10y).
Output: harness/data/book5_kaufman/cells_b10_results.json

House rules: scan estimate par kabhi bake nahi; engine-verify mandatory before
any bake; n<10 = NOISE; direction-split; monster-check.
"""
import csv
import gzip
import json
import math
import os
import sys
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "book5_kaufman", "cells_b10_results.json")


def load_daily():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            o, h, l, c = (float(r["open"]), float(r["high"]),
                          float(r["low"]), float(r["close"]))
            v = float(r["volume"])
            if d not in days:
                days[d] = [o, h, l, c, v]
            else:
                b = days[d]
                b[1] = max(b[1], h)
                b[2] = min(b[2], l)
                b[3] = c
                b[4] += v
    dates = sorted(days)
    return dates, [days[d] for d in dates]


def load_vix():
    out = {}
    with open(os.path.join(DATA, "fred_vixcls.csv")) as f:
        for r in csv.DictReader(f):
            try:
                out[r["observation_date"]] = float(r["VIXCLS"])
            except (ValueError, KeyError):
                pass
    return out


def pctile(sorted_vals, q):
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, n - 1)
    fr = pos - lo
    return sorted_vals[lo] * (1 - fr) + sorted_vals[hi] * fr


def ema_series(vals, alpha):
    out = []
    e = vals[0]
    for v in vals:
        e = e + alpha * (v - e)
        out.append(e)
    return out


def rsi_wilder(vals, n):
    out = [None] * len(vals)
    if len(vals) < n + 1:
        return out
    gains = losses = 0.0
    for i in range(1, n + 1):
        ch = vals[i] - vals[i - 1]
        gains += max(ch, 0.0)
        losses += max(-ch, 0.0)
    ag, al = gains / n, losses / n
    for i in range(n, len(vals)):
        if i > n:
            ch = vals[i] - vals[i - 1]
            ag = (ag * (n - 1) + max(ch, 0.0)) / n
            al = (al * (n - 1) + max(-ch, 0.0)) / n
        rs = 100.0 * ag / al if al > 1e-12 else 100.0
        out[i] = 100.0 - 100.0 / (1.0 + rs)
    return out


def stats(idxs, dates, closes, fwd):
    """fwd returns in bps for given day-index list."""
    n = len(dates)
    out = []
    for i in idxs:
        for k in fwd:
            j = i + k
            if j < n:
                out.append((closes[j] / closes[i] - 1.0) * 10000.0)
    if not out:
        return {"n": 0}
    out_s = sorted(out)
    mean = sum(out) / len(out)
    var = sum((x - mean) ** 2 for x in out) / len(out)
    return {"n": len(out), "mean_bps": round(mean, 1),
            "win%": round(100.0 * sum(1 for x in out if x > 0) / len(out), 1),
            "sd_bps": round(math.sqrt(var), 1)}


def main():
    dates, bars = load_daily()
    vix = load_vix()
    O = [b[0] for b in bars]
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    C = [b[3] for b in bars]
    V = [b[4] for b in bars]
    n = len(dates)
    vix_arr = [vix.get(d) for d in dates]

    tr = []
    for i in range(n):
        if i == 0:
            tr.append(H[i] - L[i])
        else:
            tr.append(max(H[i] - L[i], abs(H[i] - C[i - 1]),
                          abs(L[i] - C[i - 1])))
    atr20 = [None] * n
    for i in range(20, n):
        atr20[i] = sum(tr[i - 20:i]) / 20.0
    rets = [0.0] + [C[i] / C[i - 1] - 1.0 for i in range(1, n)]
    ret_abs = [abs(r) for r in rets]

    baseline = {}
    for k in (1, 5, 20, 60):
        s = stats(list(range(n)), dates, C, (k,))
        s["n"] = s["n"] - 0 if s["n"] else 0
        baseline["fwd%d" % k] = s

    cells = {}

    # ---- K5-J1: distribution cluster breakout (CH18 p831-832) ----
    # 60d center cluster 86% (7%/93% tails); close outside = breakout.
    up_i, dn_i, in_i = [], [], []
    W = 60
    for i in range(W, n - 20):
        w = sorted(C[i - W:i])
        up, lo = pctile(w, 0.93), pctile(w, 0.07)
        if C[i] > up:
            up_i.append(i)
        elif C[i] < lo:
            dn_i.append(i)
        else:
            in_i.append(i)
    cells["K5-J1"] = {
        "claim": "Kaufman p831-832: move out of 60d price-distribution center "
                 "cluster (86%) = valid breakout signal ahead of the crowd",
        "test": "daily SPY 10y: close > p93/p < p07 of past-60d closes -> "
                "fwd5/fwd20 vs inside-cluster baseline",
        "result": {
            "break_up": {("fwd%d" % k): stats(up_i, dates, C, (k,)) for k in (5, 20)},
            "break_dn": {("fwd%d" % k): stats(dn_i, dates, C, (k,)) for k in (5, 20)},
            "inside": {("fwd%d" % k): stats(in_i, dates, C, (k,)) for k in (5, 20)},
        },
    }

    # ---- K5-J2: Chande/Kroll forecasted volatility zones (CH18 p811-812) ----
    # A = 10d MA of |dC|; H2 = C+2A, L2 = C-2A. Cross above H2 / below L2.
    A10 = []
    for i in range(n):
        if i < 10:
            A10.append(None)
        else:
            A10.append(sum(ret_abs[i - 10 + 1:i + 1]) * C[i - 1] / 10.0)
    j2_up, j2_dn = [], []
    for i in range(11, n - 20):
        if A10[i] is None or A10[i] <= 0:
            continue
        if C[i] > C[i - 1] + 2 * A10[i - 1] * 1.0 and C[i - 1] <= C[i - 2] + 2 * (A10[i - 2] or 0):
            j2_up.append(i)
        if C[i] < C[i - 1] - 2 * A10[i - 1] * 1.0 and C[i - 1] >= C[i - 2] - 2 * (A10[i - 2] or 0):
            j2_dn.append(i)
    cells["K5-J2"] = {
        "claim": "Kaufman p811-812 Chande/Kroll zones: break of 2x-avg-change "
                 "forecast band (H2=C+2A) = momentum continuation entry",
        "test": "daily SPY 10y: first close beyond C[-1]+-2*A10 -> fwd5/fwd20",
        "result": {
            "cross_up": {("fwd%d" % k): stats(j2_up, dates, C, (k,)) for k in (5, 20)},
            "cross_dn": {("fwd%d" % k): stats(j2_dn, dates, C, (k,)) for k in (5, 20)},
        },
    }

    # ---- K5-J3: kurtosis-skew strategy (CH18 p819-821) ----
    KW = 60
    kurt, skew = [None] * n, [None] * n
    for i in range(KW, n):
        w = rets[i - KW + 1:i + 1]
        m = sum(w) / KW
        m2 = sum((x - m) ** 2 for x in w) / KW
        m3 = sum((x - m) ** 3 for x in w) / KW
        m4 = sum((x - m) ** 4 for x in w) / KW
        if m2 > 1e-18:
            skew[i] = m3 / m2 ** 1.5
            kurt[i] = m4 / (m2 * m2) - 3.0
    vol20 = [None] * n
    for i in range(20, n):
        vol20[i] = math.sqrt(sum(r * r for r in rets[i - 19:i + 1]) / 20.0)
    med_vol = sorted(v for v in vol20[100:n] if v is not None)
    med_vol = pctile(med_vol, 0.5)
    trend_i, mr_i = [], []
    for i in range(KW + 1, n - 20):
        if None in (kurt[i], kurt[i - 1], skew[i], vol20[i]):
            continue
        if kurt[i - 1] >= 0 and kurt[i] < 0 and skew[i] > 0 and vol20[i] > med_vol:
            trend_i.append(i)
        if skew[i] < 0 and vol20[i] > med_vol and kurt[i - 1] <= 0 and kurt[i] > 0:
            mr_i.append(i)
    cells["K5-J3"] = {
        "claim": "Kaufman p819-821 kurtosis-skew: excess-kurtosis cross below 0 "
                 "+ skew>0 + vol>min = trend long; kurt cross above 0 + skew<0 "
                 "= MR fade long",
        "test": "daily SPY 10y, 60d rolling moments, ATR-vol>median filter -> "
                "fwd5/fwd20 of rule-longs",
        "result": {
            "trend_long": {("fwd%d" % k): stats(trend_i, dates, C, (k,)) for k in (5, 20)},
            "mr_long": {("fwd%d" % k): stats(mr_i, dates, C, (k,)) for k in (5, 20)},
        },
    }

    # ---- K5-J4: McNicholl moving-skewness spikes (CH18 p816-817) ----
    s1 = ema_series(C, 0.1)
    s2 = ema_series(s1, 0.1)
    msk = [0.0] * n
    for i in range(1, n):
        if s2[i - 1] > 0:
            msk[i] = (s2[i] / s2[i - 1] - 1.0) * 100.0
    dms = [0.0] + [msk[i] - msk[i - 1] for i in range(1, n)]
    dms_abs_sorted = sorted(abs(x) for x in dms[100:n])
    th = pctile(dms_abs_sorted, 0.95)
    spk_up, spk_dn = [], []
    for i in range(101, n - 20):
        if dms[i] > th:
            spk_up.append(i)
        elif dms[i] < -th:
            spk_dn.append(i)
    cells["K5-J4"] = {
        "claim": "Kaufman p816-817 McNicholl moving skewness: spikes in "
                 "double-smoothed close skew = trend-change markers",
        "test": "daily SPY 10y: |d(moving-skew)| > 95th pctile -> fwd5/fwd20 "
                "after up-spike vs down-spike",
        "result": {
            "spike_up": {("fwd%d" % k): stats(spk_up, dates, C, (k,)) for k in (5, 20)},
            "spike_dn": {("fwd%d" % k): stats(spk_dn, dates, C, (k,)) for k in (5, 20)},
            "threshold": round(th, 4),
        },
    }

    # ---- K5-J5: lagged non-overlapping relative vol (CH20 p855) ----
    # short vol n=10 vs long vol m=30 lagged to end before short window.
    rv = [None] * n
    for i in range(40, n):
        sv = math.sqrt(sum(r * r for r in rets[i - 9:i + 1]) / 10.0)
        lv = math.sqrt(sum(r * r for r in rets[i - 39:i - 9]) / 30.0)
        rv[i] = sv - lv
    rv_s = sorted(v for v in rv[100:n] if v is not None)
    t1, t2 = pctile(rv_s, 0.33), pctile(rv_s, 0.67)
    rv_hi, rv_lo = [], []
    for i in range(101, n - 20):
        if rv[i] is None:
            continue
        if rv[i] >= t2:
            rv_hi.append(i)
        elif rv[i] <= t1:
            rv_lo.append(i)
    def ntr(idxs):
        out = []
        for i in idxs:
            if i + 1 < n:
                out.append(tr[i + 1] / C[i] * 10000.0)
        if not out:
            return {"n": 0}
        return {"n": len(out),
                "mean_bps": round(sum(out) / len(out), 1)}
    all_ntr = ntr(list(range(101, n)))
    cells["K5-J5"] = {
        "claim": "Kaufman p855: lagged non-overlapping RV (short vol - long "
                 "lagged vol) catches vol expansion the overlapping version misses",
        "test": "daily SPY 10y: RV top-tercile vs bottom -> next-day true-range "
                "bps (vol expansion predictor)",
        "result": {
            "rv_high_nextr": ntr(rv_hi), "rv_low_nextr": ntr(rv_lo),
            "all_nextr": all_ntr,
        },
    }

    # ---- K5-J6: Brower Table 20.1 range predictors (CH20 p857) ----
    tr3 = [None] * n
    for i in range(3, n):
        tr3[i] = (tr[i] + tr[i - 1] + tr[i - 2]) / 3.0
    tr3_s = sorted(v for v in tr3[100:n] if v is not None)
    tr3_hi = pctile(tr3_s, 0.8)
    b9_i = [i for i in range(101, n) if tr3[i] is not None and tr3[i] > tr3_hi]
    rsi3 = rsi_wilder(C, 3)
    b10_i = [i for i in range(101, n) if rsi3[i] is not None and rsi3[i] < 40]
    dow_next = defaultdict(list)
    for i in range(101, n):
        dt = datetime.strptime(dates[i], "%Y-%m-%d")
        nxt = datetime.strptime(dates[i + 1], "%Y-%m-%d") if i + 1 < n else None
        if nxt is None:
            continue
        if (nxt - dt).days <= 4:
            dow_next[dt.strftime("%a")].append(tr[i + 1] / C[i] * 10000.0)
    dow_stats = {k: {"n": len(v), "mean_bps": round(sum(v) / len(v), 1)}
                 for k, v in sorted(dow_next.items())}
    cells["K5-J6"] = {
        "claim": "Kaufman p857 Brower Table 20.1 (S&P): 3d-avg-TR high -> "
                 "higher next-day range (rule 9); RSI3<40 -> higher vol "
                 "(rule 10); Monday lowest range, Tue/Fri highest (rule 8)",
        "test": "daily SPY 10y: next-day TR bps conditional on TR3>p80 / "
                "RSI3<40 / day-of-week",
        "result": {
            "tr3_high_nextr": ntr(b9_i), "rsi3_lt40_nextr": ntr(b10_i),
            "day_of_week_nextr": dow_stats, "all_nextr": all_ntr,
        },
    }

    # ---- K5-J7: Connors VIX RSI2 (CH20 p859) ----
    vix_rsi2 = rsi_wilder(vix_arr, 2)
    ma200 = [None] * n
    for i in range(200, n):
        ma200[i] = sum(C[i - 199:i + 1]) / 200.0
    j7_i, j7_trades = [], []
    pos = None
    for i in range(210, n):
        vr, ma = vix_rsi2[i], ma200[i]
        if pos is not None:
            if vr is not None and vr < 65:
                j7_trades.append((C[i] / pos - 1.0) * 10000.0)
                pos = None
        if pos is None and vr is not None and vr > 90 and ma is not None and C[i] > ma:
            pos = C[i]
            j7_i.append(i)
    if pos is not None:
        j7_trades.append((C[n - 1] / pos - 1.0) * 10000.0)
    j7_stats = ({"n": len(j7_trades),
                 "mean_bps": round(sum(j7_trades) / len(j7_trades), 1),
                 "win%": round(100.0 * sum(1 for x in j7_trades if x > 0) / len(j7_trades), 1)}
                if j7_trades else {"n": 0})
    j7b_i = [i for i in range(210, n - 5)
             if vix_arr[i] is not None and vix_arr[i] > max(x for x in vix_arr[i - 10:i] if x is not None)]
    cells["K5-J7"] = {
        "claim": "Kaufman p859 Connors: VIX 2d-RSI>90 + SPY>200d MA -> buy, "
                 "exit VIX RSI2<65; VIX mean-reverts, S&P rallies on VIX spike fade",
        "test": "daily SPY 10y + VIXCLS: rule trades (bps) + raw VIX 10d-high "
                "next-5d SPY fwd",
        "result": {
            "connors_rsi2_trades": j7_stats,
            "vix_10dhigh_fwd5": stats(j7b_i, dates, C, (5,)),
        },
    }

    # ---- K5-J8: noise continuation base rate (CH20 p868) ----
    def er10(i):
        if i < 10:
            return None
        net = abs(C[i] - C[i - 10])
        pth = sum(abs(C[j] - C[j - 1]) for j in range(i - 9, i + 1))
        return net / pth if pth > 0 else 0.0
    er_s = sorted(x for x in (er10(i) for i in range(100, n)) if x is not None)
    e1, e2 = pctile(er_s, 0.33), pctile(er_s, 0.67)
    cont = {"all": [0, 0], "er_hi": [0, 0], "er_lo": [0, 0], "run2": [0, 0]}
    for i in range(101, n - 1):
        d0 = rets[i] > 0
        d1 = rets[i + 1] > 0
        cont["all"][0] += 1
        cont["all"][1] += 1 if d0 == d1 else 0
        e = er10(i)
        if e is not None:
            if e >= e2:
                cont["er_hi"][0] += 1
                cont["er_hi"][1] += 1 if d0 == d1 else 0
            elif e <= e1:
                cont["er_lo"][0] += 1
                cont["er_lo"][1] += 1 if d0 == d1 else 0
        if (rets[i - 1] > 0) == d0:
            cont["run2"][0] += 1
            cont["run2"][1] += 1 if d1 == d0 else 0
    cont_out = {k: {"n": v[0], "cont%": round(100.0 * v[1] / v[0], 1)}
                for k, v in cont.items()}
    cells["K5-J8"] = {
        "claim": "Kaufman p868 noise: ~50% of moves reverse next day; equity "
                 "index = highest-noise class so trend signals fire late",
        "test": "daily SPY 10y: P(next-day same direction), split by 10d "
                "efficiency-ratio tercile and 2-day runs",
        "result": cont_out,
    }

    # ---- K5-J9: Elder triple-screen analog (CH19 p835-838) ----
    # Screen1: 65d EMA rising (quarterly smoothing); Screen2: 2d-EMA Force
    # Index pullback; entry at pullback close.
    e65 = ema_series(C, 2.0 / 66.0)
    fi = [0.0] * n
    for i in range(1, n):
        fi[i] = V[i] * (C[i] - C[i - 1])
    fi2 = ema_series(fi, 0.333)
    j9_long, j9_short = [], []
    for i in range(210, n - 20):
        trend_up = e65[i] > e65[i - 5]
        trend_dn = e65[i] < e65[i - 5]
        pull = fi2[i] < 0 <= fi2[i - 1]
        push = fi2[i] > 0 >= fi2[i - 1]
        if trend_up and pull:
            j9_long.append(i)
        if trend_dn and push:
            j9_short.append(i)
    cells["K5-J9"] = {
        "claim": "Kaufman p835-838 Elder Triple Screen: major trend (smoothed "
                 "weekly) sets direction, short-period pullback (Force Index "
                 "cross to opposite) times the entry",
        "test": "daily SPY 10y: 65d-EMA trend + 2d-EMA Force-Index pullback "
                "cross -> fwd5/fwd20",
        "result": {
            "long_pullback": {("fwd%d" % k): stats(j9_long, dates, C, (k,)) for k in (5, 20)},
            "short_pullback": {("fwd%d" % k): stats(j9_short, dates, C, (k,)) for k in (5, 20)},
        },
    }

    # ---- K5-J10: Bookstaber ATR breakout k=3 (CH20 p860-861) ----
    j10_up, j10_dn = [], []
    for i in range(21, n - 20):
        if atr20[i - 1] and atr20[i - 1] > 0:
            if C[i] - C[i - 1] > 3 * atr20[i - 1]:
                j10_up.append(i)
            elif C[i] - C[i - 1] < -3 * atr20[i - 1]:
                j10_dn.append(i)
    cells["K5-J10"] = {
        "claim": "Kaufman p860-861 Bookstaber volatility breakout: close move "
                 "> k*ATR (k~3) = new-direction signal (volatility breakout class)",
        "test": "daily SPY 10y: |dC| > 3*ATR20(prev) -> fwd5/fwd20 continuation",
        "result": {
            "up_break": {("fwd%d" % k): stats(j10_up, dates, C, (k,)) for k in (5, 20)},
            "dn_break": {("fwd%d" % k): stats(j10_dn, dates, C, (k,)) for k in (5, 20)},
        },
    }

    out = {
        "meta": {
            "batch": "b10",
            "chapter": "CH18 Price Distribution p800-832 + CH19 Multiple Time "
                       "Frames p833-844 + CH20 Advanced Techniques p845-903 "
                       "(PDF p812-925 zero-miss; STATE 'CH14' label wrong, corrected)",
            "baseline": "101t +6203.68 / 59.4% / dd -217.42 (EXACT, untouched)",
            "daily_baselines": baseline,
            "data": "SPY daily from spy_10y_5m.csv (%d days %s..%s) + VIXCLS" %
                    (n, dates[0], dates[-1]),
        },
        "cells": cells,
    }
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", OUT)
    for k, v in cells.items():
        r = json.dumps(v["result"])[:300]
        print("\n==", k, "==")
        print("  claim:", v["claim"][:90])
        print("  ", r)


if __name__ == "__main__":
    main()

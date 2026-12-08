"""exp306 gauntlet - scan-stage bars (BETA-DISGUISE, monster-check, both-era)
on b14 survivors:
  O5 vol-stabilized T60 t12_w20_thr (IR 0.24, net 3298) and t16_w20_thr
     (IR 0.244, net 4425) - sizing overlay = C11/C14 disguise class
  O6 GASP GA portfolio (weights T60 .101 / X1040 .022 / MR .003 / BO .873)
Output: harness/data/exp306_b14_gauntlet.json
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "exp306_b14_gauntlet.json")
BASELINE = 6203.68


def load_daily():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            if d not in days:
                days[d] = [float(r["open"]), float(r["high"]),
                           float(r["low"]), float(r["close"])]
            else:
                b = days[d]
                b[1] = max(b[1], float(r["high"]))
                b[2] = min(b[2], float(r["low"]))
                b[3] = float(r["close"])
    dates = sorted(days)
    return dates, [days[d] for d in dates]


def ma_cum(vals, p, i):
    if i + 1 < p:
        return None
    return sum(vals[i - p + 1:i + 1]) / p


def max_dd(series):
    peak = cur = 0.0
    dd = 0.0
    for x in series:
        cur += x
        peak = max(peak, cur)
        dd = min(dd, cur - peak)
    return round(dd, 1)


def main():
    dates, bars = load_daily()
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    C = [b[3] for b in bars]
    n = len(dates)
    ret = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    avg_day = sum(ret) / len(ret)
    out = {"meta": {"monster_bar_bps": round(0.02 * BASELINE, 1),
                    "avg_daily_bh_bps": round(avg_day, 2)}}

    def sig60():
        s = [0] * n
        for i in range(n):
            m = ma_cum(C, 60, i)
            if m is not None:
                s[i] = 1 if C[i] > m else -1
        return s

    s60 = sig60()
    st = [s60[i] * ret[i] for i in range(n - 1)]

    def vol_target_series(tgt, win, thr):
        day = []
        fac_prev = None
        for i in range(n - 1):
            if i >= win:
                w = ret[i - win:i]
                mu = sum(w) / win
                sd = math.sqrt(sum((x - mu) ** 2 for x in w) / (win - 1))
                rv = sd * math.sqrt(252)
                f = min(max(tgt * 100.0 / rv, 0.25), 4.0) if rv > 0 else 1.0
            else:
                f = 1.0
            if thr and fac_prev is not None and abs(f - fac_prev) < 0.10:
                f = fac_prev
            fac_prev = f
            day.append(f * st[i])
        return day

    def ga_portfolio():
        w = {"T60": 0.101, "X1040": 0.022, "MR": 0.003, "BO": 0.873}
        pos = {}
        p60 = s60
        px = [0] * n
        for i in range(n):
            f, s = ma_cum(C, 10, i), ma_cum(C, 40, i)
            if f is not None and s is not None:
                px[i] = 1 if f > s else -1
        pmr = [0] * n
        for i in range(n):
            m = ma_cum(C, 20, i)
            if m is not None:
                win = C[i - 19:i + 1]
                mu = sum(win) / 20
                sd = math.sqrt(sum((x - mu) ** 2 for x in win) / 19)
                z = (C[i] - mu) / sd if sd > 0 else 0.0
                pmr[i] = -1 if z > 1 else (1 if z < -1 else 0)
        pbo = [0] * n
        cur = 0
        for i in range(n):
            if i >= 20:
                hi = max(H[i - 20:i])
                lo_ = min(L[i - 20:i])
                if C[i] >= hi:
                    cur = 1
                elif C[i] <= lo_:
                    cur = -1
            pbo[i] = cur
        pos = {"T60": p60, "X1040": px, "MR": pmr, "BO": pbo}
        return [sum(w[nm] * pos[nm][i] * ret[i] for nm in w)
                for i in range(n - 1)]

    def bars(day, tag):
        net = sum(day)
        expo = sum(1 for x in day if x != 0) / len(day)
        tv = net / len(day) - expo * avg_day
        top = sorted(day, reverse=True)[:5]
        monsters = [t for t in day if t > 0.02 * BASELINE]
        pre = sum(x for x, d in zip(day, dates[:-1]) if d < "2022-01-01")
        m = sum(day) / len(day)
        sd = math.sqrt(sum((x - m) ** 2 for x in day) / (len(day) - 1))
        adj = m - sd
        out[tag] = {
            "net_bps": round(net, 1),
            "timing_val_per_day_bps": round(tv, 3),
            "beta_verdict": "PASS" if tv >= 0 else "FAIL (BETA-DISGUISE)",
            "top5_share%": round(100.0 * sum(top) / net, 1) if net else None,
            "n_monsters": len(monsters),
            "monster_sum_%_of_net": round(100.0 * sum(monsters) / net, 1)
            if net else None,
            "pre_bps": round(pre, 1), "post_bps": round(net - pre, 1),
            "era_pass": pre > 0 and (net - pre) > 0,
            "adjusted_bar_avg_minus_1sd": round(adj, 3),
            "adjusted_pass": adj >= 0,
            "max_dd_bps": max_dd(day),
        }
        print(tag, json.dumps(out[tag]))

    bars(vol_target_series(12, 20, True), "O5_vol_target_t12_w20_thr")
    bars(vol_target_series(16, 20, True), "O5_vol_target_t16_w20_thr")
    bars(ga_portfolio(), "O6_ga_portfolio")
    bars(st, "ref_T60_raw")

    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()

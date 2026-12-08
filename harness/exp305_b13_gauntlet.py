"""exp305 gauntlet — scan-stage bars (BETA-DISGUISE, monster-check, both-era,
adjusted bar) on b13 survivors:
  K5-N5 wait-for-better-entry f0.5/f1 (net 2217/2156 vs none 1812)
  K5-N3 stop factor f8 column (adj +7951, stops 35/60)
  K5-N2 fast_ma5 profit-taking f6 (3943 vs none 1655)
Output: harness/data/exp305_b13_gauntlet.json
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "exp305_b13_gauntlet.json")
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
    tr = [0.0] * n
    for i in range(1, n):
        tr[i] = max(H[i] - L[i], abs(C[i] - L[i - 1]), abs(C[i] - H[i - 1]))
    ret = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    avg_day = sum(ret) / len(ret)

    def sig_for(p_):
        s = [0] * n
        for i in range(n):
            m = ma_cum(C, p_, i)
            if m is not None:
                s[i] = 1 if C[i] > m else -1
        return s

    sig60 = sig_for(60)
    sig5 = sig_for(5)
    out = {"meta": {"monster_bar_bps": round(0.02 * BASELINE, 1),
                    "avg_daily_bh_bps": round(avg_day, 2)}}

    def bars(sig, day, trades, tag):
        net = sum(day)
        expo = sum(1 for x in day if x != 0) / len(day)
        tv = net / len(day) - expo * avg_day
        top = sorted(trades, reverse=True)
        monsters = [t for t in trades if t > 0.02 * BASELINE]
        pre = sum(x for x, d in zip(day, dates) if d < "2022-01-01")
        out[tag] = {
            "net_bps": round(net, 1),
            "timing_val_per_day_bps": round(tv, 3),
            "beta_verdict": "PASS" if tv >= 0 else "FAIL (BETA-DISGUISE)",
            "top1_share%": round(100.0 * top[0] / net, 1) if net else None,
            "top5_share%": round(100.0 * sum(top[:5]) / net, 1)
            if net else None,
            "n_monsters": len(monsters),
            "monster_sum_%_of_net": round(100.0 * sum(monsters) / net, 1)
            if net else None,
            "pre_bps": round(pre, 1), "post_bps": round(net - pre, 1),
            "era_pass": pre > 0 and (net - pre) > 0,
            "max_dd_bps": max_dd(day),
        }
        print(tag, json.dumps(out[tag]))

    # N5 wait-entry series
    def wait_entry(sig, f_atr, window=5):
        day, trades = [], []
        pending = pend_dir = held = 0
        anchor = 0.0
        pend_i = -999
        cur_dir = 0
        cur_pl = 0.0
        for i in range(n - 1):
            if sig[i] != cur_dir:
                cur_dir = sig[i]
                if cur_dir != 0:
                    pending, pend_dir, anchor, pend_i = 1, cur_dir, C[i], i
                else:
                    held = pending = 0
            elif pending:
                atr10 = sum(tr[max(0, i - 9):i + 1]) / min(i + 1, 10)
                thr = f_atr * atr10
                if (pend_dir == 1 and C[i] <= anchor - thr) or \
                   (pend_dir == -1 and C[i] >= anchor + thr) or \
                   i - pend_i >= window:
                    held = pend_dir
                    pending = 0
            x = held * ret[i] if held else 0.0
            day.append(x)
            cur_pl += x
            if held and sig[i] == -held:
                trades.append(cur_pl)
                cur_pl = 0.0
                held = 0
        return day, trades

    for f in (0.5, 1.0):
        day, trs = wait_entry(sig60, f)
        bars(sig60, day, trs, f"K5-N5_wait_f{f}")

    # N3 stop f8 column: aggregate stats over MA10..100
    def stop_system(sig, f_atr):
        day, trades = [], []
        pos, ext = 0, 0.0
        cur_pl = 0.0
        for i in range(n - 1):
            atr10 = sum(tr[max(0, i - 9):i + 1]) / min(i + 1, 10)
            if pos == 0 and sig[i] != 0:
                pos, ext = sig[i], C[i]
            elif pos != 0:
                ext = max(ext, C[i]) if pos == 1 else min(ext, C[i])
                stop = ext - pos * f_atr * atr10
                if (pos == 1 and C[i] <= stop) or \
                   (pos == -1 and C[i] >= stop):
                    x = pos * ret[i]
                    day.append(x)
                    trades.append(cur_pl + x)
                    cur_pl = 0.0
                    pos = 0
                    continue
            x = pos * ret[i] if pos else 0.0
            day.append(x)
            cur_pl += x
        return day, trades

    f8_days = []
    f8_trades = []
    for p_ in range(10, 101, 10):
        sg = sig_for(p_)
        day, trs = stop_system(sg, 8)
        f8_days.append(day)
        f8_trades.extend(trs)
    agg = [sum(d[i] for d in f8_days) / len(f8_days)
           for i in range(n - 1)]
    bars(None, agg, f8_trades, "K5-N3_stopf8_portfolio")

    # N2 fast_ma5 PT f6 + neighbor robustness (f4..f10)
    atr20 = [sum(tr[max(0, i - 19):i + 1]) / min(i + 1, 20) for i in range(n)]

    def pt_system(sig, f_atr):
        trades, day = [], []
        pos, entry_px = 0, 0.0
        for i in range(n - 1):
            held_px_day = 0.0
            if pos == 0 and sig[i] != 0:
                pos, entry_px = sig[i], C[i]
            elif pos != 0:
                tgt = entry_px + pos * f_atr * atr20[i]
                hit = (pos == 1 and C[i] >= tgt) or \
                      (pos == -1 and C[i] <= tgt)
                if hit or sig[i] == -pos:
                    trades.append(pos * ret[i])
                    day.append(pos * ret[i])
                    pos = 0
                    continue
            day.append(pos * ret[i] if pos else 0.0)
        return day, trades

    for f in (4, 5, 6, 7, 8, 9, 10):
        day, trs = pt_system(sig5, f)
        bars(sig5, day, trs, f"K5-N2_fastPT_f{f}")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

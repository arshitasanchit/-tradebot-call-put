"""exp304 gauntlet — scan-stage bars (monster-check, BETA-DISGUISE, both-era,
drawdown, direction-split) on b12 survivors.

Survivors from cells_b12_results.json:
  K5-M2 mart_cap8 (net 18717 > ma60_8x 14499 on SPY, contradicts book's
         Table 22.4 S&P result -> must pass ALL bars or die)
  K5-M4 gustafson (51t +1522 bps, 66.7% WR vs book 76% claim)
  K5-M5 S-zone (61t +850 bps) / M-zone (30t) / E-zone (n=7 NOISE)

Output: harness/data/exp304_b12_gauntlet.json
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "exp304_b12_gauntlet.json")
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


def main():
    dates, bars = load_daily()
    O = [b[0] for b in bars]
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    C = [b[3] for b in bars]
    n = len(dates)
    all_ret_bps = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    avg_day = sum(all_ret_bps) / len(all_ret_bps)
    out = {"meta": {"baseline": BASELINE,
                    "avg_daily_bh_bps": round(avg_day, 2),
                    "monster_bar_bps": round(0.02 * BASELINE, 1)}}

    sig = [0] * n
    for i in range(n):
        m = ma_cum(C, 60, i)
        if m is not None:
            sig[i] = 1 if C[i] > m else -1

    def mg_units(cap):
        units = [0] * n
        u = 1
        for i in range(n):
            units[i] = u
            if i > 0 and sig[i - 1] != 0:
                against = (C[i] - C[i - 1]) * sig[i - 1] < 0
                u = min(u * 2, cap) if against else 1
        return units

    def day_series(units):
        return [units[i] * sig[i] * all_ret_bps[i] for i in range(n - 1)]

    def trades_of(units):
        tr = []
        cur_s, cur_pl, cur_d = 0, 0.0, 0
        for i in range(n - 1):
            s = sig[i]
            if s != cur_s:
                if cur_s != 0 and cur_d > 0:
                    tr.append(cur_pl)
                cur_s, cur_pl, cur_d = s, 0.0, 0
            cur_pl += units[i] * s * all_ret_bps[i]
            cur_d += 1
        if cur_s != 0 and cur_d > 0:
            tr.append(cur_pl)
        return tr

    def max_dd(series):
        peak = cur = 0.0
        dd = 0.0
        for x in series:
            cur += x
            peak = max(peak, cur)
            dd = min(dd, cur - peak)
        return round(dd, 1)

    # ---- M2 mart_cap8 gauntlet
    units = mg_units(8)
    series = day_series(units)
    tr = trades_of(units)
    net = sum(series)
    top = sorted(tr, reverse=True)
    monsters = [t for t in tr if t > 0.02 * BASELINE]
    expo_units = sum(units[i] * abs(sig[i]) for i in range(n - 1)) / (n - 1)
    strat_daily_avg = net / (n - 1)
    timing_val_day = strat_daily_avg - expo_units * avg_day
    pre = sum(series[i] for i in range(n - 1) if dates[i] < "2022-01-01")
    post = net - pre
    out["K5-M2_mart_cap8"] = {
        "net_bps": round(net, 1),
        "monster_check": {
            "top1_share%": round(100.0 * top[0] / net, 1) if net else None,
            "top5_share%": round(100.0 * sum(top[:5]) / net, 1)
            if net else None,
            "n_monsters_over_2pct": len(monsters),
            "monster_sum_as_%_of_net": round(100.0 * sum(monsters) / net, 1)
            if net else None,
        },
        "beta_disguise": {
            "avg_exposure_units": round(expo_units, 3),
            "strat_daily_avg_bps": round(strat_daily_avg, 3),
            "expo_weighted_drift_bps": round(expo_units * avg_day, 3),
            "timing_val_per_day_bps": round(timing_val_day, 3),
            "verdict": "PASS" if timing_val_day >= 0
            else "FAIL (BETA-DISGUISE)",
        },
        "both_era": {"pre_bps": round(pre, 1), "post_bps": round(post, 1),
                     "era_pass": pre > 0 and post > 0},
        "max_dd_bps": max_dd(series),
        "ref_ma60_8x_dd_bps": max_dd([8 * sig[i] * all_ret_bps[i]
                                      for i in range(n - 1)]),
    }
    print("M2:", json.dumps(out["K5-M2_mart_cap8"], indent=1))

    # ---- M4 gustafson: holding-matched drift comparison
    consec_dn = [0] * n
    consec_up = [0] * n
    for i in range(1, n):
        consec_dn[i] = consec_dn[i - 1] + 1 if C[i] < C[i - 1] else 0
        consec_up[i] = consec_up[i - 1] + 1 if C[i] > C[i - 1] else 0
    pos = 0
    entry_i = -1
    g_trades = []
    for i in range(n - 1):
        if pos == 0 and consec_dn[i] == 4 and i + 1 < n:
            pos, entry_i = 1, i + 1
        elif pos == 1:
            held = i + 1 - entry_i
            if consec_up[i] == 5 or held >= 8:
                g_trades.append(((C[i + 1] / O[entry_i] - 1.0) * 1e4,
                                 i + 1 - entry_i))
                pos = 0
    matched = []
    for pl, d in g_trades:
        vals = [sum(all_ret_bps[j:j + d])
                for j in range(0, len(all_ret_bps) - d, d)]
        matched.append(sum(vals) / len(vals))
    tval = sum(t[0] for t in g_trades) - sum(matched)
    tm = [t for t, _ in g_trades]
    out["K5-M4_gustafson"] = {
        "n": len(g_trades),
        "net_bps": round(sum(tm), 1),
        "avg_bps": round(sum(tm) / len(tm), 1),
        "holding_matched_drift_avg_bps": round(sum(matched) / len(matched), 1),
        "timing_val_total_bps": round(tval, 1),
        "verdict": "PASS" if tval > 0 else "FAIL (BETA-DISGUISE)",
        "note": ("entry trigger on close, fill at NEXT OPEN (book rule 3); "
                 "return measured open->close of exit day"),
    }
    print("M4:", json.dumps(out["K5-M4_gustafson"], indent=1))

    # ---- M5 S/M zones: signed-exposure drift comparison
    W = 60
    zone_stats = {}
    for k_in, tag in ((1.0, "S"), (2.0, "M")):
        day_z = []
        pos = 0
        entry_side = 0
        for i in range(W, n - 1):
            win = C[i - W + 1:i + 1]
            m = sum(win) / W
            sd = math.sqrt(sum((x - m) ** 2 for x in win) / W)
            z = (C[i] - m) / sd if sd > 1e-9 else 0.0
            s_i = pos * entry_side
            day_z.append(s_i * all_ret_bps[i] if s_i else 0.0)
            if pos == 0:
                if z <= -k_in:
                    pos, entry_side = 1, 1
                elif z >= k_in:
                    pos, entry_side = -1, -1
            else:
                crossed = (entry_side == 1 and C[i] >= m) or \
                          (entry_side == -1 and C[i] <= m)
                if crossed:
                    pos, entry_side = 0, 0
        expo = sum(1 for x in day_z if x != 0) / len(day_z)
        netz = sum(day_z)
        tv = netz / len(day_z) - expo * avg_day
        zone_stats[tag] = {
            "net_bps": round(netz, 1), "expo_frac": round(expo, 3),
            "timing_val_per_day_bps": round(tv, 3),
            "verdict": "PASS" if tv >= 0 else "FAIL (BETA-DISGUISE)",
        }
        print("M5", tag, zone_stats[tag])
    out["K5-M5_zones"] = zone_stats

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

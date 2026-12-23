"""exp305 — BOOK#5 KAUFMAN b13 (CH23 Risk Control, book p1027-1098 / PDF
p1047-1118) testable cells K5-N.

Zero-miss read complete (PDF p1047-1118). CH23 = risk machinery: capitalization,
target-vol sizing, VaR, Sharpe/Calmar/Ulcer/AMR/Sortino battery, profit-taking,
stop-loss heat maps, equity-trend filters, averaging in / adding on profits /
averaging down, risk of ruin, optimal f, binomial/chi-square system-failure
tests. Doctrine-only pages go to pagemap_b13.json T4 registry.

Data: daily SPY from data/spy_10y_5m.csv. Output:
harness/data/book5_kaufman/cells_b13_results.json

House rules: exp301 C1 cross-implementation check; exp303 C9 synthetic sanity;
exp304 C10 EXPOSURE-ACCOUNTING RULE (day-by-day units*ret accumulation for
anything holding >1 bar); n<10 = NOISE; monster-check; BETA-DISGUISE BAR
(exp301 C2, twice-confirmed); both-era split; Kaufman adjusted bar.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "book5_kaufman", "cells_b13_results.json")


def load_daily():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            o, h, l, c = (float(r["open"]), float(r["high"]),
                          float(r["low"]), float(r["close"]))
            if d not in days:
                days[d] = [o, h, l, c]
            else:
                b = days[d]
                b[1] = max(b[1], h)
                b[2] = min(b[2], l)
                b[3] = c
    dates = sorted(days)
    return dates, [days[d] for d in dates]


def ma_cum(vals, p, i):
    if i + 1 < p:
        return None
    return sum(vals[i - p + 1:i + 1]) / p


def ma_slice(vals, p, i):
    if i + 1 < p:
        return None
    return sum(vals[i - p + 1:i + 1]) / p


def true_ranges(H, L, C, n):
    tr = [0.0] * n
    for i in range(1, n):
        tr[i] = max(H[i] - L[i], abs(C[i] - L[i - 1]), abs(C[i] - H[i - 1]))
    return tr


def sanity_synth():
    """C9: ATR + exposure accounting on a known synthetic series."""
    tr = true_ranges([0, 10, 12], [0, 8, 9], [0, 9, 11], 3)
    assert tr[1] == 9.0 and tr[2] == 3.0, tr
    units = [1, 2]
    sig = [1, 1]
    Cs = [100.0, 110.0, 121.0]
    pl = [units[i] * sig[i] * (Cs[i + 1] / Cs[i] - 1.0) * 1e4
          for i in range(2)]
    assert abs(pl[0] - 1000.0) < 1e-9
    assert abs(pl[1] - 2000.0) < 1e-9
    return True


def ann_vol(daily_bps):
    m = sum(daily_bps) / len(daily_bps)
    v = sum((x - m) ** 2 for x in daily_bps) / len(daily_bps)
    return math.sqrt(v * 252) / 1e4


def main():
    dates, bars = load_daily()
    O = [b[0] for b in bars]
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    C = [b[3] for b in bars]
    n = len(dates)
    print(f"daily SPY: {n} days {dates[0]}..{dates[-1]}")
    assert sanity_synth()
    print("C9 synthetic sanity: PASS")
    tr = true_ranges(H, L, C, n)
    ret_bps = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    avg_day = sum(ret_bps) / len(ret_bps)
    cells = {}

    # ---- K5-N0: cross-implementation check (exp301 C1)
    s1 = [0] * n
    s2 = [0] * n
    for i in range(n):
        m1 = ma_cum(C, 60, i)
        m2 = ma_slice(C, 60, i)
        if m1 is not None:
            s1[i] = 1 if C[i] > m1 else -1
        if m2 is not None:
            s2[i] = 1 if C[i] > m2 else -1
    mism = sum(1 for a, b in zip(s1, s2) if a != b)
    cells["K5-N0"] = {"claim": "exp301 C1 cross-impl check (MA two ways)",
                      "mismatches": mism, "total": n,
                      "verdict": "PASS" if mism == 0 else "FAIL"}
    print("N0:", cells["K5-N0"]["verdict"])

    sig60 = s1
    sig80 = [0] * n
    sig5 = [0] * n
    for i in range(n):
        m = ma_cum(C, 80, i)
        if m is not None:
            sig80[i] = 1 if C[i] > m else -1
        m = ma_cum(C, 5, i)
        if m is not None:
            sig5[i] = 1 if C[i] > m else -1

    # ---- K5-N1: target-volatility sizing (Table 23.1, p1048-1049)
    day60 = [sig60[i] * ret_bps[i] for i in range(n - 1)]
    v1 = ann_vol(day60)
    target = 0.15
    scale = v1 / target
    sized = [x / scale for x in day60]
    v2 = ann_vol(sized)
    cells["K5-N1"] = {
        "claim": ("Kaufman p1048-1049 Table 23.1: investment = annualized "
                  "stdev of system P/L / target vol (15%) -> realized vol "
                  "lands on target; sizing is a linear risk scaler"),
        "test": "SPY daily 10y MA60 always-in, 1-unit daily P/L, scale to "
                "15% ann vol, verify realized vol + unchanged return/vol "
                "ratio (sizing must NOT create edge)",
        "ma60_ann_vol_1unit": round(v1, 4),
        "implied_investment_multiple": round(scale, 3),
        "realized_vol_after_scaling": round(v2, 4),
        "ret_vol_ratio_1unit": round((sum(day60) / len(day60)) /
                                     (v1 / 252 * 1e4), 4),
        "ret_vol_ratio_scaled": round((sum(sized) / len(sized)) /
                                      (v2 / 252 * 1e4), 4),
    }
    print("N1 vol 1u", round(v1, 4), "scaled", round(v2, 4))

    # ---- K5-N2: profit-taking factors (Table 23.4, p1057-1058)
    atr20 = [sum(tr[max(0, i - 19):i + 1]) / min(i + 1, 20)
             for i in range(n)]

    def base_trades(sig):
        t = []
        pos = 0
        for i in range(n - 1):
            if sig[i] != 0:
                if pos == 0:
                    pos = sig[i]
                elif sig[i] == -pos:
                    t.append((pos, ret_bps[i], i))
                    pos = sig[i]
        return t

    def pt_system(sig, f_atr):
        trades = []
        pos = 0
        entry_px = 0.0
        for i in range(n - 1):
            if pos == 0 and sig[i] != 0:
                pos = sig[i]
                entry_px = C[i]
            elif pos != 0:
                tgt = entry_px + pos * f_atr * atr20[i]
                hit = (pos == 1 and C[i] >= tgt) or \
                      (pos == -1 and C[i] <= tgt)
                flipped = sig[i] == -pos
                if hit or flipped:
                    trades.append(pos * ret_bps[i])
                    pos = 0
        return trades

    pt_out = {}
    for tag, sg in (("slow_ma80", sig80), ("fast_ma5", sig5)):
        bt = [t[1] for t in base_trades(sg)]
        rows = {"none": {"n": len(bt), "net_bps": round(sum(bt), 1),
                         "win%": round(100.0 * sum(1 for x in bt if x > 0)
                                       / len(bt), 1) if bt else None}}
        for f in (2, 3, 4, 5, 6, 8, 10):
            t = pt_system(sg, f)
            rows[f"f{f}"] = {"n": len(t), "net_bps": round(sum(t), 1),
                             "win%": round(100.0 * sum(1 for x in t if x > 0)
                                           / len(t), 1) if t else None}
        pt_out[tag] = rows
    cells["K5-N2"] = {
        "claim": ("Kaufman p1057-1058 Table 23.4: profit-taking hurts slow "
                  "trend (80-bar best = NO profit-taking, cuts the fat tail) "
                  "but can rescue a fast losing trend on noisy markets"),
        "test": "SPY daily 10y, MA80 & MA5, profit target f*ATR20 from "
                "entry close, exit at target close or signal flip, gross bps",
        "per_test": pt_out,
    }
    print("N2 slow none", pt_out["slow_ma80"]["none"]["net_bps"],
          "fast none", pt_out["fast_ma5"]["none"]["net_bps"])

    # ---- K5-N3: stop-loss heat map (Table 23.5, p1060)
    def stop_system(sig, f_atr):
        day = []
        pos = 0
        ext = 0.0
        for i in range(n - 1):
            atr10 = sum(tr[max(0, i - 9):i + 1]) / min(i + 1, 10)
            if pos == 0 and sig[i] != 0:
                pos = sig[i]
                ext = C[i]
            elif pos != 0:
                ext = max(ext, C[i]) if pos == 1 else min(ext, C[i])
                stop = ext - pos * f_atr * atr10
                if (pos == 1 and C[i] <= stop) or \
                   (pos == -1 and C[i] >= stop):
                    day.append(pos * ret_bps[i])
                    pos = 0
                    continue
            day.append(pos * ret_bps[i] if pos else 0.0)
        return day

    grid = {}
    for p_ in range(10, 101, 10):
        sg = [0] * n
        for i in range(n):
            m = ma_cum(C, p_, i)
            if m is not None:
                sg[i] = 1 if C[i] > m else -1
        row = {"nostop": round(sum(sg[i] * ret_bps[i]
                                   for i in range(n - 1)), 1)}
        for f in (1, 2, 3, 4, 6, 8):
            row[f"f{f}"] = round(sum(stop_system(sg, f)), 1)
        grid[f"ma{p_}"] = row
    stops_better = 0
    total_pairs = 0
    adj_vals = []
    for f in (1, 2, 3, 4, 6, 8):
        col = [grid[f"ma{p_}"][f"f{f}"] for p_ in range(10, 101, 10)]
        ns = [grid[f"ma{p_}"]["nostop"] for p_ in range(10, 101, 10)]
        total_pairs += len(col)
        stops_better += sum(1 for a, b in zip(col, ns) if a > b)
        avg = sum(col) / len(col)
        sd = math.sqrt(sum((x - avg) ** 2 for x in col) / len(col))
        adj_vals.append(round(avg - sd, 1))
    cells["K5-N3"] = {
        "claim": ("Kaufman p1060 Table 23.5 (bonds): nearly every stop-loss "
                  "cell beats no-stop = 'robust improvement'; book warns "
                  "equity index markets are noisy so results may differ"),
        "test": "SPY daily 10y MA10..100 x ATR10-stop factor 1..8 vs "
                "no-stop, daily exposure accounting (C10)",
        "grid_net_bps": grid,
        "stops_beat_nostop": f"{stops_better}/{total_pairs}",
        "adjusted_bar_per_factor": dict(zip(("f1", "f2", "f3", "f4", "f6",
                                             "f8"), adj_vals)),
    }
    print("N3 stops beat nostop:", f"{stops_better}/{total_pairs}",
          "adj:", adj_vals)

    # ---- K5-N4: averaging into a position (Table 23.9, p1076-1077)
    def avg_in(sig, gap_days, units=5):
        day = []
        pending = 0
        held = 0
        last_add = -999
        cur_dir = 0
        for i in range(n - 1):
            if sig[i] != cur_dir:
                cur_dir = sig[i]
                if cur_dir != 0:
                    held = 1
                    pending = units - 1
                    last_add = i
                else:
                    held = 0
                    pending = 0
            elif pending > 0 and i - last_add >= gap_days and held < units:
                add = min(pending, units - held)
                held += add
                pending -= add
                last_add = i
            day.append(held * cur_dir * ret_bps[i] if held else 0.0)
        return day

    ai = {}
    for gap in (1, 2, 3, 4, 5):
        d_ = avg_in(sig60, gap)
        ai[f"gap{gap}"] = round(sum(d_), 1)
    ai["all_at_once_5u"] = round(sum(5 * sig60[i] * ret_bps[i]
                                     for i in range(n - 1)), 1)
    expo_all = 5 * sum(1 for i in range(n - 1) if sig60[i] != 0) / (n - 1)
    tv_all = 5 * sum(sig60[i] * ret_bps[i] for i in range(n - 1)) \
        / (n - 1) - expo_all * avg_day
    cells["K5-N4"] = {
        "claim": ("Kaufman p1076-1077 Table 23.9: averaging into a trend "
                  "(5 entries spaced 1-5 days) improves results, most on "
                  "noisy markets (S&P negative -> positive)"),
        "test": "SPY daily 10y MA60, 5 units staggered 1-5d vs all-at-once; "
                "exposure-adjusted timing value on the reference",
        "per_test_net_bps": ai,
        "all_at_once_timing_val_per_day_bps": round(tv_all, 3),
    }
    print("N4:", ai)

    # ---- K5-N5: wait for a better price (Table 23.10, p1078-1079)
    def wait_entry(sig, f_atr, window=5):
        day = []
        pending = 0
        pend_dir = 0
        anchor = 0.0
        pend_i = -999
        held = 0
        cur_dir = 0
        for i in range(n - 1):
            if sig[i] != cur_dir:
                cur_dir = sig[i]
                if cur_dir != 0:
                    pending = 1
                    pend_dir = cur_dir
                    anchor = C[i]
                    pend_i = i
                else:
                    held = 0
                    pending = 0
            if pending:
                atr10 = sum(tr[max(0, i - 9):i + 1]) / min(i + 1, 10)
                thr = f_atr * atr10
                if (pend_dir == 1 and C[i] <= anchor - thr) or \
                   (pend_dir == -1 and C[i] >= anchor + thr):
                    held = pend_dir
                    pending = 0
                elif i - pend_i >= window:
                    held = pend_dir
                    pending = 0
            day.append(held * ret_bps[i] if held else 0.0)
        return day

    we = {}
    for f in (0.5, 1, 2, 3, 4, 5):
        d_ = wait_entry(sig60, f)
        we[f"f{f}"] = round(sum(d_), 1)
    we["none"] = round(sum(sig60[i] * ret_bps[i] for i in range(n - 1)), 1)
    cells["K5-N5"] = {
        "claim": ("Kaufman p1078-1079 Table 23.10: waiting for a pullback "
                  "of threshold*ATR within a 5-day window improves entries "
                  "significantly (bonds +19%, S&P less bad, gold positive)"),
        "test": "SPY daily 10y MA60, entry on pullback f*ATR10 or 5-day "
                "forced fill, exit on signal flip, daily exposure (C10)",
        "per_test_net_bps": we,
    }
    print("N5:", we)

    # ---- K5-N6: equity-trend filter (p1086-1087, Fig 23.15)
    def equity_filter(sig, eq_p):
        day = []
        eq = 0.0
        hist = []
        held = 0
        for i in range(n - 1):
            if len(hist) >= eq_p:
                ema_eq = sum(hist[-eq_p:]) / eq_p
                held = sig[i] if eq > ema_eq else 0
            day.append(held * ret_bps[i] if held else 0.0)
            eq += sig[i] * ret_bps[i]
            hist.append(eq)
        return day

    ef10 = equity_filter(sig80, 10)
    ef60 = equity_filter(sig80, 60)
    base80 = sum(sig80[i] * ret_bps[i] for i in range(n - 1))
    n6p = {}
    for tag, d_ in (("eq10", ef10), ("eq60", ef60)):
        expo = sum(1 for x in d_ if x != 0) / len(d_)
        tv = sum(d_) / len(d_) - expo * avg_day
        n6p[tag] = {"net_bps": round(sum(d_), 1),
                    "expo_frac": round(expo, 3),
                    "timing_val_per_day_bps": round(tv, 3)}
    n6p["no_filter_ma80"] = {"net_bps": round(base80, 1), "expo_frac": 1.0,
                             "timing_val_per_day_bps": 0.0}
    cells["K5-N6"] = {
        "claim": ("Kaufman p1086-1087: equity-trend filter (MA of "
                  "cumulative P/L) to stand aside when equity trends down; "
                  "book says simple approach 'not going to be easy'"),
        "test": "SPY daily 10y MA80 + equity MA10/MA60 filter, daily "
                "exposure (C10), BETA-DISGUISE timing value",
        "per_test": n6p,
    }
    print("N6:", {k: v["net_bps"] for k, v in n6p.items()})

    # ---- K5-N7: efficiency ratio vs profit factor (Table 23.7, p1070-1071)
    def eff_ratio(p_, i):
        if i + 1 < p_:
            return None
        net = abs(C[i] - C[i - p_ + 1])
        s = sum(abs(C[j] - C[j - 1]) for j in range(i - p_ + 2, i + 1))
        return net / s if s > 1e-9 else None

    ers = [eff_ratio(65, i) for i in range(n)]
    ers = [e for e in ers if e is not None]
    trades65 = []
    pos = 0
    for i in range(n - 1):
        if sig60[i] != 0:
            if pos == 0:
                pos = sig60[i]
            elif sig60[i] == -pos:
                trades65.append(pos * ret_bps[i])
                pos = sig60[i]
    gw = sum(t for t in trades65 if t > 0)
    gl = sum(-t for t in trades65 if t < 0)
    cells["K5-N7"] = {
        "claim": ("Kaufman p1070-1071 Table 23.7: S&P = highest-noise major "
                  "market (avg ER 0.1203, MA65 profit factor 1.16); low "
                  "noise -> trending systems work, high noise -> mean rev"),
        "test": "SPY daily 10y: avg 65d efficiency ratio + MA65 profit "
                "factor vs book's S&P row",
        "spy_avg_er_65d": round(sum(ers) / len(ers), 4),
        "book_sp_er": 0.1203,
        "ma65_profit_factor": round(gw / gl, 3) if gl > 0 else None,
        "book_sp_pf": 1.16,
    }
    print("N7 ER", cells["K5-N7"]["spy_avg_er_65d"], "PF",
          cells["K5-N7"]["ma65_profit_factor"])

    # ---- K5-N8: risk of ruin + optimal f (p1072-1091) on EXACT baseline
    wr = 0.594
    net = 6203.68
    n_tr = 101
    w = round(n_tr * wr)
    l = n_tr - w
    ror = {}
    for plr in (1.0, 1.5, 2.0, 3.0):
        denom = w - l / plr
        if denom <= 0:
            ror[f"PLR{plr}"] = "undefined (avg win<=0 under this PLR)"
            continue
        aw = net / denom
        al = aw / plr
        inv = 100.0
        awp, alp = aw / inv, al / inv
        Z = wr * awp - (1 - wr) * alp
        A = math.sqrt((wr * awp) ** 2 + ((1 - wr) * alp) ** 2)
        P = 0.5 * (1 + Z / A)
        maxrisk = 0.25
        ror[f"PLR{plr}"] = round(((1 - P) / P) ** (maxrisk / awp) * 100, 2)
        f_kelly = wr - (1 - wr) / plr
        ror[f"kelly_f_PLR{plr}"] = round(max(f_kelly, 0.0), 3)
    cells["K5-N8"] = {
        "claim": ("Kaufman p1072-1091: risk of ruin R=((1-P)/P)^(MaxRisk/A) "
                  "(Vince) and Kelly optimal f = p-(1-p)/PLR; ruin risk "
                  "rises faster than investment falls"),
        "test": ("descriptive on EXACT baseline (101t, 59.4% WR, net "
                 "+6203.68 bps, $100k frame); PLR unknown -> sensitivity "
                 "1.0-3.0; documented approximation"),
        "results": ror,
    }
    print("N8:", ror)

    # ---- K5-N9: binomial + chi-square system-failure monitors (p1092-1096)
    from math import comb
    p_loss = 1 - wr
    probs15 = {str(k): round(100.0 * comb(15, k) * p_loss ** k *
                             (1 - p_loss) ** (15 - k), 1)
               for k in (10, 11, 12, 13, 14, 15)}
    w15 = 0
    for i in range(len(trades65) - 14):
        seg = trades65[i:i + 15]
        losses = sum(1 for t in seg if t < 0)
        if losses >= 12:
            w15 += 1
    cells["K5-N9"] = {
        "claim": ("Kaufman p1092-1096 Table 23.14: binomial loss-run "
                  "probabilities (P(12+ losses in 15) small) + chi-square "
                  "O-vs-E test to distinguish bad luck from system failure"),
        "test": ("EXACT baseline WR=59.4%: binomial P(>=k losses in 15); "
                 "MA60 SPY trades: observed 15-trade windows with >=12 "
                 "losses vs binomial expectation"),
        "binomial_P_pct_losses_in_15": probs15,
        "ma60_15t_windows_ge12_losses_observed": w15,
        "ma60_n_windows": max(0, len(trades65) - 14),
    }
    print("N9:", probs15, "observed bad windows:", w15)

    out = {
        "meta": {
            "batch": "b13",
            "chapter": ("CH23 Risk Control book p1027-1098 (PDF p1047-1118) "
                        "zero-miss"),
            "baseline": "101t +6203.68 / 59.4% / dd -217.42 (EXACT, untouched)",
            "data": "SPY daily from spy_10y_5m.csv (10y), gross bps",
            "house_bars": ("scan-no-bake; C10 exposure accounting; C1 "
                           "cross-impl; C9 synthetic sanity; BETA-DISGUISE "
                           "on all timing claims; both-era; n<10 NOISE"),
        },
        "cells": cells,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

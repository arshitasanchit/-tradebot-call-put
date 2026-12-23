"""exp302 — BOOK#5 KAUFMAN b11 (CH21 System Testing, book p905-982 / PDF
p925-1002) testable cells K5-L.

Zero-miss read complete (PDF p925-1002). CH21 is Kaufman's testing-doctrine
chapter; cells below are its engine-testable claims, all CAUSAL (closed daily
bars only). Doctrine-only pages go to the T4 registry via pagemap_b11.json.

Data: daily SPY aggregated from data/spy_10y_5m.csv (same as exp299 b10).
Output: harness/data/book5_kaufman/cells_b11_results.json

House rules: scan estimate par kabhi bake nahi; engine-verify mandatory before
any bake; n<10 = NOISE; direction-split; monster-check; exp301 BETA-DISGUISE
BAR (edge-vs-drift) applied to every long-exposure rule.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "book5_kaufman", "cells_b11_results.json")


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


def eval_system(signals, C, start=1):
    """signals[i] computed from bars <= i; applies to close[i]->close[i+1].

    Returns per-trade stats in bps. Always-in systems: signals in {+1,-1};
    flat allowed (0) for filtered variants."""
    day_pl = []  # per-day bps, len n-1 (signed by position)
    for i in range(start, len(C) - 1):
        s = signals[i]
        day_pl.append((s, s * (C[i + 1] / C[i] - 1.0) * 1e4))
    trades = []
    cur_s, cur_pl, cur_days = 0, 0.0, 0
    for s, pl in day_pl:
        if s != cur_s:
            if cur_s != 0 and cur_days > 0:
                trades.append(cur_pl)
            cur_s, cur_pl, cur_days = s, 0.0, 0
        cur_pl += pl
        cur_days += 1
    if cur_s != 0 and cur_days > 0:
        trades.append(cur_pl)
    if not trades:
        return {"n": 0}
    gross_w = sum(t for t in trades if t > 0)
    gross_l = -sum(t for t in trades if t < 0)
    net = sum(trades)
    n = len(trades)
    mean = net / n
    var = sum((t - mean) ** 2 for t in trades) / n if n > 1 else 0.0
    return {"n": n, "net_bps": round(net, 1), "win%": round(
        100.0 * sum(1 for t in trades if t > 0) / n, 1),
        "pf": round(gross_w / gross_l, 3) if gross_l > 1e-9 else None,
        "avg_bps": round(mean, 1), "sd_bps": round(math.sqrt(var), 1),
        "expo_days": len(day_pl) if False else sum(
            1 for s, _ in day_pl if s != 0)}


def grid_summary(rows):
    """Kaufman robustness view: avg of all tests, sd, %prof tests,
    adjusted = avg - 1sd (p943), %prof vs 70% bar (p945)."""
    nets = [r[1]["net_bps"] for r in rows if r[1].get("n", 0) > 0]
    if not nets:
        return {"n_tests": 0}
    avg = sum(nets) / len(nets)
    var = sum((x - avg) ** 2 for x in nets) / len(nets)
    prof = sum(1 for x in nets if x > 0)
    return {"n_tests": len(nets), "avg_net_bps": round(avg, 1),
            "sd_net_bps": round(math.sqrt(var), 1),
            "prof_tests%": round(100.0 * prof / len(nets), 1),
            "adjusted_avg_bps": round(avg - math.sqrt(var), 1),
            "robust70_bar": "PASS" if prof / len(nets) >= 0.70 else "FAIL"}


def era_net(sig, C, dates, cutoff="2022-01-01"):
    """sum of signed daily bps split at cutoff (house both-era rule)."""
    pre = post = 0.0
    for i in range(1, len(C) - 1):
        pl = sig[i] * (C[i + 1] / C[i] - 1.0) * 1e4
        if dates[i] < cutoff:
            pre += pl
        else:
            post += pl
    return round(pre, 1), round(post, 1)


def ma(vals, p, i):
    if i + 1 < p:
        return None
    return sum(vals[i - p + 1:i + 1]) / p


def linreg_slope(vals, p, i):
    """slope of OLS fit over vals[i-p+1..i]; None if insufficient data."""
    if i + 1 < p:
        return None
    n = p
    sx = (n - 1) * n / 2.0
    sxx = (n - 1) * n * (2 * n - 1) / 6.0
    sy = sxy = 0.0
    for k, j in enumerate(range(i - p + 1, i + 1)):
        sy += vals[j]
        sxy += k * vals[j]
    denom = n * sxx - sx * sx
    if abs(denom) < 1e-9:
        return None
    return (n * sxy - sx * sy) / denom


def main():
    dates, bars = load_daily()
    O = [b[0] for b in bars]
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    C = [b[3] for b in bars]
    n = len(dates)
    print(f"daily SPY: {n} days {dates[0]}..{dates[-1]}")
    bh_total = sum((C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1))
    bh_pre, bh_post = era_net([1] * n, C, dates)

    cells = {}

    # ---- K5-L1: single MA always-in trend grid (Kaufman p946-949, 966-969)
    rows = []
    for p in range(10, 251, 10):
        sig = [0] * n
        prev = None
        for i in range(n):
            m = ma(C, p, i)
            if m is None:
                continue
            s = 1 if C[i] > m else -1
            sig[i] = s
            prev = s
        rows.append((f"ma{p}", eval_system(sig, C),
                     dict(zip(("pre", "post"), era_net(sig, C, dates)))))
    rows = [(k, v, e) for k, v, e in rows]
    cells["K5-L1"] = {
        "claim": ("Kaufman p946-969 (NASDAQ study): single-MA always-in trend, "
                  "close-cross signals; 'most test results profitable justifies "
                  "the trending premise'; robustness = % of profitable tests; "
                  "Table 21.9: S&P avg robustness 19% = worst class"),
        "test": "SPY daily 10y, MA period 10..250 step 10 (25 tests), "
                "always-in long/short, close->next-close causal, gross bps, "
                "both-era split (house rule)",
        "per_test": {k: {**v, **e} for k, v, e in rows},
        "robustness": grid_summary([(k, v) for k, v, _ in rows]),
    }
    print("L1 robustness:", cells["K5-L1"]["robustness"])

    # ---- K5-L2: linear regression slope trend grid (p961, 966-969, Table 21.6)
    rows2 = []
    for p in range(10, 251, 10):
        sig = [0] * n
        for i in range(n):
            sl = linreg_slope(C, p, i)
            if sl is None:
                continue
            sig[i] = 1 if sl > 0 else -1
        rows2.append((f"lrs{p}", eval_system(sig, C),
                      dict(zip(("pre", "post"), era_net(sig, C, dates)))))
    cells["K5-L2"] = {
        "claim": ("Kaufman p961-969/Table 21.6: linreg-slope trend triggers "
                  "sooner than MA; S&P robustness 28%, avg PF 1.19"),
        "test": "SPY daily 10y, slope period 10..250 step 10, always-in, "
                "causal, both-era split",
        "per_test": {k: {**v, **e} for k, v, e in rows2},
        "robustness": grid_summary([(k, v) for k, v, _ in rows2]),
    }
    print("L2 robustness:", cells["K5-L2"]["robustness"])

    # ---- K5-L3: 2-MA crossover grid (p984-987, Tables 21.10-21.11)
    rows3 = []
    for f in range(3, 22, 2):
        for g in range(10, 81, 5):
            if f >= g:
                continue
            fma = [None] * n
            gma = [None] * n
            fx = gx = 0.0
            for i in range(n):
                fx += C[i]
                gx += C[i]
                if i >= f:
                    fx -= C[i - f]
                if i >= g:
                    gx -= C[i - g]
                if i + 1 >= f:
                    fma[i] = fx / f
                if i + 1 >= g:
                    gma[i] = gx / g
            sig = [0] * n
            for i in range(n):
                if fma[i] is not None and gma[i] is not None:
                    sig[i] = 1 if fma[i] > gma[i] else -1
            rows3.append((f"x{f}_{g}", eval_system(sig, C),
                          dict(zip(("pre", "post"),
                                   era_net(sig, C, dates)))))
    cells["K5-L3"] = {
        "claim": ("Kaufman p984-987: 2-MA crossover avg profit = 62% of single "
                  "MA and 17% of LRS; S&P essentially 0% profitable combos "
                  "(Table 21.10: S&P PF 1.01, 1% prof tests)"),
        "test": "SPY daily 10y, fast 3..21 step 2 x slow 10..80 step 5 "
                "(139 valid combos), always-in, causal, both-era split",
        "robustness": grid_summary([(k, v) for k, v, _ in rows3]),
        "n_combos": len(rows3),
    }
    print("L3 robustness:", cells["K5-L3"]["robustness"])

    # ---- K5-L4: fast-trend fade timing (p950-951 worst-results method)
    # slow MA50 long-only context; fast MA6 trend as entry timing; flat else.
    # exp301 BETA-DISGUISE BAR: edge-vs-drift on own exposure days mandatory.
    P_SLOW, P_FAST = 50, 6
    slow_ok = [False] * n
    fast_up = [False] * n
    for i in range(n):
        ms = ma(C, P_SLOW, i)
        mf = ma(C, P_FAST, i)
        if ms is not None:
            slow_ok[i] = C[i] > ms
        if mf is not None:
            fast_up[i] = C[i] > mf
    sig_base = [0] * n
    for i in range(n):
        ms = ma(C, P_SLOW, i)
        if ms is not None:
            sig_base[i] = 1 if C[i] > ms else -1
    sig_fade = [0] * n
    for i in range(n):
        if slow_ok[i] and fast_up[i]:
            sig_fade[i] = 1
    base = eval_system(sig_base, C)
    fade = eval_system(sig_fade, C)
    fade_days = [i for i in range(n) if sig_fade[i] == 1]
    drift = sum((C[i + 1] / C[i] - 1.0) * 1e4 for i in fade_days
                if i + 1 < n)
    fade_net = fade.get("net_bps", 0.0)
    drift_per_day = bh_total / (n - 1)
    fade_pre, fade_post = era_net(sig_fade, C, dates)
    base_pre, base_post = era_net(sig_base, C, dates)
    cells["K5-L4"] = {
        "claim": ("Kaufman p950-951: short-term trends (1-11d) always LOSE on "
                  "noisy equity indices -> use fast trend as entry TIMING for "
                  "slow trend ('MA w/fade': PF 1.51->2.26, trades 212->72, "
                  "%prof 35->47 on NASDAQ)"),
        "test": (f"SPY daily 10y: slow MA{P_SLOW} long-context + fast MA{P_FAST} "
                 "up as timing filter (long/flat) vs plain MA50 always-in; "
                 "exposure-adjusted per-day return vs full-period drift per day "
                 "(exp301 BETA-DISGUISE BAR; long/flat net == exposure-drift by "
                 "construction, so the bar is per-day timing value)"),
        "base_ma50_alwaysin": {**base, "pre": base_pre, "post": base_post},
        "fade_variant": {**fade, "pre": fade_pre, "post": fade_post},
        "exposure_days": len(fade_days),
        "drift_on_exposure_bps": round(drift, 1),
        "fade_per_exposure_day_bps": round(fade_net / max(len(fade_days), 1),
                                           2),
        "full_drift_per_day_bps": round(drift_per_day, 2),
        "timing_value_per_day_bps": round(
            fade_net / max(len(fade_days), 1) - drift_per_day, 2),
    }
    print("L4:", {k: cells["K5-L4"][k] for k in
                  ("fade_variant", "timing_value_per_day_bps")})

    # ---- K5-L5: N-day breakout grid (p961, Table 21.7)
    rows5 = []
    for p in (20, 30, 40, 50, 60, 70, 80):
        sig = [0] * n
        prev = 0
        for i in range(n):
            if i < p:
                continue
            hh = max(H[i - p:i])
            ll = min(L[i - p:i])
            if C[i] > hh:
                prev = 1
            elif C[i] < ll:
                prev = -1
            sig[i] = prev
        rows5.append((f"bo{p}", eval_system(sig, C),
                      dict(zip(("pre", "post"), era_net(sig, C, dates)))))
    cells["K5-L5"] = {
        "claim": ("Kaufman p961/Table 21.7: N-day breakout reliable but high "
                  "risk; S&P best 58d PF 1.17, 38% prof tests"),
        "test": "SPY daily 10y, N 20..80, always-in breakout, causal, "
                "both-era split",
        "per_test": {k: {**v, **e} for k, v, e in rows5},
        "robustness": grid_summary([(k, v) for k, v, _ in rows5]),
    }
    print("L5 robustness:", cells["K5-L5"]["robustness"])

    # ---- K5-L6: price-shock audit (p971, p991-992)
    tr = [0.0] * n
    for i in range(1, n):
        tr[i] = max(H[i] - L[i], abs(C[i] - L[i - 1]),
                    abs(C[i] - H[i - 1]))
    shocks5 = []
    shocks35 = []
    for i in range(11, n):
        atr = sum(tr[i - 10:i]) / 10.0
        if atr <= 0:
            continue
        if H[i] - L[i] > 5.0 * atr:
            shocks5.append(i)
        if H[i] - L[i] > 3.5 * atr:
            shocks35.append(i)
    shockset35 = set(shocks35)
    use = shocks35 if len(shocks35) > len(shocks5) else shocks5
    shock_tag = "3.5x" if use is shocks35 else "5x"
    bh_shock = [((C[i + 1] / C[i] - 1.0) * 1e4) for i in use
                if i + 1 < n]
    sys_shock = [((1 if C[i] > ma(C, 50, i) else -1)
                  * (C[i + 1] / C[i] - 1.0) * 1e4) for i in use
                 if i + 1 < n and ma(C, 50, i) is not None]
    bh_next = [((C[i + 1] / C[i] - 1.0) * 1e4) for i in range(n - 1)]
    cells["K5-L6"] = {
        "claim": ("Kaufman p971/p991-992: price shocks (range > 5x avg-TR10; "
                  "3.5x for the shock list) consistently hurt trend systems; "
                  "if historic tests profited from >50% of shocks, BOTH "
                  "profits and risk are overestimated -> reverse them"),
        "test": f"SPY daily 10y shock census ({shock_tag} list primary if "
                "larger); next-day P/L of MA50 always-in trend system and "
                "buy-hold on shock days; % of shocks profitable vs the 50% bar",
        "n_shocks_5x": len(shocks5),
        "n_shocks_35x": len(shocks35),
        "census_used": shock_tag,
        "ma50_on_shocks": {
            "n": len(sys_shock),
            "sum_bps": round(sum(sys_shock), 1),
            "prof%": round(100.0 * sum(1 for x in sys_shock if x > 0)
                           / len(sys_shock), 1) if sys_shock else None,
            "avg_bps": round(sum(sys_shock) / len(sys_shock), 1)
            if sys_shock else None,
        },
        "buyhold_on_shocks": {
            "n": len(bh_shock),
            "sum_bps": round(sum(bh_shock), 1),
            "prof%": round(100.0 * sum(1 for x in bh_shock if x > 0)
                           / len(bh_shock), 1) if bh_shock else None,
            "avg_bps": round(sum(bh_shock) / len(bh_shock), 1)
            if bh_shock else None,
        },
        "all_days_bh_avg_bps": round(sum(bh_next) / len(bh_next), 1),
        "shock_example_dates": [dates[i] for i in use[-10:]],
    }
    print("L6:", cells["K5-L6"]["n_shocks_5x"], "shocks; ma50 prof%",
          cells["K5-L6"]["ma50_on_shocks"]["prof%"])

    # ---- K5-L7: Kaufman adjusted-returns bar applied to our grids (p943/945)
    grids = {}
    for key in ("K5-L1", "K5-L2", "K5-L3", "K5-L5"):
        grids[key] = cells[key]["robustness"]
    cells["K5-L7"] = {
        "claim": ("Kaufman p943/945: expectations = AVERAGE of all tests; "
                  "adjusted returns = avg - 1 SD (84% confidence); robust "
                  "system ~ 70% of tests profitable"),
        "test": "apply avg/-1SD/70% bars to b11 trend grids on SPY daily 10y",
        "grids": grids,
    }
    print("L7 grids:", json.dumps(grids, indent=1))

    out = {
        "meta": {
            "batch": "b11",
            "chapter": ("CH21 System Testing book p905-982 (PDF p925-1002) "
                        "zero-miss; doctrine-heavy chapter"),
            "baseline": "101t +6203.68 / 59.4% / dd -217.42 (EXACT, untouched)",
            "data": "SPY daily from spy_10y_5m.csv (10y), gross bps (no "
                    "costs) — Kaufman used $125/trade on NASDAQ",
            "buyhold_10y_bps": round(bh_total, 1),
            "buyhold_pre_2022_bps": bh_pre,
            "buyhold_post_2022_bps": bh_post,
            "impl_erratum": ("v1 eval_system applied UNsigned daily returns "
                             "(sign used only for segmentation) -> every "
                             "system returned buy-hold total; caught by "
                             "exp301 C1 INDICATOR CROSS-IMPLEMENTATION CHECK "
                             "(L1 vs L2 identical nets exposed it); fixed: "
                             "pl = s * ret"),
            "house_bars": ("scan-no-bake; exp301 BETA-DISGUISE BAR "
                           "(exposure-adjusted) on all long-exposure rules; "
                           "exp301 C3: daily-context claims must be tested on "
                           "engine-selected population before any gate talk"),
        },
        "cells": cells,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

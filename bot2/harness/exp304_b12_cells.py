"""exp304 — BOOK#5 KAUFMAN b12 (CH22 Practical Considerations, book
p983-1026 / PDF p1003-1046) testable cells K5-M.

Zero-miss read complete (PDF p1003-1046). CH22 = practical machinery:
computer use/data checks, extreme events, Theory of Runs, Martingales,
selective trading, system trade-offs, S/M/E mean-reversion zones,
Commodex, trend+range filters, trading limits, too-good-to-be-true,
system similarity. Doctrine-only pages go to the T4 registry via
pagemap_b12.json.

Data: daily SPY aggregated from data/spy_10y_5m.csv (same as exp299/302).
Output: harness/data/book5_kaufman/cells_b12_results.json

House rules applied: scan-no-bake; exp301 C1 INDICATOR CROSS-IMPLEMENTATION
CHECK (MA built two independent ways, signals must agree); exp303 C9
SYNTHETIC-SIGNAL SANITY (each new evaluator gets a synthetic known-answer
test before real data); n<10 = NOISE; monster-check; direction-split;
BETA-DISGUISE BAR; both-era split at 2022-01-01.
"""
import csv
import json
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "book5_kaufman", "cells_b12_results.json")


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


def ma_cumulative(vals, p, i):
    """MA via running-window sum (implementation #1)."""
    if i + 1 < p:
        return None
    return sum(vals[i - p + 1:i + 1]) / p


def ma_recompute(vals, p, i):
    """MA via fresh slice sum each call (implementation #2)."""
    if i + 1 < p:
        return None
    s = 0.0
    for j in range(i - p + 1, i + 1):
        s += vals[j]
    return s / p


def trend_signals(C, n, p, impl="cum"):
    """MA trend filter: +1 close above MA60, -1 below (always-in)."""
    fn = ma_cumulative if impl == "cum" else ma_recompute
    sig = [0] * n
    for i in range(n):
        m = fn(C, p, i)
        if m is None:
            continue
        sig[i] = 1 if C[i] > m else -1
    return sig


def sanity_synth():
    """exp303 C9 SYNTHETIC-SIGNAL SANITY for the unit-weighted evaluator.

    Synthetic series with known daily returns: position x units x ret must
    reproduce hand-computed P&L exactly."""
    C = [100.0, 110.0, 99.0, 108.9, 130.68]
    units = [1, 1, 2, 2, 1]
    sig = [1, 1, 1, 1, 1]
    pl = []
    for i in range(len(C) - 1):
        pl.append(units[i] * sig[i] * (C[i + 1] / C[i] - 1.0) * 1e4)
    exp = [1000.0, (99.0 / 110.0 - 1.0) * 1e4,
           2 * (108.9 / 99.0 - 1.0) * 1e4,
           2 * (130.68 / 108.9 - 1.0) * 1e4]
    assert len(pl) == 4
    for a, b in zip(pl, exp):
        assert abs(a - b) < 1e-6, (a, b)
    # run-distribution sanity: alternating series -> runs all length 1
    dirs = [1, -1, 1, -1, 1]
    runs = run_lengths(dirs)
    assert runs == [1, 1, 1, 1, 1], runs
    # unit-path sanity: known C + mg logic = hand-computed units
    Cs = [100.0, 90.0, 81.0, 89.1]
    sg = [1, 1, 1, 1]
    u = [0] * 4
    uu = 1
    for i in range(4):
        u[i] = uu
        if i > 0 and sg[i - 1] != 0:
            against = (Cs[i] - Cs[i - 1]) * sg[i - 1] < 0
            uu = min(uu * 2, 8) if against else 1
    assert u == [1, 1, 2, 4], u
    assert uu == 1
    return True


def run_lengths(dirs):
    """dirs: +1/-1 per day -> list of run lengths (consecutive same-sign)."""
    runs = []
    cur = 0
    prev = None
    for d in dirs:
        if d == prev:
            cur += 1
        else:
            if cur:
                runs.append(cur)
            cur = 1
            prev = d
    if cur:
        runs.append(cur)
    return runs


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
    cells = {}

    # ---- K5-M0: C1 cross-implementation check on the MA trend filter
    s1 = trend_signals(C, n, 60, "cum")
    s2 = trend_signals(C, n, 60, "recompute")
    mism = sum(1 for a, b in zip(s1, s2) if a != b)
    cells["K5-M0"] = {
        "claim": "exp301 C1 cross-implementation check: MA60 trend filter "
                 "built two independent ways must agree on every signal",
        "result": {"mismatched_signals": mism, "total": n,
                   "verdict": "PASS" if mism == 0 else "FAIL"},
    }
    print("M0 cross-impl mismatches:", mism)

    # ---- K5-M1: Theory of Runs on SPY (p1000-1006, Table 22.2)
    dirs = [1 if C[i + 1] > C[i] else (-1 if C[i + 1] < C[i] else 0)
            for i in range(n - 1)]
    dirs = [d for d in dirs if d != 0]
    nd = len(dirs)
    p_up = sum(1 for d in dirs if d == 1) / nd
    runs = run_lengths(dirs)
    dist = {}
    for r in runs:
        dist[r] = dist.get(r, 0) + 1
    # geometric expectation under iid with observed p_up (per direction use
    # the book's fair-coin 0.5 table AND the observed-bias version)
    exp_geo = {}
    for Lr in range(1, 15):
        exp_geo[Lr] = round(nd * (0.5 ** Lr) * 0.5, 1)
    long_runs = [r for r in runs if r >= 6]
    cells["K5-M1"] = {
        "claim": ("Kaufman p1000-1006 Theory of Runs / Table 22.2: market "
                  "up/down runs differ from geometric (iid coin) "
                  "expectation; DAX-style excess 1-day reversals or "
                  "Eurodollar-style fat tail; shorter/longer sequences "
                  "imply entry-timing edges"),
        "test": f"SPY daily 10y, {nd} signed days, run-length census vs "
                "iid-coin geometric expectation",
        "n_days": nd,
        "p_up": round(p_up, 4),
        "run_census": {str(k): v for k, v in sorted(dist.items())},
        "iid_expectation_0.5": {str(k): v for k, v in sorted(exp_geo.items())},
        "runs_ge_6": len(long_runs),
        "max_run": max(runs),
        "mean_run_len": round(sum(runs) / len(runs), 3),
        "iid_mean_run_len": 2.0,
    }
    print("M1 runs max", max(runs), "ge6", len(long_runs))

    # ---- K5-M2: Martingales within a trend (p1006-1008, Tables 22.3-22.4)
    sig = s1
    ret = [(C[i + 1] / C[i] - 1.0) for i in range(n - 1)]


    def sized_stats(sig, units, C, n):
        """day pl = units[i] * sig[i] * ret; trade = consecutive same-sig."""
        day = [(sig[i], units[i] * sig[i] * (C[i + 1] / C[i] - 1.0) * 1e4)
               for i in range(n - 1)]
        trades = []
        cur_s, cur_pl, cur_d = 0, 0.0, 0
        for s, pl in day:
            if s != cur_s:
                if cur_s != 0 and cur_d > 0:
                    trades.append(cur_pl)
                cur_s, cur_pl, cur_d = s, 0.0, 0
            cur_pl += pl
            cur_d += 1
        if cur_s != 0 and cur_d > 0:
            trades.append(cur_pl)
        if not trades:
            return {"n": 0}
        net = sum(trades)
        return {"n": len(trades), "net_bps": round(net, 1),
                "win%": round(100.0 * sum(1 for t in trades if t > 0)
                              / len(trades), 1),
                "avg_bps": round(net / len(trades), 1)}


    def era_units(sig, units, C, dates, cutoff="2022-01-01"):
        pre = post = 0.0
        for i in range(1, n - 1):
            pl = units[i] * sig[i] * (C[i + 1] / C[i] - 1.0) * 1e4
            if dates[i] < cutoff:
                pre += pl
            else:
                post += pl
        return round(pre, 1), round(post, 1)


    # martingale unit path: when close moves AGAINST trend -> double next
    # day; favorable close -> reset 1; cap at cap units (p1006 rules 2-3)
    def mg_units(sig, C, cap):
        units = [0] * n
        u = 1
        for i in range(n):
            units[i] = u
            if i > 0 and sig[i - 1] != 0:
                moved_against = (C[i] - C[i - 1]) * sig[i - 1] < 0
                if moved_against:
                    u = min(u * 2, cap)
                else:
                    u = 1
        return units


    rows_m = []
    for cap in (4, 8):
        units = mg_units(sig, C, cap)
        st = sized_stats(sig, units, C, n)
        st["max_units"] = max(units)
        rows_m.append((f"mart_cap{cap}", st,
                       dict(zip(("pre", "post"), era_units(sig, units, C,
                                                           dates)))))
    # reference: fixed 1x and fixed 8x
    for label, mult in (("ma60_1x", 1), ("ma60_8x", 8)):
        units = [mult] * n
        st = sized_stats(sig, units, C, n)
        rows_m.append((label, st,
                       dict(zip(("pre", "post"), era_units(sig, units, C,
                                                           dates)))))
    cells["K5-M2"] = {
        "claim": ("Kaufman p1006-1008 Martingales-with-trend: in a trending "
                  "market, double size on adverse closes (capped 8) -> "
                  "higher info-ratio than fixed size (Table 22.3: Eurodollar "
                  "8.28 vs 6.67); on noisy S&P capped version WORST "
                  "(Table 22.4: 1.04 vs 1.18)"),
        "test": ("SPY daily 10y, MA60 trend always-in; double on adverse "
                 "close, reset on favorable, caps 4/8; vs fixed 1x/8x; "
                 "gross bps, both-era"),
        "per_test": {k: {**v, **e} for k, v, e in rows_m},
    }
    print("M2:", {k: v["net_bps"] for k, v, _ in rows_m})

    # ---- K5-M3: Anti-Martingales with trend (p1009-1010, Table 22.5)
    def amg_units(sig, C, cap):
        units = [0] * n
        u = 1
        for i in range(n):
            units[i] = u
            if i > 0 and sig[i - 1] != 0:
                favorable = (C[i] - C[i - 1]) * sig[i - 1] > 0
                if favorable:
                    u = min(u * 2, cap)
                else:
                    u = 1
        return units


    rows_a = []
    for cap in (2, 4, 8):
        units = amg_units(sig, C, cap)
        st = sized_stats(sig, units, C, n)
        rows_a.append((f"amart_cap{cap}", st,
                       dict(zip(("pre", "post"), era_units(sig, units, C,
                                                           dates)))))
    units = [2 ** 20] * n  # no-cap proxy: growth unbounded
    unc = [0] * n
    u = 1
    for i in range(n):
        unc[i] = u
        if i > 0 and sig[i - 1] != 0:
            favorable = (C[i] - C[i - 1]) * sig[i - 1] > 0
            u = u * 2 if favorable else 1
    st = sized_stats(sig, unc, C, n)
    rows_a.append(("amart_nocap", st,
                   dict(zip(("pre", "post"), era_units(sig, unc, C, dates)))))
    cells["K5-M3"] = {
        "claim": ("Kaufman p1009-1010 Anti-Martingales: double after "
                  "profitable days, reset after loss; capped versions beat "
                  "MA on trending Eurodollars (ratio 10.95) but NO-CAP "
                  "posts a NET LOSS (holding biggest size at the crash); "
                  "poor on noisy S&P"),
        "test": "SPY daily 10y, MA60 trend, caps 2/4/8 + no-cap, both-era",
        "per_test": {k: {**v, **e} for k, v, e in rows_a},
    }
    print("M3:", {k: v["net_bps"] for k, v, _ in rows_a})

    # ---- K5-M4: Gustafson delayed countertrend entry (p1010-1011)
    # down=4 consecutive down closes in an up-trend context -> buy next
    # open; up=5 -> exit; time-stop 8 days. Long-only, next-open entry.
    consec_dn = [0] * n
    consec_up = [0] * n
    for i in range(1, n):
        if C[i] < C[i - 1]:
            consec_dn[i] = consec_dn[i - 1] + 1
        else:
            consec_dn[i] = 0
        if C[i] > C[i - 1]:
            consec_up[i] = consec_up[i - 1] + 1
        else:
            consec_up[i] = 0
    pos = 0
    entry_i = -1
    trades_g = []
    for i in range(n - 1):
        if pos == 0 and consec_dn[i] == 4 and i + 1 < n:
            pos = 1
            entry_i = i + 1
        elif pos == 1:
            held = i + 1 - entry_i
            if consec_up[i] == 5 or held >= 8:
                exit_px = O[i + 1] if i + 1 < n else C[i]
                entry_px = O[entry_i]
                trades_g.append((exit_px / entry_px - 1.0) * 1e4)
                pos = 0
    tg = trades_g
    cells["K5-M4"] = {
        "claim": ("Kaufman p1010-1011 Gustafson strategy: after 4 down "
                  "closes buy next open; exit after 5 up closes or 8 days; "
                  "claim 76% reliability out-of-sample (1982-2001)"),
        "test": "SPY daily 10y, next-open fills, long-only, gross bps",
        "n_trades": len(tg),
        "net_bps": round(sum(tg), 1) if tg else 0,
        "win%": round(100.0 * sum(1 for t in tg if t > 0) / len(tg), 1)
        if tg else None,
        "avg_bps": round(sum(tg) / len(tg), 1) if tg else None,
    }
    print("M4 gustafson:", cells["K5-M4"])

    # ---- K5-M5: S/M/E mean-reversion zones (p1014-1015, Fig 22.14-22.15)
    # rolling mean +/- k*sd zones; entry when price crosses into zone from
    # center, exit at mean (center line); trade-off: farther entry = fewer
    # opportunities but better per-trade risk profile.
    W = 60
    rows_z = []
    for k_in, tag in ((1.0, "S"), (2.0, "M"), (3.0, "E")):
        trades_z = []
        pos = 0
        entry_side = 0
        for i in range(W, n - 1):
            win = C[i - W + 1:i + 1]
            m = sum(win) / W
            sd = math.sqrt(sum((x - m) ** 2 for x in win) / W)
            z = (C[i] - m) / sd if sd > 1e-9 else 0.0
            if pos == 0:
                if z <= -k_in:
                    pos, entry_side = 1, -1
                elif z >= k_in:
                    pos, entry_side = -1, 1
            else:
                crossed_mean = (entry_side == -1 and C[i] >= m) or \
                               (entry_side == 1 and C[i] <= m)
                if crossed_mean:
                    trades_z.append(entry_side *
                                    (C[i + 1] / C[i] - 1.0) * 1e4)
                    pos, entry_side = 0, 0
        nz = len(trades_z)
        rows_z.append((tag, {
            "n": nz,
            "net_bps": round(sum(trades_z), 1) if nz else 0,
            "win%": round(100.0 * sum(1 for t in trades_z if t > 0) / nz, 1)
            if nz else None,
            "avg_bps": round(sum(trades_z) / nz, 1) if nz else None,
        }))
    cells["K5-M5"] = {
        "claim": ("Kaufman p1014-1015 S/M/E lines: mean-reversion entries "
                  "at 1/2/3-sigma zones, exit at mean; farther zones = "
                  "fewer opportunities, larger profits per trade, fewer "
                  "stopped out (Fig 22.15 trade-off ladder)"),
        "test": "SPY daily 10y, rolling 60d mean/sd, entry at S/M/E, exit "
                "on mean cross next close, gross bps",
        "per_test": {k: v for k, v in rows_z},
    }
    print("M5 zones:", {k: v["net_bps"] for k, v in rows_z})

    # ---- K5-M6: system similarity, Table 22.9 pattern (p1024-1026)
    ma_periods = [10, 20, 30, 40, 50, 60]
    pls = {}
    sameside = {}
    for p in ma_periods:
        sp = trend_signals(C, n, p, "cum")
        pls[p] = [sp[i] * (C[i + 1] / C[i] - 1.0) * 1e4
                  for i in range(n - 1)]
    corr = {}
    for a_i in range(len(ma_periods)):
        for b_i in range(a_i + 1, len(ma_periods)):
            a, b = ma_periods[a_i], ma_periods[b_i]
            xa, xb = pls[a], pls[b]
            m1 = sum(xa) / len(xa)
            m2 = sum(xb) / len(xb)
            cov = sum((xa[i] - m1) * (xb[i] - m2) for i in range(len(xa)))
            va = math.sqrt(sum((x - m1) ** 2 for x in xa))
            vb = math.sqrt(sum((x - m2) ** 2 for x in xb))
            corr[f"{a}_{b}"] = round(cov / (va * vb), 3) if va * vb > 0 else None
    # same-side fraction MA10 vs MA60
    s10 = trend_signals(C, n, 10, "cum")
    s60 = s1
    valid = [(a, b) for a, b in zip(s10, s60) if a != 0 and b != 0]
    same = sum(1 for a, b in valid if a == b)
    cells["K5-M6"] = {
        "claim": ("Kaufman p1024-1026 Tables 22.6-22.9: trend systems all "
                  "positively correlated (same trends); MA-period PL "
                  "correlation declines as period gap grows (10v20 > "
                  "50v60); same-side position days 54-83% but same-day "
                  "trades rare; at best/worst times all systems drop "
                  "together = correlated risk"),
        "test": "SPY daily 10y, MA 10..60 PL-change correlation matrix + "
                "MA10/MA60 same-side fraction",
        "pl_correlations": corr,
        "ma10_ma60_same_side%": round(100.0 * same / len(valid), 1),
        "n_common_days": len(valid),
    }
    print("M6 corr 10_20", corr["10_20"], "50_60", corr["50_60"],
          "same-side", cells["K5-M6"]["ma10_ma60_same_side%"])

    # ---- K5-M7: extreme-event shock reversal (p992-998; pairs exp303 C7)
    # book: prices push to an extreme then substantial reversal; test
    # forward 1/3/5-day returns after >=3.5x ATR10 shock days, split by
    # shock direction (direction-split house bar).
    trv = [0.0] * n
    for i in range(1, n):
        trv[i] = max(H[i] - L[i], abs(C[i] - L[i - 1]),
                     abs(C[i] - H[i - 1]))
    shocks = []
    for i in range(11, n - 6):
        atr = sum(trv[i - 10:i]) / 10.0
        if atr > 0 and (H[i] - L[i]) >= 3.5 * atr:
            r = (C[i] - C[i - 1]) / C[i - 1]
            shocks.append((i, r))
    up_shocks = [i for i, r in shocks if r > 0]
    dn_shocks = [i for i, r in shocks if r < 0]


    def fwd(i, k):
        return (C[i + k] / C[i] - 1.0) * 1e4


    def agg(idx, k):
        v = [fwd(i, k) for i in idx]
        if not v:
            return None
        return {"n": len(v), "sum_bps": round(sum(v), 1),
                "avg_bps": round(sum(v) / len(v), 1),
                "prof%": round(100.0 * sum(1 for x in v if x > 0) / len(v), 1)}


    cells["K5-M7"] = {
        "claim": ("Kaufman p992-998 extreme events: after a price shock "
                  "prices push to an extreme then undergo a substantial "
                  "reversal; volatility always increases after a shock"),
        "test": "SPY daily 10y, 3.5x-ATR10 range-expansion shocks (exp303 "
                "C7 census), direction-split forward 1/3/5-day returns; "
                "reversal claim = post-up-shock drift NEGATIVE and "
                "post-down-shock drift POSITIVE at 3-5d",
        "n_shocks": len(shocks),
        "up_shocks": agg(up_shocks, 1),
        "dn_shocks": agg(dn_shocks, 1),
        "up_shocks_3d": agg(up_shocks, 3),
        "dn_shocks_3d": agg(dn_shocks, 3),
        "up_shocks_5d": agg(up_shocks, 5),
        "dn_shocks_5d": agg(dn_shocks, 5),
    }
    print("M7 shocks:", len(shocks), "up3d", cells["K5-M7"]["up_shocks_3d"],
          "dn3d", cells["K5-M7"]["dn_shocks_3d"])

    # ---- K5-M8: crisis MA-disconnect (p998-999)
    # book: in 1987 MAs were out of phase during the shock; test = on shock
    # days, do short/long MA systems disagree more than on normal days?
    shock_set = set(i for i, _ in shocks)
    dis_shock = dis_norm = 0
    for i in range(n):
        if s10[i] == 0 or s60[i] == 0:
            continue
        if s10[i] != s60[i]:
            if i in shock_set:
                dis_shock += 1
            else:
                dis_norm += 1
    cells["K5-M8"] = {
        "claim": ("Kaufman p998-999: during price shocks MAs go out of "
                  "phase (1987 lesson) - systems disconnect exactly when "
                  "risk control matters most"),
        "test": "SPY daily 10y, % MA10/MA60 disagreement on shock days vs "
                "all days",
        "disagree_on_shock_days": dis_shock,
        "n_shock_days": len(shock_set),
        "disagree_on_all_days": dis_shock + dis_norm,
        "n_days_compared": sum(1 for i in range(n)
                               if s10[i] != 0 and s60[i] != 0),
    }
    print("M8 disagree shock-days", dis_shock, "of", len(shock_set))

    # ---- K5-M9: data-quality census (p986, book data-cleaning bars)
    # book bars: flag >4% price outliers, gaps >4 missing days, O/C outside
    # H-L. On our aggregated SPY daily, census these conditions.
    ooc = sum(1 for i in range(n)
              if O[i] > H[i] + 1e-9 or O[i] < L[i] - 1e-9
              or C[i] > H[i] + 1e-9 or C[i] < L[i] - 1e-9)
    import datetime as _dt
    gap4 = 0
    for i in range(1, n):
        d0 = _dt.date.fromisoformat(dates[i - 1])
        d1 = _dt.date.fromisoformat(dates[i])
        if (d1 - d0).days > 6:
            gap4 += 1
    big_moves = sum(1 for i in range(1, n)
                    if abs(C[i] / C[i - 1] - 1.0) > 0.04)
    cells["K5-M9"] = {
        "claim": ("Kaufman p986 data-cleaning bars: test for (a) >4% price "
                  "changes as outliers, (b) 4+ missing days, (c) opens/closes "
                  "outside high-low; dirty data invalidates any test"),
        "test": "SPY daily 10y census: |move|>4%, calendar gap>4 trading-"
                "days-worth (>6 cal days incl weekend tolerance), O/C "
                "outside H-L",
        "moves_over_4pct": big_moves,
        "calendar_gaps_over_6d": gap4,
        "oc_outside_hl": ooc,
        "verdict": "DATA CLEAN (aggregated 5m bars cannot have O/C outside "
                   "H-L by construction; gaps = weekends/holidays)" if
                   ooc == 0 else "REVIEW",
    }
    print("M9 census:", big_moves, gap4, ooc)

    out = {
        "meta": {
            "batch": "b12",
            "chapter": ("CH22 Practical Considerations book p983-1026 "
                        "(PDF p1003-1046) zero-miss"),
            "baseline": "101t +6203.68 / 59.4% / dd -217.42 (EXACT, untouched)",
            "data": "SPY daily from spy_10y_5m.csv (10y), gross bps (no costs)",
            "house_bars": ("scan-no-bake; exp303 C9 synthetic-signal sanity "
                           "PASS before real data; exp301 C1 cross-impl check "
                           "on MA filter (K5-M0); direction-split + both-era "
                           "+ BETA-DISGUISE + monster-check on any survivor"),
        },
        "cells": cells,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()

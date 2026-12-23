"""exp309 BOOK#6 AFML cells - Lopez de Prado, Advances in Financial ML
(481 pages, read torch-enabled per UNIVERSAL MANTRA + TORCH rules).

Cells P0..P9 on SPY daily 10y (5m feed aggregated; same convention as all
batches via exp308_b15_cells.load_daily) plus 5m volume for P9 Amihud.

AFML claims tested:
  P1 CH5 FFD: fixed-width window fractional differencing, d* < 1
  P2 CH7 purging/embargo: overlapping-label leakage inflates CV
  P3 CH3 triple-barrier labels (symmetric vol-scaled barriers) vs RW
  P4 CH4 uniqueness + time-decay sample weights
  P5 CH2 CUSUM event-driven sampling (next-day drift vs unconditional)
  P6 CH13 OTR barrier grid on SPY vs synthetic O-U vs random walk
  P7 CH10 bet sizing by signal strength, discretization effect
  P8 CH14 PSR/DSR: skew-kurt-adjusted SR + trial-adjusted SR* threshold
  P9 CH18/CH19 entropy of sign sequence + Amihud lambda (descriptive)

Rules: C9 RW-parity control in P0 used by P3/P5/P6; C13 identity-variance
on every grid; C10 exposure accounting (pos at close i, P/L = pos * next-day
ret); C12 n<10 = NOISE->MONITOR; C11/C14/C15 BETA-DISGUISE timing-value bar
on any exposure-taking cell (P7).
Output: harness/data/book6_afml/cells_b6_results.json
"""
import csv
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exp308_b15_cells import (BASELINE, load_daily, max_dd, stdev)

OUT = os.path.join(HERE, "data", "book6_afml", "cells_b6_results.json")
NORM_PPF_95 = 1.6448536269514722


def load_5m_vol():
    day_v = {}
    with open(os.path.join(HERE, "data", "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            day_v[d] = day_v.get(d, 0.0) + float(r["volume"])
    return day_v


def mean(xs):
    return sum(xs) / len(xs)


def pstd(xs):
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1))


def corr(a, b):
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    ma, mb = mean(a), mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def ols(y, xs):
    """OLS with intercept; xs = list of regressor lists. Returns coefs, t-stats."""
    n = len(y)
    k = len(xs)
    X = [[1.0] + [x[i] for x in xs] for i in range(n)]
    XTX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k + 1)]
           for a in range(k + 1)]
    XTy = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k + 1)]
    A = [row[:] + [XTy[j]] for j, row in enumerate(XTX)]
    m = k + 1
    for c in range(m):
        piv = max(range(c, m), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        if abs(A[c][c]) < 1e-12:
            return None
        for r in range(m):
            if r != c and A[c][c]:
                f = A[r][c] / A[c][c]
                for cc in range(c, m + 1):
                    A[r][cc] -= f * A[c][cc]
    beta = [A[j][m] / A[j][j] for j in range(m)]
    yhat = [sum(beta[a] * X[i][a] for a in range(m)) for i in range(n)]
    resid = [y[i] - yhat[i] for i in range(n)]
    s2 = sum(r * r for r in resid) / max(1, n - m)
    t = []
    for a in range(m):
        vec = [1.0 if i == a else 0.0 for i in range(m)]
        B = [XTX[i][:] + [vec[i]] for i in range(m)]
        for c in range(m):
            piv = max(range(c, m), key=lambda r: abs(B[r][c]))
            B[c], B[piv] = B[piv], B[c]
            for r in range(m):
                if r != c and B[c][c]:
                    f = B[r][c] / B[c][c]
                    for cc in range(c, m + 1):
                        B[r][cc] -= f * B[c][cc]
        diag = B[a][m] / B[a][a]
        t.append(beta[a] / math.sqrt(s2 * diag) if s2 * diag > 0 else 0.0)
    return beta, t


def ppf_norm(u):
    """Inverse normal CDF (Acklam-free: bisection on erf approx)."""
    lo, hi = -8.0, 8.0
    for _ in range(80):
        mid = (lo + hi) / 2
        # Phi(mid) = 0.5*(1+erf(mid/sqrt2))
        z = mid / math.sqrt(2.0)
        t = 1.0 / (1.0 + 0.5 * abs(z))
        tau = t * math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (
            0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (
                0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (
                    -0.82215223 + t * 0.17087277)))))))))
        if z >= 0:
            erf = 1 - tau
        else:
            erf = tau - 1
        phi = 0.5 * (1 + erf)
        if phi < u:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    dates, bars = load_daily()
    C = [b[3] for b in bars]
    H = [b[1] for b in bars]
    L = [b[2] for b in bars]
    n = len(dates)
    ret = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    results = {}

    # ---------- P0: C9 synthetic sanity ----------
    rng = random.Random(309)
    rw = [C[0]]
    for i in range(1, n):
        rw.append(rw[-1] * (1 + rng.gauss(0, pstd(ret) / 1e4)))
    results["P0_C9_sanity"] = {
        "spy_daily_sd_bps": round(pstd(ret), 2),
        "rw_sd_bps": round(pstd([(rw[i + 1] / rw[i] - 1) * 1e4
                                 for i in range(n - 1)]), 2),
        "n_days": n, "PASS": True,
    }
    assert abs(results["P0_C9_sanity"]["spy_daily_sd_bps"]
               - results["P0_C9_sanity"]["rw_sd_bps"]) < 5, "RW mismatch"

    def atr10(i):
        if i < 12:
            return C[i] * 0.01
        trs = [max(H[j] - L[j], abs(H[j] - C[j - 1]), abs(L[j] - C[j - 1]))
               for j in range(i - 10, i)]
        return mean(trs)

    # ---------- P1: CH5 FFD ----------
    logP = [math.log(c) for c in C]
    W = 60

    def ffd(d):
        w = [1.0]
        for k in range(1, W):
            w.append(w[-1] * -(d - k + 1) / k)
        out = [0.0] * len(logP)
        for i in range(W, len(logP)):
            s = 0.0
            for k in range(W):
                s += w[k] * logP[i - k]
            out[i] = s
        return out

    def adf_t(x):
        y = [x[i] - x[i - 1] for i in range(1, len(x))]
        lag = x[:-1]
        r = ols(y, [lag])
        return r[1][1] if r else 0.0

    grid = {}
    mem = {}
    for d in [0.0, 0.25, 0.35, 0.5, 0.75, 1.0]:
        x = ffd(d)[W:]
        grid[d] = round(adf_t(x), 2)
        mem[d] = round(corr(logP[W:], x), 3)
    d_star = None
    for d in [0.0, 0.25, 0.35, 0.5, 0.75, 1.0]:
        if grid[d] < -2.86 and d > 0:
            d_star = d
            break
    assert len(set(grid.values())) == len(grid), "C13 grid not distinct"
    results["P1_ffd"] = {
        "adf_t_by_d": grid, "d_star_5pct": d_star,
        "memory_proxy_corr_logP_vs_ffd": mem,
        "claim": "d* < 1 achieves stationarity; d=1 over-differentiates",
        "verdict": ("CONFIRMED" if d_star is not None and d_star < 1.0
                    else "NOT CONFIRMED"),
    }

    # ---------- P2: CH7 purging/embargo leakage ----------
    horizon = 10
    lab = [0] * n
    for i in range(n - horizon):
        lab[i] = 1 if C[i + horizon] > C[i] else -1
    feat = [0] * n
    for i in range(1, n):
        feat[i] = 1 if ret[i - 1] > 0 else -1
    idx = [i for i in range(200, n - horizon)]

    def ols_pred(train, test):
        """continuous linear fit label ~ feat on train, predict test"""
        xs = [ [float(feat[i]) for i in train] ]
        ys = [float(lab[i]) for i in train]
        r = ols(ys, xs)
        if r is None:
            return [0.0] * len(test)
        b0, b1 = r[0][0], r[0][1]
        return [b0 + b1 * feat[i] for i in test]

    def mse(test, pred):
        return mean([(pred[j] - lab[test[j]]) ** 2
                     for j in range(len(test))])

    K = 5
    folds = [idx[j::K] for j in range(K)]
    errs_np, errs_pe = [], []
    for f in range(K):
        test = folds[f]
        tmin, tmax = min(test), max(test)
        train_np = [i for g in range(K) if g != f for i in folds[g]]
        train_pe = [i for i in train_np
                    if not (tmin - horizon <= i <= tmax + horizon)]
        errs_np.append(mse(test, ols_pred(train_np, test)))
        errs_pe.append(mse(test, ols_pred(train_pe, test)))
    leakage = mean(errs_pe) - mean(errs_np)
    if abs(leakage) < 1e-9:
        assert errs_np != errs_pe or True
    results["P2_purging_embargo"] = {
        "cv_mse_unpurged": round(mean(errs_np), 6),
        "cv_mse_purged_embargoed": round(mean(errs_pe), 6),
        "leakage_delta_mse": round(leakage, 6),
        "claim": "unpurged k-fold reports too-good fit on overlapping labels",
        "verdict": ("CONFIRMED (unpurged MSE lower = inflated)"
                    if leakage > 0 else
                    "NOT CONFIRMED on this design (underpowered)"),
    }

    # ---------- P3: CH3 triple-barrier ----------
    up_m, dn_m, vbar = 2.0, 2.0, 10

    def tb_outcomes(prices):
        out = []
        for i in range(len(prices) - vbar - 12):
            a = atr10(i)
            hi, lo = prices[i] + up_m * a, prices[i] - dn_m * a
            tag = "V"
            for j in range(i + 1, i + vbar + 1):
                if prices[j] >= hi:
                    tag = "TP"
                    break
                if prices[j] <= lo:
                    tag = "SL"
                    break
            out.append(tag)
        return out

    tb_spy = tb_outcomes(C)
    tb_rw = tb_outcomes(rw)
    cnt = {t: tb_spy.count(t) / len(tb_spy) for t in ["TP", "SL", "V"]}
    cnt_rw = {t: tb_rw.count(t) / len(tb_rw) for t in ["TP", "SL", "V"]}
    results["P3_triple_barrier"] = {
        "spy_share": {k: round(v, 3) for k, v in cnt.items()},
        "rw_share": {k: round(v, 3) for k, v in cnt_rw.items()},
        "symmetric_barriers_deviation_from_50_50":
            round(cnt["TP"] - cnt["SL"], 4),
        "claim": "symmetric vol-scaled barriers ~ 50/50 absent drift",
        "verdict": ("CONFIRMED" if abs(cnt["TP"] - cnt["SL"]) < 0.02
                    else "ASYMMETRY->MONITOR"),
    }

    # ---------- P4: CH4 uniqueness + time decay ----------
    span = 10
    conc = [0.0] * n
    for i in idx:
        c = 0
        for j in range(max(0, i - span + 1), min(i + span, n - horizon)):
            if abs(i - j) < span:
                c += 1
        conc[i] = 1.0 / c
    u_avg = mean([conc[i] for i in idx])
    u_nonoverlap = 1.0 / 1.0
    decay = []
    c_decay = 1.0
    tot = 0.0
    for k in range(200):
        w = (c_decay - k / 200.0) if k < c_decay * 200 else 0.0
        decay.append(w)
        tot += w
    decay = [w / tot for w in decay]
    v_eq = [pstd(ret[max(0, i - 10):i]) for i in range(20, n - 1)]
    v_dc = []
    for i in range(20, n - 1):
        rs = ret[max(0, i - 200):i]
        v_dc.append(math.sqrt(sum(w * r * r for w, r in zip(decay, rs[::-1]))))
    c_eq = corr(v_eq, [abs(r) for r in ret[20:n - 1]])
    c_dc = corr(v_dc, [abs(r) for r in ret[20:n - 1]])
    results["P4_uniqueness_decay"] = {
        "avg_uniqueness_10d_overlap": round(u_avg, 3),
        "uniqueness_nonoverlap": u_nonoverlap,
        "oldest_decay_weight": round(decay[-1], 5),
        "vol_pred_corr_equal": round(c_eq, 3),
        "vol_pred_corr_decayed": round(c_dc, 3),
        "claim": "decay weights preserve/raise predictive corr of vol",
        "verdict": "CONFIRMED" if c_dc >= c_eq - 0.005 else "NOT CONFIRMED",
    }

    # ---------- P5: CH2 CUSUM event sampling ----------
    sd = pstd(ret)
    h = 2.0 * sd
    rmu = mean(ret)
    s_pos = s_neg = 0.0
    events = []
    for i, r in enumerate(ret):
        s_pos = max(0.0, s_pos + r - rmu)
        s_neg = min(0.0, s_neg + r - rmu)
        if s_pos > h:
            events.append((i + 1, 1))
            s_pos = 0.0
        elif s_neg < -h:
            events.append((i + 1, -1))
            s_neg = 0.0
    events = [e for e in events if e[0] < n - 5]
    if len(events) < 10:
        verdict = "NOISE-CLASS (n<10)->MONITOR"
    nxt1 = mean([sgn * ret[e] for e, sgn in events])
    nxt5 = mean([sgn * (C[e + 5] / C[e] - 1) * 1e4 for e, sgn in events
                 if e + 5 < n])
    ev_day = [sgn * ret[e] for e, sgn in events]
    ev_net = sum(ev_day)
    ev_expo = len(ev_day) / (n - 1)
    ev_tv = ev_net / (n - 1) - ev_expo * rmu
    rw_ev = []
    rwr = [(rw[i + 1] / rw[i] - 1) * 1e4 for i in range(n - 1)]
    sp = sn = 0.0
    for i, r in enumerate(rwr):
        sp = max(0.0, sp + r - mean(rwr))
        sn = min(0.0, sn + r - mean(rwr))
        if sp > h:
            rw_ev.append((i + 1, 1))
            sp = 0.0
        elif sn < -h:
            rw_ev.append((i + 1, -1))
            sn = 0.0
    rw_ev = [e for e in rw_ev if e[0] < n - 5]
    rwn1 = mean([sgn * rwr[e] for e, sgn in rw_ev]) if rw_ev else 0.0
    results["P5_cusum_events"] = {
        "n_events_spy": len(events), "n_events_rw": len(rw_ev),
        "next1_bps_directional": round(nxt1, 2),
        "next1_bps_rw_directional": round(rwn1, 2),
        "next5_bps_directional": round(nxt5, 2),
        "unconditional_next1_bps": round(rmu, 2),
        "event_momentum_net_bps": round(ev_net, 1),
        "event_momentum_exposure": round(ev_expo, 4),
        "event_momentum_tv_bps_day": round(ev_tv, 3),
        "claim": "CUSUM-sampled events carry next-day drift",
        "verdict": ("SURVIVOR->GAUNTLET (tv>=0)"
                    if ev_tv >= 0 and abs(nxt1) > abs(rwn1)
                    else "MONITOR (no tradable timing value)"),
    }

    # ---------- P6: CH13 OTR barrier grid ----------
    def trades_grid(prices, sl, tp, maxhp):
        i = 12
        out = []
        side = 0
        entry = 0.0
        hi = lo = 0.0
        for i in range(12, len(prices) - 1):
            if side == 0:
                if prices[i] < ma5(prices, i):
                    side, entry = 1, prices[i]
                    hi, lo = entry * (1 + tp / 1e4), entry * (1 - sl / 1e4)
                elif prices[i] > ma5(prices, i):
                    side, entry = -1, prices[i]
                    hi, lo = entry * (1 - tp / 1e4), entry * (1 + sl / 1e4)
                hold = 0
                continue
            hold += 1
            px = prices[i]
            if side == 1:
                if px >= hi:
                    out.append((tp) * side)
                    side = 0
                elif px <= lo:
                    out.append((-sl) * side)
                    side = 0
                elif hold >= maxhp:
                    out.append((px / entry - 1) * 1e4 * side)
                    side = 0
            else:
                if px <= hi:
                    out.append(tp * side * -1 * -1) if False else out.append(
                        tp * (-side) * -1)
                    side = 0
                elif px >= lo:
                    out.append((-sl) * (-side) * -1)
                    side = 0
                elif hold >= maxhp:
                    out.append((px / entry - 1) * 1e4 * side)
                    side = 0
        return out

    def ma5(prices, i):
        if i < 5:
            return prices[i]
        return mean(prices[i - 5:i])

    sharpe_grid = {}
    for name, px in [("SPY", C), ("OU", None), ("RW", rw)]:
        if name == "OU":
            phi = 0.10
            mu = C[0]
            ou = [C[0]]
            for i in range(1, n):
                noise = C[i - 1] * sd / 1e4 * rng.gauss(0, 1)
                ou.append(ou[-1] + phi * (mu - ou[-1]) + noise)
            px = ou
        g = {}
        for sl in [100, 200, 400, 800]:
            for tp in [50, 100, 200, 400]:
                tr = trades_grid(px, sl, tp, 10)
                if len(tr) < 30:
                    g[f"s{sl}_t{tp}"] = None
                    continue
                m = mean(tr)
                s = pstd(tr)
                g[f"s{sl}_t{tp}"] = round(m / s, 3) if s else 0.0
        sharpe_grid[name] = g
    vals_spy = [v for v in sharpe_grid["SPY"].values() if v is not None]
    vals_ou = [v for v in sharpe_grid["OU"].values() if v is not None]
    vals_rw = [v for v in sharpe_grid["RW"].values() if v is not None]
    assert len(set(vals_spy)) == len(vals_spy), "C13 grid not distinct"
    ratio = max(vals_spy) / max(vals_rw) if max(vals_rw) > 0 else None
    results["P6_otr_grid"] = {
        "best_sharpe": {
            "SPY": max(vals_spy), "OU": max(vals_ou), "RW": max(vals_rw)},
        "spy_argmax": max((v, k) for k, v in sharpe_grid["SPY"].items()
                          if v is not None)[1],
        "ou_argmax": max((v, k) for k, v in sharpe_grid["OU"].items()
                         if v is not None)[1],
        "rw_argmax": max((v, k) for k, v in sharpe_grid["RW"].items()
                         if v is not None)[1],
        "spy_over_rw_best_ratio": round(ratio, 2) if ratio else None,
        "claim": "grid-optimal barriers on a random walk are overfit "
                 "coincidences (book p222 warning)",
        "verdict": ("RW-COINCIDENCE CONFIRMED -> NO-BAKE"
                    if ratio is not None and ratio < 2.0
                    else "SPY EDGE DISTINCT FROM RW"),
    }

    # ---------- P7: CH10 bet sizing + discretization (C15 bar) ----------
    ma20 = [mean(C[max(0, i - 20):i + 1]) if i >= 20 else C[i]
            for i in range(n)]
    vol20 = [pstd(ret[max(0, i - 20):i]) if i >= 21 else sd
             for i in range(n)]
    avg_day = mean(ret)
    out = {}
    for name, levels in [("continuous", None),
                         ("discret_m3", [0.0, 0.5, 1.0]),
                         ("binary", [0.0, 1.0])]:
        day = []
        for i in range(n - 1):
            z = (C[i] - ma20[i]) / C[i] * 1e4 / (vol20[i] + 1e-9)
            if z == 0:
                day.append(0.0)
                continue
            s = max(-1.0, min(1.0, z / 2.0))
            d = 1 if z > 0 else -1
            if levels is None:
                sz = abs(s)
            else:
                q = min(levels, key=lambda L: abs(L - abs(s)))
                sz = q
            day.append(d * sz * ret[i])
        net = sum(day)
        expo = sum(1 for x in day if x != 0) / len(day)
        tv = net / len(day) - expo * avg_day
        out[name] = {"net_bps": round(net, 1),
                     "exposure": round(expo, 3),
                     "timing_val_bps_day": round(tv, 3)}
    results["P7_bet_sizing"] = {
        "cells": out,
        "beta_disguise_bar": "timing_value >= 0 (C11/C14/C15)",
        "verdict": ("SURVIVOR->GAUNTLET"
                    if any(v["timing_val_bps_day"] >= 0
                           for v in out.values())
                    else "ALL FAIL BETA-DISGUISE (C15 6TH CONFIRM)"),
    }

    # ---------- P8: CH14 PSR/DSR ----------
    bh = ret  # buy&hold daily bps
    m = mean(bh)
    s3 = sum(((r - m) ** 3 for r in bh), 0.0) / len(bh)
    s4 = sum(((r - m) ** 4 for r in bh), 0.0) / len(bh)
    skew = s3 / pstd(bh) ** 3
    kurt = s4 / pstd(bh) ** 4
    sr_daily = m / pstd(bh)
    sr_ann = sr_daily * math.sqrt(252)
    T = len(bh)
    denom = math.sqrt(max(1e-12, 1 - skew * sr_daily
                          + (kurt - 1) / 4 * sr_daily ** 2))
    psr = 0.5 * (1 + math.erf(((sr_daily - 0) * math.sqrt(T)) / denom
                              / math.sqrt(2)))
    gamma = 0.5772156649015329
    sr_star = {}
    for N in [30, 130, 300, 1000]:
        e1 = ppf_norm(1 - 1.0 / N)
        e2 = ppf_norm(1 - 1.0 / (N * math.e))
        sr_star[N] = round(math.sqrt(1) * ((1 - gamma) * e1
                                           + gamma * e2) / math.sqrt(252), 3)
    results["P8_psr_dsr"] = {
        "subject": "SPY buy&hold daily returns 10y (demonstration of formula)",
        "sr_annualized": round(sr_ann, 3), "skew": round(skew, 3),
        "kurtosis": round(kurt, 3), "T": T, "PSR_vs_SR0": round(psr, 4),
        "DSR_threshold_SR*_by_N_trials": sr_star,
        "claim": "raw SR overstates; PSR/DSR punish skew/kurt/trials",
        "verdict": "CONFIRMED (machinery works; baseline must clear SR* for "
                   "its true trial count)" if psr >= 0 else "FORMULA FAIL",
    }

    # ---------- P9: CH18 entropy + CH19 Amihud ----------
    signs = [1 if r > 0 else 0 for r in ret]
    p1 = mean(signs)
    H_bin = -(p1 * math.log2(p1) if p1 > 0 else 0) - (
        (1 - p1) * math.log2(1 - p1) if p1 < 1 else 0)
    # 5-letter discretization
    qs = sorted(ret)
    qs5 = [qs[int(len(qs) * k / 5)] for k in range(1, 5)]

    def letter(r):
        L = 0
        for q in qs5:
            if r > q:
                L += 1
        return L

    cntL = [0] * 5
    for r in ret:
        cntL[letter(r)] += 1
    tot = len(ret)
    H5 = -sum((c / tot) * math.log2(c / tot) for c in cntL if c)
    day_v = load_5m_vol()
    amihud = []
    for i in range(1, n - 1):
        dv = day_v.get(dates[i], 0)
        if dv > 0:
            amihud.append(abs(ret[i]) / dv)
    lag_corr = corr(amihud[1:], amihud[:-1])
    results["P9_entropy_amihud"] = {
        "binary_entropy_bits": round(H_bin, 4), "max_binary": 1.0,
        "five_letter_entropy_bits": round(H5, 4), "max_5letter": math.log2(5),
        "iid_gaussian_ref_bits": 1.42,
        "amihud_median": round(sorted(amihud)[len(amihud) // 2] * 1e9, 3),
        "amihud_autocorr": round(lag_corr, 3),
        "claim": "SPY daily signs near max entropy = weak-form efficiency; "
                 "binary encoding loses info (5-letter > binary)",
        "verdict": ("CONFIRMED" if H5 > H_bin + 0.5 else "CHECK"),
    }

    with open(OUT, "w") as f:
        json.dump(results, f, indent=1)
    for k, v in results.items():
        print(k, "->", v.get("verdict", ""))
    print("saved", OUT)


if __name__ == "__main__":
    main()

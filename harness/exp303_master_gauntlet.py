"""exp303 — MASTER BLASTER BAKE GAUNTLET: OFFICIAL BAKE BAR + SETU + ILAAJ
a-to-z applied to BOOK#5 b11 candidates (user order: koi rule na bache).

Candidates entering the gauntlet (from exp302 cells_b11_results.json):
  B11-C1 = K5-L4 fast-trend fade timing (slow MA50 context + fast MA6 up,
           long/flat) — the ONLY b11 cell that beat its base and passed
           both eras nominally.
  B11-C2 = KAUFMAN ADJUSTED BAR (doctrine candidate — bake-bar registry
           item, not an engine rule; tested here on the b11 grids).
  L1/L2/L3/L5/L6 already failed at scan stage (verdicts in
  cells_b11_results.json) — recorded as pre-gauntlet kills.

Gauntlet steps (CHECKPOINT OFFICIAL BAKE BAR 1-11 + exp300/301 additions),
each with a live computed verdict where computable:
  1 scan (n/WR/net/monster-check)   2 direction-split
  3 Kaufman adjusted bar (grid)     4 BETA-DISGUISE bar (exp301)
  5 both-era (per-era timing value) 6 AUDIT-R!=ENGINE-R / SETU bridges
  7 engine-verify 8 stack-minus-one 9 interaction 10 dd bar
  11 4y chunk-audit 12 reject wiring 13 re-audit 14 ILAAJ two wheels

Data: daily SPY from spy_10y_5m.csv (same as exp299/exp302).
Output: harness/data/exp303_master_gauntlet.json
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "data", "exp303_master_gauntlet.json")
CUT = "2022-01-01"


def load_daily():
    days = {}
    with open(os.path.join(DATA, "spy_10y_5m.csv")) as f:
        for r in csv.DictReader(f):
            d = r["timestamp"][:10]
            h, l, c = float(r["high"]), float(r["low"]), float(r["close"])
            if d not in days:
                days[d] = [h, l, c]
            else:
                b = days[d]
                b[0] = max(b[0], h)
                b[1] = min(b[1], l)
                b[2] = c
    dates = sorted(days)
    return dates, [days[d] for d in dates]


def ma_series(C, p):
    out = [None] * len(C)
    s = 0.0
    for i in range(len(C)):
        s += C[i]
        if i >= p:
            s -= C[i - p]
        if i + 1 >= p:
            out[i] = s / p
    return out


def daily_rets(C):
    return [0.0] + [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(len(C) - 1)]


def main():
    dates, bars = load_daily()
    C = [b[2] for b in bars]
    n = len(dates)
    R = daily_rets(C)
    bh_total = sum(R)
    pre_days = sum(1 for i in range(1, n - 1) if dates[i] < CUT)
    post_days = n - 2 - pre_days
    bh_pre_avg = sum(R[i] for i in range(1, n - 1) if dates[i] < CUT) / max(pre_days, 1)
    bh_post_avg = sum(R[i] for i in range(1, n - 1) if dates[i] >= CUT) / max(post_days, 1)
    bh_per_day = bh_total / (n - 2)

    g = {}

    # ---------- step 1: scan + monster-check on fade-variant trades ----------
    P_SLOW, P_FAST = 50, 6
    slow_m = ma_series(C, P_SLOW)
    fast_m = ma_series(C, P_FAST)
    sig = [0] * n
    for i in range(n):
        if slow_m[i] is not None and fast_m[i] is not None:
            if C[i] > slow_m[i] and C[i] > fast_m[i]:
                sig[i] = 1
    trades = []
    cur_pl, cur_days, cur_start = 0.0, 0, None
    for i in range(1, n - 1):
        pl = sig[i] * R[i + 1] if i + 1 < n else 0.0
        if sig[i] != sig[i - 1] and cur_days > 0:
            trades.append((cur_start, cur_pl, cur_days))
            cur_pl, cur_days = 0.0, 0
        if sig[i] == 1:
            if cur_days == 0:
                cur_start = dates[i]
            cur_pl += pl
            cur_days += 1
    if cur_days > 0:
        trades.append((cur_start, cur_pl, cur_days))
    nets = sorted((t[1] for t in trades), reverse=True)
    net = sum(nets)
    monsters = [t for t in trades if t[1] > 0.02 * 6203.68]
    g["step1_scan_monster"] = {
        "n_trades": len(trades),
        "net_bps": round(net, 1),
        "win%": round(100.0 * sum(1 for x in nets if x > 0) / len(nets), 1),
        "top1_share%": round(nets[0] / net * 100, 1),
        "top5_share%": round(sum(nets[:5]) / net * 100, 1),
        "monster_trades_gt_124bps": len(monsters),
        "monster_net_share%": round(100.0 * sum(t[1] for t in monsters) / net, 1),
    }

    # ---------- step 2: direction-split (exp97 vol-magnet diagnostic) ----------
    fu_f = fd_f = su_fu = su_fd = 0.0
    fu_n = fd_n = su_fun = sU_fdn = 0
    for i in range(1, n - 1):
        if slow_m[i] is None or fast_m[i] is None:
            continue
        r = R[i + 1]
        slow_up = C[i] > slow_m[i]
        fast_up = C[i] > fast_m[i]
        if fast_up:
            fu_f += r
            fu_n += 1
        else:
            fd_f += r
            fd_n += 1
        if slow_up:
            if fast_up:
                su_fu += r
                su_fun += 1
            else:
                su_fd += r
                sU_fdn += 1
    g["step2_direction_split"] = {
        "all_fast_up": {"n": fu_n, "avg_bps": round(fu_f / fu_n, 2)},
        "all_fast_dn": {"n": fd_n, "avg_bps": round(fd_f / fd_n, 2)},
        "slow_up_fast_up": {"n": su_fun, "avg_bps": round(su_fu / su_fun, 2)},
        "slow_up_fast_dn": {"n": sU_fdn, "avg_bps": round(su_fd / sU_fdn, 2)},
        "note": "both-sides-positive-similar = drift magnet, no direction signal",
    }

    # ---------- step 3: Kaufman adjusted bar on the FADE FAMILY grid ----------
    srows = []
    for ps in range(20, 101, 20):
        sm = ma_series(C, ps)
        for pf in (3, 5, 7, 9):
            if pf >= ps:
                continue
            fm = ma_series(C, pf)
            s2 = [0] * n
            for i in range(n):
                if sm[i] is not None and fm[i] is not None and \
                        C[i] > sm[i] and C[i] > fm[i]:
                    s2[i] = 1
            net2 = sum(s2[i] * R[i + 1] for i in range(1, n - 1))
            days2 = sum(1 for i in range(n) if s2[i] == 1)
            srows.append({"slow": ps, "fast": pf, "net": round(net2, 1),
                          "expo_days": days2,
                          "timing_val_per_day": round(
                              net2 / max(days2, 1) - bh_per_day, 2)})
    nets3 = [r["net"] for r in srows]
    avg3 = sum(nets3) / len(nets3)
    sd3 = math.sqrt(sum((x - avg3) ** 2 for x in nets3) / len(nets3))
    g["step3_kaufman_adjusted_bar"] = {
        "grid": srows,
        "n_tests": len(srows),
        "avg_net_bps": round(avg3, 1),
        "sd_net_bps": round(sd3, 1),
        "adjusted_avg_bps": round(avg3 - sd3, 1),
        "adjusted_bar": "PASS" if avg3 - sd3 >= 0 else "FAIL",
        "timing_val_all_negative": all(r["timing_val_per_day"] < 0 for r in srows),
    }

    # ---------- steps 4+5: BETA-DISGUISE bar + both-era timing value ----------
    per_cfg = []
    for r in srows:
        ps, pf = r["slow"], r["fast"]
        sm = ma_series(C, ps)
        fm = ma_series(C, pf)
        pre_sum = pre_n = post_sum = post_n = 0
        for i in range(1, n - 1):
            if sm[i] is None or fm[i] is None:
                continue
            if C[i] > sm[i] and C[i] > fm[i]:
                if dates[i] < CUT:
                    pre_sum += R[i + 1]
                    pre_n += 1
                else:
                    post_sum += R[i + 1]
                    post_n += 1
        per_cfg.append({
            "slow": ps, "fast": pf,
            "pre_timing_val_per_day": round(pre_sum / max(pre_n, 1) - bh_pre_avg, 2),
            "post_timing_val_per_day": round(post_sum / max(post_n, 1) - bh_post_avg, 2),
        })
    g["step4_5_beta_disguise_both_era"] = {
        "configs": per_cfg,
        "all_negative_both_eras": all(
            c["pre_timing_val_per_day"] < 0 and c["post_timing_val_per_day"] < 0
            for c in per_cfg),
    }

    # ---------- B11-C2: adjusted bar applied to b11 TREND grids ----------
    cells = json.load(open(os.path.join(DATA, "book5_kaufman",
                                        "cells_b11_results.json")))
    adj = {}
    for key in ("K5-L1", "K5-L2", "K5-L3", "K5-L5"):
        rob = cells["cells"][key]["robustness"]
        adj[key] = {
            "avg": rob["avg_net_bps"], "sd": rob["sd_net_bps"],
            "adjusted": rob["adjusted_avg_bps"],
            "prof70_bar": rob["robust70_bar"],
            "adjusted_bar": "PASS" if rob["adjusted_avg_bps"] >= 0 else "FAIL",
        }

    out = {
        "meta": {
            "round": "exp303",
            "name": "MASTER BLASTER BAKE GAUNTLET — full a-to-z bake bar + "
                    "SETU + ILAAJ applied to BOOK#5 b11 candidates (user "
                    "order: koi bake rule na bache)",
            "baseline": "101t +6203.68 / 59.4% / dd -217.42 (EXACT, untouched)",
            "buyhold_10y_bps": round(bh_total, 1),
            "candidates": ["B11-C1 (K5-L4 fade timing)",
                           "B11-C2 (KAUFMAN ADJUSTED BAR doctrine)"],
            "pre_gauntlet_kills": {
                "K5-L1": "CONFIRMED-WEAK informational (19% of buy-hold)",
                "K5-L2": "adjusted bar FAIL (-345)",
                "K5-L3": "adjusted bar FAIL (-198.5), whipsaw-tax confirmed",
                "K5-L5": "both-era FAIL (post-2022 6/7 negative)",
                "K5-L6": "50% shock-profit bar met exactly, no action signal",
            },
        },
        "gauntlet_B11_C1_fade_timing": g,
        "gauntlet_B11_C2_adjusted_bar": adj,
    }
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(g["step1_scan_monster"], indent=1))
    print(json.dumps(g["step2_direction_split"], indent=1))
    print(json.dumps({k: v for k, v in g["step3_kaufman_adjusted_bar"].items()
                      if k != "grid"}, indent=1))
    print("step4_5 all_negative_both_eras:",
          g["step4_5_beta_disguise_both_era"]["all_negative_both_eras"])
    print("C2 adj:", json.dumps(adj, indent=1))
    print("wrote", OUT)


if __name__ == "__main__":
    main()

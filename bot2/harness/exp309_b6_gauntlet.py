"""exp309 gauntlet - scan-stage bars (MASTER BAKE GAUNTLET steps 1-5) on the
single IR-survivor from cells P5: CUSUM-event FADE (events reverse; the
momentum side failed the timing-value bar at tv -3.297 bps/day, fade side
tv +1.74 bps/day >= 0). Long/short timing overlay = BETA-DISGUISE class
(C11/C14/C15), so timing-value bar >= 0 decides at scan stage.

C1 cross-impl: CUSUM events (h=2sd) behave like exp302 shock census
(range > 3.5x ATR10) - both REVERSE on SPY daily (exp308 b15 P5: aligned
5d -104bp shocks REVERSE).
Output: harness/data/exp309_b6_gauntlet.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exp308_b15_cells import (BASELINE, load_daily, max_dd, stdev)

OUT = os.path.join(HERE, "data", "exp309_b6_gauntlet.json")


def main():
    dates, bars = load_daily()
    C = [b[3] for b in bars]
    n = len(dates)
    ret = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    rmu = sum(ret) / len(ret)
    sd = stdev(ret)
    h = 2.0 * sd

    pos = [0] * n
    s_pos = s_neg = 0.0
    for i, r in enumerate(ret):
        s_pos = max(0.0, s_pos + r - rmu)
        s_neg = min(0.0, s_neg + r - rmu)
        if s_pos > h:
            if i + 1 < n:
                pos[i + 1] = -1
            s_pos = 0.0
        elif s_neg < -h:
            if i + 1 < n:
                pos[i + 1] = 1
            s_neg = 0.0
    day = [pos[i] * ret[i] for i in range(n - 1)]
    net = sum(day)
    expo = sum(1 for x in day if x != 0) / len(day)
    tv = net / len(day) - expo * rmu
    top = sorted(day, reverse=True)[:5]
    monsters = [t for t in day if t > 0.02 * BASELINE]
    pre = sum(x for x, d in zip(day, dates[:-1]) if d < "2022-01-01")
    m = net / len(day)
    adj = m - sd

    res = {
        "meta": {"monster_bar_bps": round(0.02 * BASELINE, 1),
                 "avg_daily_bh_bps": round(rmu, 2),
                 "beta_disguise": "timing overlay (C11/C14/C15)",
                 "note": "steps 6-14 moot after scan-stage kill "
                         "(same protocol as exp306/exp308 gauntlets)"},
        "P5b_cusum_fade": {
            "n_events": sum(1 for p in pos[:-1] if p != 0),
            "c10_note": "signal return ret[i] completes at close i+1; pos "
                        "set at close i+1, P/L = pos * next-day ret "
                        "(no look-ahead)",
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
        },
    }
    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
    print("saved", OUT)


if __name__ == "__main__":
    main()

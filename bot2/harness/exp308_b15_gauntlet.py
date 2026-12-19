"""exp308 gauntlet - scan-stage bars (MASTER BAKE GAUNTLET steps 1-5) on the
b15 IR-survivors from cells P6 (adaptive-MA family vs fixed MA60):
  mcginley60 (IR 0.268) and kama_er20 (IR 0.209) beat ma60_fixed (IR 0.058)
All are long/short trend overlays = BETA-DISGUISE class (C11/C14/C15,
4x-confirmed), so timing-value bar >= 0 decides at scan stage.
Output: harness/data/exp308_b15_gauntlet.json
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exp308_b15_cells import (BASELINE, load_daily, ma_cum, max_dd,
                              mcginley_series, kama_series)

OUT = os.path.join(HERE, "data", "exp308_b15_gauntlet.json")


def main():
    dates, bars = load_daily()
    C = [b[3] for b in bars]
    n = len(dates)
    ret = [(C[i + 1] / C[i] - 1.0) * 1e4 for i in range(n - 1)]
    avg_day = sum(ret) / len(ret)
    out = {"meta": {"monster_bar_bps": round(0.02 * BASELINE, 1),
                    "avg_daily_bh_bps": round(avg_day, 2),
                    "beta_disguise": "4x-confirmed class (C11/C14/C15)",
                    "note": "steps 6-14 moot after scan-stage kill (same "
                            "protocol as exp306 gauntlet)"}}

    def trend_pos(series):
        return [1 if C[i] > series[i] else -1 for i in range(n)]

    pos60 = trend_pos([ma_cum(C, 60, i) if i >= 59 else C[i]
                       for i in range(n)])
    pos_mcd = trend_pos(mcginley_series(C, 60))
    pos_k20 = trend_pos(kama_series(C, 20, 2, 30))

    def bars(pos, tag):
        day = [pos[i] * ret[i] for i in range(n - 1)]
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

    bars(pos60, "ref_ma60_fixed")
    bars(pos_mcd, "P6_mcginley60")
    bars(pos_k20, "P6_kama_er20")

    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()

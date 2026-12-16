"""EXP361 — 17-year honest vol-regime validation (ODX 2010-2015 out-of-sample).

Premise checks on 2010-2015 ODX feats (never seen by any fitted overlay):
  P1: strad1 -> next-day |return| link (lev-scale overlay ka base) OOS hold karta hai?
  P2: median strad1 (dte1==1) 2010-15 vs 2016-23 — scale factor stable?
  P3: al_hot premise (high-IV day ke baad edge shift) daily proxy pe OOS kya kehta hai?

Usage: python3 harness/exp361_regime_oos.py
Output: harness/data/exp361_regime_oos.json + stdout report.
"""
import json
import gzip
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEATS = os.path.join(REPO, "harness", "data", "spy_odx_eod_feats.json.gz")
OUT = os.path.join(REPO, "harness", "data", "exp361_regime_oos.json")


def main():
    feats = json.load(gzip.open(FEATS, "rt"))
    days = sorted(k for k in feats if k >= "2010-01-01" and k <= "2023-12-31")
    spots = {k: feats[k]["spot"] for k in days}
    nxt = {days[i]: days[i + 1] for i in range(len(days) - 1)}

    rows = []
    for d in days:
        if d not in nxt:
            continue
        ret = (spots[nxt[d]] / spots[d]) - 1.0
        f = feats[d]
        rows.append({
            "date": d, "era": "2010-15" if d < "2016-01-01" else "2016-23",
            "strad1": f["strad1"], "iv1": f.get("iv1"), "dte1": f["dte1"],
            "abs_ret": abs(ret), "ret": ret,
        })

    def med(xs):
        xs = sorted(xs)
        return xs[len(xs) // 2] if xs else None

    res = {"n_days": len(rows), "eras": {}}

    # P2: median strad1 (dte1==1) per era
    for era in ("2010-15", "2016-23"):
        sub = [r for r in rows if r["era"] == era and r["dte1"] == 1]
        allsub = [r for r in rows if r["era"] == era]
        res["eras"][era] = {
            "n": len(allsub),
            "n_dte1": len(sub),
            "median_strad1_dte1": med([r["strad1"] for r in sub]),
            "median_strad1_all": med([r["strad1"] for r in allsub]),
        }
    m_a = res["eras"]["2010-15"]["median_strad1_dte1"]
    m_b = res["eras"]["2016-23"]["median_strad1_dte1"]
    res["P2_scale_ratio_1015_over_1623"] = round(m_a / m_b, 4) if m_a and m_b else None

    # P1: strad1 tercile -> next-day |ret| (per era, OOS for 2010-15)
    for era in ("2010-15", "2016-23"):
        sub = sorted([r for r in rows if r["era"] == era], key=lambda r: r["strad1"])
        n = len(sub)
        ter = {}
        for ti, lo, hi in ((0, 0, n // 3), (1, n // 3, 2 * n // 3), (2, 2 * n // 3, n)):
            chunk = sub[lo:hi]
            ter["T%d" % (ti + 1)] = {
                "strad1_med": med([r["strad1"] for r in chunk]),
                "absret_med_pct": round(100 * med([r["abs_ret"] for r in chunk]), 3),
                "up_share": round(sum(1 for r in chunk if r["ret"] > 0) / len(chunk), 3),
            }
        res["eras"][era]["P1_strad1_terciles"] = ter

    # P3: high-IV day (strad1 top-tercile) ke agle-din continuation vs reversal, per era
    for era in ("2010-15", "2016-23"):
        sub = sorted([r for r in rows if r["era"] == era], key=lambda r: r["strad1"])
        top = sub[2 * len(sub) // 3:]
        bot = sub[:len(sub) // 3]
        res["eras"][era]["P3_hot_cold"] = {
            "hot_up_share": round(sum(1 for r in top if r["ret"] > 0) / len(top), 3),
            "cold_up_share": round(sum(1 for r in bot if r["ret"] > 0) / len(bot), 3),
            "hot_absret_med_pct": round(100 * med([r["abs_ret"] for r in top]), 3),
            "cold_absret_med_pct": round(100 * med([r["abs_ret"] for r in bot]), 3),
        }

    with open(OUT, "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()

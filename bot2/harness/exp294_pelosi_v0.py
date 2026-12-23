#!/usr/bin/env python3
"""exp294: PELOSI-AXIS v0 (team-member 'pelosi' ka pehla tested roop).

Route: efts.senate.gov DNS-blocked sandbox me — user-ne alternate-source order
diya. Proxy-punch sandbox-rule violation hai, isliye LEGAL alternate route:
haijiang666/Pelosi_following (GitHub raw reachable) — parsed Pelosi PTR trades
+ options + disclosure dates (2023-01..2026-01, 15 filings). Raw committed:
harness/data/pelosi/.

EX-ANTE RULE: signal = disclosure_date (jis din public ne PTR dekha), transaction
date NAHI (lag ~20-30 din, us waqt info public nahi thi — exp286 hindsight rule).

Arms (pre-registered, 5 = family, Bonferroni |z|>=2.8):
  P1 equity_buy_disc   PTR-day with >=1 equity purchase disclosed
  P2 equity_sell_disc  PTR-day with >=1 equity sale disclosed
  P3 opt_call_disc     PTR-day with >=1 call purchase disclosed
  P4 opt_put_disc      PTR-day with >=1 put purchase disclosed
  P5 any_disc          koi bhi Pelosi PTR disclosure day
Fuel = forward SPY r1/r3/r5 (10y chunks; Pelosi window 2023-2026 subset).
CAVEAT: window sirf 2023-2026 (~4 saal), n chhota — v0 descriptive + gate phir
bhi lagu (low power documented).
"""
import csv, glob, json, math, os, statistics
from datetime import datetime, timedelta

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
OUT = os.path.join(HERE, "data", "exp294_pelosi_v0.json")


def naive(dt):
    return dt if dt.tzinfo is None else dt.replace(tzinfo=None)


def dst_offset_utc(d):
    def nth_sun(year, month, n):
        d0 = datetime(year, month, 1)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    return -4 if nth_sun(d.year, 3, 2) + timedelta(hours=2) <= d < nth_sun(d.year, 11, 1) + timedelta(hours=6) else -5


def main():
    t = pd.read_parquet("/tmp/pf_trades.parquet")
    o = pd.read_parquet("/tmp/pf_options.parquet")
    t["disclosure_date"] = pd.to_datetime(t["disclosure_date"]).dt.strftime("%Y-%m-%d")
    o["disclosure_date"] = pd.to_datetime(o["disclosure_date"]).dt.strftime("%Y-%m-%d")

    def days(df, actions, asset):
        m = df["asset_class"].eq(asset) & df["action"].isin(actions)
        return set(df.loc[m, "disclosure_date"])

    arms = {
        "P1_equity_buy_disc": days(t, {"purchase"}, "equity"),
        "P2_equity_sell_disc": days(t, {"sale"}, "equity"),
        "P3_opt_call_disc": days(o[(o["option_type"] == "call") & (o["action"] == "purchase")], {"purchase"}, "option"),
        "P4_opt_put_disc": days(o[(o["option_type"] == "put") & (o["action"] == "purchase")], {"purchase"}, "option"),
        "P5_any_disc": set(t["disclosure_date"]) | set(o["disclosure_date"]),
    }

    daily_close = {}
    for path in CHUNKS:
        for row in csv.DictReader(open(path)):
            ts = datetime.fromisoformat(row["timestamp"])
            if ts.tzinfo is not None:
                ts = naive(ts)
            local = ts + timedelta(hours=dst_offset_utc(ts))
            daily_close[local.strftime("%Y-%m-%d")] = float(row["close"])
    days_all = sorted(daily_close)
    fwd = {}
    for i, dy in enumerate(days_all):
        fwd[dy] = {}
        for n in (1, 3, 5):
            if i + n < len(days_all):
                fwd[dy][f"r{n}"] = (daily_close[days_all[i + n]] / daily_close[dy] - 1.0) * 100.0

    out = {"exp": "exp294", "idea": "pelosi-axis v0: PTR disclosure-day screen",
           "window": "pelosi PTR 2023-01..2026-01 (15 filings; 35 equity + 14 options trades)",
           "disclosure_days_total": len(arms["P5_any_disc"]), "signals": {}}
    for name, dset in arms.items():
        rows = [(dy, fwd[dy]["r1"], fwd[dy].get("r3"), fwd[dy].get("r5"))
                for dy in sorted(dset) if "r1" in fwd.get(dy, {})]
        if not rows:
            out["signals"][name] = {"n": 0}
            print(name, "n=0")
            continue
        r1s = [r[1] for r in rows]
        mu, sd = statistics.mean(r1s), statistics.pstdev(r1s)
        pre = [r for r in rows if r[0] < "2024-07-01"]
        post = [r for r in rows if r[0] >= "2024-07-01"]
        s = {"n": len(rows),
             "days": [r[0] for r in rows],
             "avg_r1": round(mu, 4),
             "z_r1": round(sum(r1s) / (sd * math.sqrt(len(r1s))), 2) if sd else None,
             "neg_pct": round(100.0 * sum(1 for x in r1s if x < 0) / len(r1s), 1),
             "avg_r3": round(statistics.mean([r[2] for r in rows if r[2] is not None]), 4) if any(r[2] is not None for r in rows) else None,
             "avg_r5": round(statistics.mean([r[3] for r in rows if r[3] is not None]), 4) if any(r[3] is not None for r in rows) else None,
             "splitA_n": len(pre), "splitA_avg": round(statistics.mean([r[1] for r in pre]), 4) if pre else None,
             "splitB_n": len(post), "splitB_avg": round(statistics.mean([r[1] for r in post]), 4) if post else None,
             "put_prem_8x_th1p2": round(sum(8.0 * (-r1) - 1.2 for r1 in r1s), 1),
             "call_prem_8x_th1p2": round(sum(8.0 * r1 - 1.2 for r1 in r1s), 1)}
        out["signals"][name] = s
        print(name, s)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""exp430 (BOT 2): 12y EOD verify — straddle family on REAL EOD premiums, 2015-2026.

2023 1-min scan (exp429) sirf 1 saal tha. Ab 12 saal (2,248 din) EOD data pe:
  E1: overnight SHORT ATM straddle (enter close D, exit close D+1, front-month)
  E2: overnight LONG ATM straddle (inverse)
  E3: SHORT OTM strangle (+/-200 pts) overnight
  E4: expiry-day vs non-expiry split (short straddle)
Pre-registered, full India costs. Overnight = EOD-data limitation (honest note).
"""
import glob
import json
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EOD_DIR = os.path.join(HERE, "data", "india_eod_options")
LOT = 15
BROK = 20.0
EXCH = 0.0005
STT_SELL = 0.000625
GST = 0.18
SYMBOL = "BANKNIFTY"


def costs(prem_in, prem_out, legs=2):
    buy = BROK + EXCH * prem_in
    sell = BROK + EXCH * prem_out + STT_SELL * prem_out
    return legs * (buy + sell) * (1 + GST) / legs * legs


def main():
    daily = pd.read_csv(os.path.join(HERE, "..", "..", "harness", "data",
                                     "banknifty_daily_2007_2026_yahoo.csv"))
    daily["date"] = pd.to_datetime(daily["timestamp"]).dt.date
    spot = daily.set_index("date")["close"]
    rows = []
    for fp in sorted(glob.glob(os.path.join(EOD_DIR, "*", "banknifty_eod_*.csv.gz"))):
        df = pd.read_csv(fp)
        df = df[df["symbol"] == SYMBOL]
        df["expiry_dt"] = pd.to_datetime(df["expiry"], format="mixed", dayfirst=True).dt.date
        rows.append(df)
    df = pd.concat(rows)
    df["strike"] = pd.to_numeric(df["strike"])
    df["date"] = pd.to_datetime(df["date"]).dt.date
    days = sorted(df["date"].unique())
    groups = {d: g for d, g in df.groupby("date")}
    res = {"E1_short_straddle": [], "E2_long_straddle": [], "E3_short_strangle": [],
           "E4_expiry_split": {"expiry": [], "non_expiry": []}}
    for i in range(len(days) - 1):
        d, dn = days[i], days[i + 1]
        gd = groups.get(d)
        gn = groups.get(dn)
        if gd.empty or gn.empty or d not in spot.index or dn not in spot.index:
            continue
        exps = sorted(gd["expiry_dt"].unique())
        if not exps:
            continue
        front = min(e for e in exps if e >= d)
        gdf = gd[gd["expiry_dt"] == front]
        gnf = gn[gn["expiry_dt"] == front]
        if gnf.empty:
            gnf = gn[gn["expiry_dt"] == min(gn["expiry_dt"].unique())]
            if gnf["expiry_dt"].iloc[0] != front:
                continue
        spot_close = spot[d]
        strikes = sorted(gdf["strike"].unique())
        if not strikes:
            continue
        atm = min(strikes, key=lambda s: abs(s - spot_close))
        try:
            ce_d = gdf[(gdf["strike"] == atm) & (gdf["cp"] == "CE")]["close"].iloc[0]
            pe_d = gdf[(gdf["strike"] == atm) & (gdf["cp"] == "PE")]["close"].iloc[0]
            ce_n = gnf[(gnf["strike"] == atm) & (gnf["cp"] == "CE")]["close"].iloc[0]
            pe_n = gnf[(gnf["strike"] == atm) & (gnf["cp"] == "PE")]["close"].iloc[0]
        except IndexError:
            continue
        prems_d, prems_n = ce_d + pe_d, ce_n + pe_n
        c = (2 * BROK + EXCH * (prems_d + prems_n) + STT_SELL * prems_n) * (1 + GST)
        pnl_short = LOT * (prems_d - prems_n) - c
        res["E1_short_straddle"].append({"d": str(d), "pnl": pnl_short,
                                         "exp_day": d == front})
        res["E2_long_straddle"].append({"d": str(d), "pnl": -pnl_short})
        otms = [s for s in strikes if abs(s - atm) >= 200]
        if otms:
            up = min((s for s in otms if s > atm), default=None)
            dn_s = max((s for s in otms if s < atm), default=None)
            if up and dn_s:
                try:
                    cu_d = gdf[(gdf["strike"] == up) & (gdf["cp"] == "CE")]["close"].iloc[0]
                    pu_d = gdf[(gdf["strike"] == dn_s) & (gdf["cp"] == "PE")]["close"].iloc[0]
                    cu_n = gnf[(gnf["strike"] == up) & (gnf["cp"] == "CE")]["close"].iloc[0]
                    pu_n = gnf[(gnf["strike"] == dn_s) & (gnf["cp"] == "PE")]["close"].iloc[0]
                    prems_d2, prems_n2 = cu_d + pu_d, cu_n + pu_n
                    c2 = (2 * BROK + EXCH * (prems_d2 + prems_n2) + STT_SELL * prems_n2) * (1 + GST)
                    res["E3_short_strangle"].append(LOT * (prems_d2 - prems_n2) - c2)
                except IndexError:
                    pass
    out = {}
    for k in ("E1", "E2", "E3"):
        key = [x for x in res if x.startswith(k)][0]
        v = res[key]
        if not v:
            continue
        s = pd.Series([x["pnl"] if isinstance(x, dict) else x for x in v])
        out[key] = {"n": len(s), "total_rs": round(s.sum(), 2), "avg_rs": round(s.mean(), 2),
                    "wr": round((s > 0).mean(), 3), "min_rs": round(s.min(), 2), "max_rs": round(s.max(), 2),
                    "p5": round(s.quantile(0.05), 2)}
    e1 = pd.Series([x["pnl"] for x in res["E1_short_straddle"]])
    ex = pd.Series([x["pnl"] for x in res["E1_short_straddle"] if x["exp_day"]])
    nx = pd.Series([x["pnl"] for x in res["E1_short_straddle"] if not x["exp_day"]])
    out["E4_expiry_vs_non"] = {"expiry_n": len(ex), "expiry_avg": round(ex.mean(), 2) if len(ex) else None,
                               "non_expiry_n": len(nx), "non_expiry_avg": round(nx.mean(), 2) if len(nx) else None}
    path = os.path.join(HERE, "data", "exp430_eod12y_verify.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()

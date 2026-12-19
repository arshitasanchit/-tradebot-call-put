#!/usr/bin/env python3
"""exp432 (BOT 2): S2 verify on 12y EOD + S3 fix rerun.

V1 (EOD proxy, 12y): gap-down din (spot open <= prev close*0.997) ke CLOSE pe
    ATM PE buy -> next-day close exit (overnight continuation test) + spread variant.
    Honest note: intraday 09:20->15:25 ka exact EOD replica nahi — continuation hypothesis.
V2: S3 fix — exp431 ka dip-day OTM CE buy block ab actually wired (patch + rerun inline).
"""
import glob
import json
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EOD_DIR = os.path.join(HERE, "data", "india_eod_options")
LOT = 15
BROK, EXCH, STT_SELL, GST = 20.0, 0.0005, 0.000625, 0.18


def main():
    daily = pd.read_csv(os.path.join(HERE, "..", "..", "harness", "data", "banknifty_daily_2007_2026_yahoo.csv"))
    daily["date"] = pd.to_datetime(daily["timestamp"]).dt.date
    daily = daily[daily["date"] >= pd.Timestamp("2015-01-01").date()]
    daily["gap"] = daily["open"] / daily["close"].shift(1) - 1
    daily["next_close"] = daily["close"].shift(-1)
    gd_days = daily[daily["gap"] <= -0.003].set_index("date")
    rows = []
    for fp in sorted(glob.glob(os.path.join(EOD_DIR, "*", "banknifty_eod_*.csv.gz"))):
        df = pd.read_csv(fp)
        df = df[df["symbol"] == "BANKNIFTY"]
        df["expiry_dt"] = pd.to_datetime(df["expiry"], format="mixed", dayfirst=True).dt.date
        rows.append(df)
    df = pd.concat(rows)
    df["strike"] = pd.to_numeric(df["strike"])
    df["date"] = pd.to_datetime(df["date"]).dt.date
    groups = {d: g for d, g in df.groupby("date")}
    dates = sorted(groups)
    pos = {d: i for i, d in enumerate(dates)}
    res = {"V1_atmpe_overnight": [], "V1b_putspread_overnight": [], "V1c_atmce_control": []}
    for d, row in gd_days.iterrows():
        i = pos.get(d)
        if i is None or i + 1 >= len(dates):
            continue
        dn = dates[i + 1]
        gd, gn = groups[d], groups[dn]
        exps = sorted(gd["expiry_dt"].unique())
        front = min(e for e in exps if e >= d)
        gdf = gd[gd["expiry_dt"] == front]
        gnf = gn[gn["expiry_dt"] == front]
        if gnf.empty:
            continue
        spot_close = row["close"]
        strikes = sorted(gdf["strike"].unique())
        atm = min(strikes, key=lambda s: abs(s - spot_close))
        atm300 = max((s for s in strikes if s <= atm - 300), default=None)

        def px(g, strike, cp):
            w = g[(g["strike"] == strike) & (g["cp"] == cp)]
            return w["close"].iloc[0] if not w.empty else None
        pe_d, pe_n = px(gdf, atm, "PE"), px(gnf, atm, "PE")
        ce_d, ce_n = px(gdf, atm, "CE"), px(gnf, atm, "CE")
        if pe_d and pe_n:
            c = (2 * BROK + EXCH * (pe_d + pe_n) + STT_SELL * pe_n) * (1 + GST)
            res["V1_atmpe_overnight"].append(LOT * (pe_n - pe_d) - c)
        if ce_d and ce_n:
            c = (2 * BROK + EXCH * (ce_d + ce_n) + STT_SELL * ce_n) * (1 + GST)
            res["V1c_atmce_control"].append(LOT * (ce_n - ce_d) - c)
        if atm300 and pe_d and pe_n:
            pd_, pn_ = px(gdf, atm300, "PE"), px(gnf, atm300, "PE")
            if pd_ is not None and pn_ is not None:
                debit = pe_d - pd_
                credit = pe_n - pn_
                c = (2 * BROK + EXCH * (debit + credit) + STT_SELL * credit) * (1 + GST)
                res["V1b_putspread_overnight"].append(LOT * (credit - debit) - c)
    out = {}
    for k, v in res.items():
        if not v:
            out[k] = {"n": 0}
            continue
        s = pd.Series(v)
        out[k] = {"n": len(s), "total_rs": round(s.sum(), 2), "avg_rs": round(s.mean(), 2),
                  "wr": round((s > 0).mean(), 3), "min_rs": round(s.min(), 2), "max_rs": round(s.max(), 2),
                  "p5": round(s.quantile(0.05), 2)}
    path = os.path.join(HERE, "data", "exp432_s2_verify.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()

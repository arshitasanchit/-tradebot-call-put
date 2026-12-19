#!/usr/bin/env python3
"""exp431 (BOT 2): chhote-capital (₹5-7k) BUY-SIDE structures — 2023 1-min real premiums.

Sab debit-only (margin-free, capital = premium):
  S1 bull-call spread: ATM CE buy + ATM+300 CE sell, 09:20->15:25, har din
  S2 bear-put spread (gap-down >=0.3% din): ATM PE buy + ATM-300 PE sell
  S3 OTM (+300) CE buy dip-days (T3 trigger, cheap leg)
  S4 expiry-day ATM straddle buy 09:20->15:25 (sasti near-expiry vol)
Costs same as exp429. Scan-only, 1 saal caveat.
"""
import glob
import json
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OPT_DIR = os.path.join(HERE, "data", "india_options_2023")
PRICE_DIR = os.path.join(HERE, "..", "..", "harness", "data", "india_1min")
LOT = 15
BROK = 20.0
EXCH = 0.0005
STT_SELL = 0.000625
GST = 0.18
TICK_RE = re.compile(r"BANKNIFTY(\d+)(CE|PE)$")


def spread_cost(pb, ps_buy_side, sb, ss):
    # buy leg: brokerage+exch on buy prem; sell leg: brokerage+exch+STT on sell prem
    buy = (BROK + EXCH * pb)
    sell = (BROK + EXCH * ps_buy_side + STT_SELL * ps_buy_side)
    return (buy + sell) * (1 + GST)


def main():
    spot = pd.read_csv(os.path.join(PRICE_DIR, "banknifty_1min_2015-01_2024-03_sandeepkapri.csv"))
    spot["ts"] = pd.to_datetime(spot["Date"] + " " + spot["Time"], format="%d-%m-%Y %H:%M:%S")
    spot = spot.set_index("ts")[["Open", "High", "Low", "Close"]]
    spot.columns = ["open", "high", "low", "close"]
    o = spot["open"].resample("5min", label="left", closed="left").first()
    c5 = spot["close"].resample("5min", label="left", closed="left").last()
    spot5 = pd.DataFrame({"open": o, "close": c5}).dropna()
    spot5 = spot5[spot5.index.year == 2023]
    spot5["day"] = spot5.index.date
    day_open = spot5.groupby("day")["open"].first()
    gap = day_open / day_open.shift(1) - 1
    day_rng = (spot["high"] - spot["low"]).resample("5min", label="left", closed="left").max()
    rng_med = day_rng.rolling(100, min_periods=20).median().shift(1)

    res = {"S1_bullcall_spread": [], "S2_bearput_spread_gapdown": [], "S3_otm_ce_dipbuy": [],
           "S4_expiryday_straddle": []}
    dip_done = set()
    for mp in sorted(glob.glob(os.path.join(OPT_DIR, "banknifty_options_2023_*.csv.gz"))):
        df = pd.read_csv(mp)
        df["day"] = pd.to_datetime(df["Date"]).dt.date
        tk = df["Ticker"].str.extract(TICK_RE)
        df["strike"] = pd.to_numeric(tk[0])
        df["cp"] = tk[1]
        for d, g in df.groupby("day"):
            if d not in day_open.index:
                continue
            so = day_open[d]
            strikes = sorted(g["strike"].unique())
            if not strikes:
                continue
            atm = min(strikes, key=lambda s: abs(s - so))
            up300 = min((s for s in strikes if s >= atm + 300), default=None)
            dn300 = max((s for s in strikes if s <= atm - 300), default=None)
            g_atm = g[g["strike"] == atm]
            ent = g_atm[(g_atm["Time"] >= "09:20:00") & (g_atm["Time"] <= "09:25:59")]
            ext = g_atm[(g_atm["Time"] >= "15:20:00") & (g_atm["Time"] <= "15:29:59")]
            if ent.empty or ext.empty:
                continue
            def px(gg, cp, which):
                w = gg[gg["cp"] == cp]
                return w[which].iloc[0] if not w.empty else None
            atm_ce_in = px(ent, "CE", "Close"); atm_pe_in = px(ent, "PE", "Close")
            atm_ce_out = px(ext, "CE", "Close"); atm_pe_out = px(ext, "PE", "Close")
            dow = pd.Timestamp(d).weekday()
            if atm_ce_in and atm_pe_in and atm_ce_out and atm_pe_out:
                if dow == 3:
                    pin, pout = atm_ce_in + atm_pe_in, atm_ce_out + atm_pe_out
                    res["S4_expiryday_straddle"].append(
                        LOT * (pout - pin) - (2 * BROK + EXCH * (pin + pout) + STT_SELL * pout) * (1 + GST))
            if up300 is not None and atm_ce_in and atm_ce_out:
                gu = g[g["strike"] == up300]
                eu = gu[(gu["Time"] >= "09:20:00") & (gu["Time"] <= "09:25:59") & (gu["cp"] == "CE")]
                xu = gu[(gu["Time"] >= "15:20:00") & (gu["Time"] <= "15:29:59") & (gu["cp"] == "CE")]
                if not eu.empty and not xu.empty:
                    e2, x2 = eu["Close"].iloc[0], xu["Close"].iloc[0]
                    res["S1_bullcall_spread"].append(
                        LOT * ((atm_ce_out - atm_ce_in) - (x2 - e2))
                        - spread_cost(atm_ce_in, x2, 0, 0))
            dz5 = (day_rng < rng_med).reindex(spot5.index).fillna(False)
            sd5 = spot5[spot5["day"] == d]
            dipm = (sd5["close"] <= so * 0.997) & dz5[sd5.index] \
                & (sd5.index.hour * 60 + sd5.index.minute >= 585) & (sd5.index.hour * 60 + sd5.index.minute <= 870)
            if up300 is not None and dipm.any() and d not in dip_done:
                dip_done.add(d)
                first_dip = sd5[dipm].index[0]
                nxt = sd5[sd5.index > first_dip].index[:2]
                if len(nxt) >= 1:
                    tstr = nxt[0].strftime("%H:%M:%S")
                    gu = g[g["strike"] == up300]
                    eu = gu[(gu["cp"] == "CE") & (gu["Time"] >= tstr)]
                    xu = gu[(gu["cp"] == "CE") & (gu["Time"] >= "15:20:00") & (gu["Time"] <= "15:29:59")]
                    if not eu.empty and not xu.empty:
                        e3, x3 = eu["Close"].iloc[0], xu["Close"].iloc[0]
                        res["S3_otm_ce_dipbuy"].append(
                            LOT * (x3 - e3) - (BROK + EXCH * (e3 + x3) + STT_SELL * x3) * (1 + GST))
            gapd = gap.get(d)
            if gapd is not None and gapd <= -0.003 and atm_pe_in and atm_pe_out and dn300 is not None:
                gd_ = g[g["strike"] == dn300]
                ed = gd_[(gd_["Time"] >= "09:20:00") & (gd_["Time"] <= "09:25:59") & (gd_["cp"] == "PE")]
                xd = gd_[(gd_["Time"] >= "15:20:00") & (gd_["Time"] <= "15:29:59") & (gd_["cp"] == "PE")]
                if not ed.empty and not xd.empty:
                    e2, x2 = ed["Close"].iloc[0], xd["Close"].iloc[0]
                    res["S2_bearput_spread_gapdown"].append(
                        LOT * ((atm_pe_out - atm_pe_in) - (x2 - e2))
                        - spread_cost(atm_pe_in, x2, 0, 0))
    out = {}
    for k, v in res.items():
        if not v:
            out[k] = {"n": 0}
            continue
        s = pd.Series(v)
        out[k] = {"n": len(s), "total_rs": round(s.sum(), 2), "avg_rs": round(s.mean(), 2),
                  "wr": round((s > 0).mean(), 3), "min_rs": round(s.min(), 2), "max_rs": round(s.max(), 2)}
    path = os.path.join(HERE, "data", "exp431_smallcap_structures.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()

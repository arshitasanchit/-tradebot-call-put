#!/usr/bin/env python3
"""exp429 (BOT 2): pehla PREMIUM-LEVEL honest backtest — BANKNIFTY 2023 1-min real premiums.

Pre-registered (scan-only, 1 saal = 2023 bull-bias caveat, multiple-testing note):
  T1 ATM straddle BUY 09:20 -> 15:25 (long intraday vol)
  T2 ATM straddle SELL 09:20 -> 15:25 (theta-crush, India favourite)
  T3 dip-buy ATM CE (spot <= day-open*0.997, dead-zone range) entry next-bar -> 15:25 (Bot 1 dip DNA)
  T4 gap-down >=0.3% -> ATM PE BUY 09:20 -> 15:25
Cost model 2023 (per leg per order): brokerage Rs20, exch 0.05% prem, STT 0.0625% (sell only),
GST 18% on (brokerage+exch+STT). Lot = 15 (2023 BANKNIFTY). Entry/exit = bar close.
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


def leg_costs(prem_buy, prem_sell):
    buy = BROK + EXCH * prem_buy
    sell = BROK + EXCH * prem_sell + STT_SELL * prem_sell
    return (buy + sell) * (1 + GST)


def load_spot_2023():
    parts = []
    p = os.path.join(PRICE_DIR, "banknifty_1min_2015-01_2024-03_sandeepkapri.csv")
    df = pd.read_csv(p)
    df["ts"] = pd.to_datetime(df["Date"] + " " + df["Time"], format="%d-%m-%Y %H:%M:%S")
    df = df[["ts", "Open", "High", "Low", "Close"]]
    df.columns = ["ts", "open", "high", "low", "close"]
    parts.append(df)
    df = pd.concat(parts).set_index("ts")
    o = df["open"].resample("5min", label="left", closed="left").first()
    h = df["high"].resample("5min", label="left", closed="left").max()
    l = df["low"].resample("5min", label="left", closed="left").min()
    c = df["close"].resample("5min", label="left", closed="left").last()
    out = pd.DataFrame({"open": o, "high": h, "low": l, "close": c}).dropna()
    return out[out.index.year == 2023]


def main():
    spot = load_spot_2023()
    spot["day"] = spot.index.date
    day_open = spot.groupby("day")["open"].first()
    day_high_so_far = spot.groupby("day")["high"].cummax()
    day_rng = (spot["high"] - spot["low"])
    rng_med = day_rng.rolling(100, min_periods=20).median().shift(1)
    gap = day_open / day_open.shift(1) - 1
    trades = {"T1_straddle_long": [], "T2_straddle_short": [], "T3_dipbuy_ce": [], "T4_gapdown_pe": []}
    dip_taken = set()
    for mp in sorted(glob.glob(os.path.join(OPT_DIR, "banknifty_options_2023_*.csv.gz"))):
        df = pd.read_csv(mp)
        df["day"] = pd.to_datetime(df["Date"]).dt.date
        tk = df["Ticker"].str.extract(TICK_RE)
        df["strike"] = pd.to_numeric(tk[0])
        df["cp"] = tk[1]
        for d, g in df.groupby("day"):
            if d not in day_open.index:
                continue
            spot_open = day_open[d]
            strikes = sorted(g["strike"].unique())
            atm = min(strikes, key=lambda s: abs(s - spot_open))
            g_atm = g[g["strike"] == atm]
            entry_t = g_atm[(g_atm["Time"] >= "09:20:00") & (g_atm["Time"] <= "09:25:59")]
            exit_t = g_atm[(g_atm["Time"] >= "15:20:00") & (g_atm["Time"] <= "15:29:59")]
            if entry_t.empty or exit_t.empty:
                continue
            e = {}
            x = {}
            for cp in ("CE", "PE"):
                ge = entry_t[entry_t["cp"] == cp]
                gx = exit_t[exit_t["cp"] == cp]
                if ge.empty or gx.empty:
                    e[cp] = x[cp] = None
                else:
                    e[cp] = ge["Close"].iloc[0]
                    x[cp] = gx["Close"].iloc[0]
            if e["CE"] and e["PE"] and x["CE"] and x["PE"]:
                prem_in = e["CE"] + e["PE"]
                prem_out = x["CE"] + x["PE"]
                costs = leg_costs(prem_in / 2, prem_out / 2)
                trades["T1_straddle_long"].append(LOT * (prem_out - prem_in) - costs)
                trades["T2_straddle_short"].append(-trades["T1_straddle_long"][-1])
            gap_today = gap.get(d)
            if gap_today is not None and gap_today <= -0.003 and e["PE"] and x["PE"]:
                costs = leg_costs(e["PE"], x["PE"])
                trades["T4_gapdown_pe"].append(LOT * (x["PE"] - e["PE"]) - costs)
            sd = spot[spot["day"] == d]
            dz = day_rng < rng_med
            dip_mask = (sd["close"] <= spot_open * 0.997) & dz.reindex(sd.index).fillna(False) \
                & (sd.index.hour * 60 + sd.index.minute >= 585) & (sd.index.hour * 60 + sd.index.minute <= 870)
            dip_mask &= dip_mask.shift(1, fill_value=False) == False
            hits = sd[dip_mask].index
            for hidx in hits:
                if d in dip_taken or hidx == sd.index[-1]:
                    continue
                dip_taken.add(d)
                nxt = sd.loc[hidx:].index[1] if len(sd.loc[hidx:]) > 1 else None
                if nxt is None or e["CE"] is None:
                    break
                ge = g_atm[(g_atm["cp"] == "CE") & (g_atm["Time"] >= nxt.strftime("%H:%M:%S"))]
                if ge.empty:
                    break
                entry_ce = ge["Close"].iloc[0]
                gx = exit_t[exit_t["cp"] == "CE"]
                if gx.empty:
                    break
                exit_ce = gx["Close"].iloc[0]
                costs = leg_costs(entry_ce, exit_ce)
                trades["T3_dipbuy_ce"].append(LOT * (exit_ce - entry_ce) - costs)
                break
    res = {}
    for k, v in trades.items():
        if not v:
            res[k] = {"n": 0}
            continue
        s = pd.Series(v)
        res[k] = {"n": len(s), "total_rs": round(s.sum(), 2), "avg_rs": round(s.mean(), 2),
                  "wr": round((s > 0).mean(), 3), "min_rs": round(s.min(), 2), "max_rs": round(s.max(), 2)}
    path = os.path.join(HERE, "data", "exp429_premium_backtest.json")
    json.dump(res, open(path, "w"), indent=1)
    print(json.dumps(res, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()

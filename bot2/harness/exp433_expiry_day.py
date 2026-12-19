#!/usr/bin/env python3
"""exp433 (BOT 2): EXPIRY-DAY deep research — BANKNIFTY 2023 1-min real premiums.

2023 me BANKNIFTY = MONTHLY expiry (12 expiry din). NIFTY weekly Thursday tha.
Tests (pre-registered, scan-only, n chhota hai — 12 din!):
  X1: deep-OTM 0.5% CE buy 09:20->15:25 (Rs500 lottery ticket)
  X2: deep-OTM 0.5% PE buy 09:20->15:25
  X3: ATM CE buy 09:20->15:25 (expiry-day decay speed)
  X4: 0.25% OTM CE/PE pair (strangle-ish buy) 09:20->15:25
  X5: same X1/X3 on NON-expiry days (control — kya expiry-day special hai?)
Lot 15, full costs.
"""
import glob
import json
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OPT_DIR = os.path.join(HERE, "data", "india_options_2023")
PRICE_DIR = os.path.join(HERE, "..", "..", "harness", "data", "india_1min")
LOT, BROK, EXCH, STT_SELL, GST = 15, 20.0, 0.0005, 0.000625, 0.18
TICK_RE = re.compile(r"BANKNIFTY(\d+)(CE|PE)$")


def buy_cost(e, x):
    return (2 * BROK + EXCH * (e + x) + STT_SELL * x) * (1 + GST)


def main():
    spot = pd.read_csv(os.path.join(PRICE_DIR, "banknifty_1min_2015-01_2024-03_sandeepkapri.csv"))
    spot["ts"] = pd.to_datetime(spot["Date"] + " " + spot["Time"], format="%d-%m-%Y %H:%M:%S")
    spot = spot.set_index("ts")[["Open", "Close"]]
    spot.columns = ["open", "close"]
    so = spot["open"].resample("5min", label="left", closed="left").first().dropna()
    so = so[so.index.year == 2023]
    day_open = so.groupby(so.index.date).first()

    res = {"X1_otm05_ce_expiry": [], "X2_otm05_pe_expiry": [], "X3_atm_ce_expiry": [],
           "X4_strangle025_expiry": [], "X1c_otm05_ce_normal": [], "X3c_atm_ce_normal": []}
    for mp in sorted(glob.glob(os.path.join(OPT_DIR, "banknifty_options_2023_*.csv.gz"))):
        df = pd.read_csv(mp)
        df["day"] = pd.to_datetime(df["Date"]).dt.date
        tk = df["Ticker"].str.extract(TICK_RE)
        df["strike"] = pd.to_numeric(tk[0])
        df["cp"] = tk[1]
        for d, g in df.groupby("day"):
            if d not in day_open.index:
                continue
            open_px = day_open[d]
            dt = pd.Timestamp(d)
            last_wed = dt + pd.offsets.MonthEnd(0) - pd.offsets.MonthBegin(1)
            last_wed = (last_wed + pd.offsets.Week(weekday=2)) if last_wed.weekday() <= 2 else None
            all_wed = [t for t in pd.date_range(dt.replace(day=1), dt + pd.offsets.MonthEnd(0), freq="W-WED")]
            expiry_day = (d == all_wed[-1].date()) if all_wed else False
            is_expiry = expiry_day
            strikes = sorted(g["strike"].unique())
            atm = min(strikes, key=lambda s: abs(s - open_px))
            step = min(b - a for a, b in zip(strikes, strikes[1:])) if len(strikes) > 1 else 100
            targets = {
                "X1": atm + int(round(0.005 * open_px / step)) * step,
                "X2": atm - int(round(0.005 * open_px / step)) * step,
                "X3": atm,
                "X4a": atm + int(round(0.0025 * open_px / step)) * step,
                "X4b": atm - int(round(0.0025 * open_px / step)) * step,
            }
            ent = g[(g["Time"] >= "09:20:00") & (g["Time"] <= "09:25:59")]
            ext = g[(g["Time"] >= "15:20:00") & (g["Time"] <= "15:29:59")]
            if ent.empty or ext.empty:
                continue
            def both(strike, cp):
                ge = ent[(ent["strike"] == strike) & (ent["cp"] == cp)]
                gx = ext[(ext["strike"] == strike) & (ext["cp"] == cp)]
                if ge.empty or gx.empty:
                    return None, None
                return ge["Close"].iloc[0], gx["Close"].iloc[0]
            tag = "expiry" if is_expiry else "normal"
            e, x = both(targets["X1"], "CE")
            if e is not None:
                (res["X1_otm05_ce_expiry"] if is_expiry else res["X1c_otm05_ce_normal"]).append(
                    LOT * (x - e) - buy_cost(e, x))
            e, x = both(targets["X2"], "PE")
            if e is not None and is_expiry:
                res["X2_otm05_pe_expiry"].append(LOT * (x - e) - buy_cost(e, x))
            e, x = both(targets["X3"], "CE")
            if e is not None:
                (res["X3_atm_ce_expiry"] if is_expiry else res["X3c_atm_ce_normal"]).append(
                    LOT * (x - e) - buy_cost(e, x))
            if is_expiry:
                ea, xa = both(targets["X4a"], "CE")
                eb, xb = both(targets["X4b"], "PE")
                if ea is not None and eb is not None and xa is not None and xb is not None:
                    pin, pout = ea + eb, xa + xb
                    res["X4_strangle025_expiry"].append(
                        LOT * (pout - pin) - (2 * BROK + EXCH * (pin + pout) + STT_SELL * pout) * (1 + GST))
    out = {}
    for k, v in res.items():
        if not v:
            out[k] = {"n": 0}
            continue
        s = pd.Series(v)
        out[k] = {"n": len(s), "total_rs": round(s.sum(), 2), "avg_rs": round(s.mean(), 2),
                  "wr": round((s > 0).mean(), 3), "min_rs": round(s.min(), 2), "max_rs": round(s.max(), 2)}
    path = os.path.join(HERE, "data", "exp433_expiry_day.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))
    print("SAVED", path)


if __name__ == "__main__":
    main()

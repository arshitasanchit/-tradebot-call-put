#!/usr/bin/env python3
"""exp405: last testable corpus atoms — PDH/PDL breakout & rejection + volume-spike breakout.
Corpus evidence: support 229v, resistance 137v, breakout 204v. PDH/PDL + volume filter
never tested directly (exp395 grid had no volume/VWAP-anchored daily levels).
Rig: 1bp cost, train70/OOS30, daily SPY 30y (has Volume) + SPY 5m 10y.
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def metrics(pos, r, name, bars_per_year=252):
    p = np.roll(pos, 1); p[0] = 0
    daily = p * r - np.abs(np.diff(p, prepend=0)) * 0.0001
    split = int(len(daily) * 0.7)
    out = {"trades": int(np.abs(np.diff(p)).sum())}
    for tag, sl in (("train", slice(0, split)), ("oos", slice(split, None))):
        d = daily[sl]
        sd = d.std()
        eq = np.cumprod(1 + d)
        sh = d.mean() / sd * np.sqrt(bars_per_year) if sd > 0 else 0
        yrs = len(d) / bars_per_year
        out[tag] = {"sharpe": round(float(sh), 2),
                    "cagr_pct": round(float((eq[-1] ** (1 / yrs) - 1) * 100), 2) if eq[-1] > 0 else -100.0,
                    "max_dd_pct": round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 1),
                    "total_pct": round(float((eq[-1] - 1) * 100), 1)}
    res[name] = out
    print(f"{name:36s} trSh={out['train']['sharpe']:6.2f} oosSh={out['oos']['sharpe']:6.2f} "
          f"oosTot={out['oos']['total_pct']:8.1f}% oosDD={out['oos']['max_dd_pct']:7.1f}% t={out['trades']}", flush=True)


def main():
    df = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
    c = df["Close"].values
    h = df["High"].values
    l = df["Low"].values
    v = df["Volume"].values.astype(float)
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1

    # PDH/PDL from previous day
    pdh = np.roll(h, 1); pdl = np.roll(l, 1); pdh[0] = np.nan; pdl[0] = np.nan
    vol_avg = pd.Series(v).rolling(20).mean().shift(1).values
    vol_spike = v > 2.0 * vol_avg

    # 1 PDH breakout long: close > prev high -> hold till close < prev close
    pos = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and c[i] > pdh[i]:
            held = 1
        elif held == 1 and c[i] < pdl[i]:
            held = 0
        pos[i] = held
    metrics(pos, r, "SPY30y_PDH_breakout_L")

    # 2 PDH breakout WITH volume spike confirmation
    pos = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and c[i] > pdh[i] and vol_spike[i]:
            held = 1
        elif held == 1 and c[i] < pdl[i]:
            held = 0
        pos[i] = held
    metrics(pos, r, "SPY30y_PDH_breakout_L_volspike")

    # 3 PDH rejection short: touches prev high then closes back below it -> short till close
    pos = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and h[i] > pdh[i] and c[i] < pdh[i]:
            held = -1
        elif held == -1 and c[i] > pdh[i]:
            held = 0
        pos[i] = held
    metrics(pos, r, "SPY30y_PDH_rejection_S")

    # 4 20-day-high breakout WITH volume spike (volume-confirmed momentum)
    hh = pd.Series(h).rolling(20).max().shift(1).values
    pos = np.zeros(len(c)); held = 0
    for i in range(1, len(c)):
        if held == 0 and c[i] > hh[i] and vol_spike[i]:
            held = 1
        elif held == 1 and c[i] < pd.Series(l).rolling(10).min().shift(1).values[i]:
            held = 0
        pos[i] = held
    metrics(pos, r, "SPY30y_20dHigh_volspike_L")

    # 5 5m intraday: PDH/PDL first-cross breakout, exit close
    df5 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
    ts = pd.to_datetime(df5["timestamp"]).dt.tz_convert("America/New_York")
    df5 = df5.assign(date=ts.dt.normalize(), t=ts.dt.time).sort_values("timestamp").reset_index(drop=True)
    days = df5.groupby("date", sort=True)
    day_rows = {d: list(g.index.values) for d, g in days}
    c5 = df5["close"].values
    h5 = df5["high"].values
    r5 = np.zeros(len(c5)); r5[1:] = c5[1:] / c5[:-1] - 1
    prev_levels = {}
    pos = np.zeros(len(c5))
    for d, rows in day_rows.items():
        if len(rows) < 30 or d not in day_rows:
            continue
        # previous day's high/low
        dlist = list(day_rows.keys())
        idx = dlist.index(d)
        if idx == 0:
            continue
        prow = day_rows[dlist[idx - 1]]
        pdh_d = df5["high"].iloc[prow].max(); pdl_d = df5["low"].iloc[prow].min()
        held = 0
        for i in prow[:0]:
            pass
        for i in rows:
            cc = c5[i]
            if held == 0:
                if cc > pdh_d:
                    held = 1
                elif cc < pdl_d:
                    held = -1
            elif held == 1 and cc < (pdh_d + pdl_d) / 2:
                held = 0
            elif held == -1 and cc > (pdh_d + pdl_d) / 2:
                held = 0
            pos[i] = held
    metrics(pos, r5, "SPY10y_5m_PDH_PDL_breakout", bars_per_year=252 * 78)

    json.dump(res, open(os.path.join(REPO, "harness/data/exp405_levels_volume.json"), "w"), indent=1)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()

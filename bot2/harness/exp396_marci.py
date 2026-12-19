#!/usr/bin/env python3
"""exp396: Marci (world no.2 futures trader, YT AVVM-FyewLg) strategy rules, transcript-mined.
Rules: (1) BB(20,2) mean-reversion long: close<lower -> exit at mid (SMA20)
(2) BB short the stretch: close>upper -> exit mid
(3) Her downtrend short: 20SMA descending AND %b>0.95 (rally near trendline) -> exit at mid
(4) Mirror long in uptrend. Rig: 1-day lag, 1bp cost. SPY 30y + SPX 99y.
Output: harness/data/exp396_marci.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}


def load(csv):
    df = pd.read_csv(csv)
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date").sort_index()


def run(df, name):
    c = df["close"].values
    r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
    n = len(c)
    S = pd.Series(c)
    sma20 = S.rolling(20).mean().values
    sd20 = S.rolling(20).std().values
    lo = sma20 - 2 * sd20
    hi = sma20 + 2 * sd20
    pb = (c - lo) / np.where(hi - lo == 0, 1, hi - lo)
    sma20_prev = np.roll(sma20, 5)
    sma20_desc = sma20 < sma20_prev

    def state_rule(entry, exit_, allow_short=False):
        pos = np.zeros(n)
        held = 0
        for i in range(1, n):
            if held == 0:
                if entry[i]:
                    held = 1 if not allow_short else entry[i]
            else:
                if exit_[i] or (held == -1 and False):
                    held = 0
            if held != 0 and i > 0:
                pos[i] = held
        return pos

    # L1 long mean-reversion
    pos = np.zeros(n); held = 0
    for i in range(1, n):
        if held == 0 and not np.isnan(lo[i]) and c[i] < lo[i]:
            held = 1
        elif held == 1 and not np.isnan(sma20[i]) and c[i] >= sma20[i]:
            held = 0
        pos[i] = held
    # S1 short the stretch
    posS = np.zeros(n); held = 0
    for i in range(1, n):
        if held == 0 and not np.isnan(hi[i]) and c[i] > hi[i]:
            held = -1
        elif held == -1 and not np.isnan(sma20[i]) and c[i] <= sma20[i]:
            held = 0
        posS[i] = held
    # T1 her downtrend short: sma20 descending + rally to upper region
    posT = np.zeros(n); held = 0
    for i in range(1, n):
        if held == 0 and sma20_desc[i] and pb[i] > 0.95:
            held = -1
        elif held == -1 and (pb[i] < 0.5 or (not sma20_desc[i])):
            held = 0
        posT[i] = held
    # T2 mirror long in uptrend
    sma20_asc = sma20 > sma20_prev
    posL = np.zeros(n); held = 0
    for i in range(1, n):
        if held == 0 and sma20_asc[i] and pb[i] < 0.05:
            held = 1
        elif held == 1 and (pb[i] > 0.5 or (not sma20_asc[i])):
            held = 0
        posL[i] = held

    for nm, pos in ((f"{name}_L1_BB_long_exitMid", pos), (f"{name}_S1_BB_short", posS),
                    (f"{name}_T1_marci_short", posT), (f"{name}_T2_marci_long", posL)):
        p = np.roll(pos, 1); p[0] = 0
        daily = p * r - np.abs(np.diff(p, prepend=0)) * 0.0001
        eq = np.cumprod(1 + daily)
        peak = np.maximum.accumulate(eq)
        sd = daily.std()
        sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
        yrs = n / 252
        res[nm] = {"total_return_pct": round((eq[-1] - 1) * 100, 1),
                   "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2),
                   "max_dd_pct": round((eq / peak - 1).min() * 100, 1),
                   "sharpe": round(sh, 2),
                   "trades": int(np.abs(np.diff(p)).sum())}
        print(nm, res[nm], flush=True)


spy = load(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
run(spy, "SPY30y")
spx = load(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
spx = spx[spx.index >= "1927-01-01"]
run(spx, "SPX99y")

out = os.path.join(REPO, "harness/data/exp396_marci.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", flush=True)

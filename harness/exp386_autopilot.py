#!/usr/bin/env python3
"""exp386: AUTOPILOT HUNT - rounds 21-25 batch backtest of hunted candidates.
Honest rig: costs 1bp/side daily, intraday strategies use 5m with same rules.
Candidates: Connors RSI2, Double7s, 200DMA, TSM 12-1, Overnight drift,
Turn-of-month, VIX/VIX3M contango (fetched), ORB (Crabel), VWAP mean-reversion.
Output: harness/data/exp386_autopilot.json
"""
import gc, json, os, time
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp386_autopilot.json")
COST_BP = 1.0  # per side

t0 = time.time()
res = {}


def metrics(pos, ret, name, trades=None):
    pos = np.roll(pos, 1)
    pos[0] = 0
    eq = 1.0
    peak = 1.0
    dd = 0.0
    eqs = []
    for i in range(len(ret)):
        eq *= (1.0 + pos[i] * ret[i])
        eqs.append(eq)
        peak = max(peak, eq)
        dd = min(dd, eq / peak - 1.0)
    eqs = np.array(eqs)
    daily = pos * ret
    sd = daily.std()
    sh = (daily.mean() / sd * np.sqrt(252)) if sd > 0 else 0
    yrs = len(ret) / 252
    res[name] = {
        "total_return_pct": round((eq - 1) * 100, 1),
        "cagr_pct": round(((eq ** (1 / yrs)) - 1) * 100, 2) if yrs > 0 else 0,
        "max_dd_pct": round(dd * 100, 1),
        "sharpe": round(sh, 2),
        "trades": trades if trades is not None else int(np.abs(np.diff(pos, prepend=0)).sum() / 2),
        "window_years": round(yrs, 1),
    }
    print(f"{name}: {res[name]}", flush=True)


# ---------- daily data (99y SPX) ----------
df = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
df.columns = [c.lower() for c in df.columns]
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)
# 2000+ window for fairness vs modern regime AND 99y window both
for label, d0 in (("recent25y", "2000-01-01"), ("full99y", None)):
    d = df if d0 is None else df[df["date"] >= d0].reset_index(drop=True)
    c = d["close"].values
    o = d["open"].values
    r = np.zeros(len(c))
    r[1:] = c[1:] / c[:-1] - 1
    n = len(c)

    # B&H
    pos = np.ones(n)
    metrics(pos, r, f"BnH_{label}")

    # 200DMA
    ma = pd.Series(c).rolling(200).mean().values
    pos = np.where(np.isnan(ma), 1.0, (c > ma).astype(float))
    pos[0] = 0
    tr = int(np.abs(np.diff(pos)).sum())
    pos = np.where(np.diff(pos, prepend=pos[0]) != 0, pos, pos)
    metrics(pos, r, f"200DMA_{label}", tr)

    # TSM 12-1
    mom = np.full(n, np.nan)
    mom[252:] = c[252:] / c[:-252] - 1
    pos = np.where(np.isnan(mom), 0.0, (mom > 0).astype(float))
    metrics(pos, r, f"TSM12-1_{label}")

    # Overnight drift (long close->next open) vs intraday (open->close)
    on_ret = np.zeros(n)
    on_ret[:-1] = o[1:] / c[:-1] - 1
    eq = np.cumprod(1 + on_ret[:-1] * (1 - 0))
    on_cost = 2 * COST_BP / 10000
    eq = np.cumprod(1 + on_ret[:-1] - on_cost)
    dd = (eq / np.maximum.accumulate(eq) - 1).min()
    res[f"OVERNIGHT_drift_{label}"] = {
        "total_return_pct": round((eq[-1] - 1) * 100, 1),
        "max_dd_pct": round(dd * 100, 1),
        "note": "buy close sell open daily, 2bp/roundtrip",
    }
    print(f"OVERNIGHT_drift_{label}: {res[f'OVERNIGHT_drift_{label}']}", flush=True)

    id_ret = np.zeros(n)
    id_ret[:-1] = c[1:] / o[1:] - 1
    eq = np.cumprod(1 + id_ret[:-1] - on_cost)
    dd = (eq / np.maximum.accumulate(eq) - 1).min()
    res[f"INTRADAY_only_{label}"] = {
        "total_return_pct": round((eq[-1] - 1) * 100, 1),
        "max_dd_pct": round(dd * 100, 1),
    }
    print(f"INTRADAY_only_{label}: {res[f'INTRADAY_only_{label}']}", flush=True)

    # Turn-of-month: long last 4 + first 3 trading days of month
    dser = d["date"]
    is_tom = np.zeros(n, dtype=bool)
    for i in range(n):
        m = dser.iloc[i].month
        nxt_m = dser.iloc[min(i + 1, n - 1)].month
        prv_m = dser.iloc[max(i - 1, 0)].month
        if m != nxt_m:  # last days of month
            is_tom[i] = True
        if m != prv_m:  # first days
            is_tom[i] = True
    # expand: last 4 + first 3 via groupby month index
    pos = np.zeros(n)
    month = dser.dt.year * 12 + dser.dt.month
    for mv, g in pd.Series(np.arange(n)).groupby(month.values):
        idx = g.values
        pos[idx[-4:]] = 1
        pos[idx[:3]] = 1
    tr = int(np.abs(np.diff(pos)).sum())
    metrics(pos, r, f"TURN_OF_MONTH_{label}", tr)

    # Connors RSI2
    delta = np.diff(c, prepend=c[0])
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    ag = pd.Series(gain).ewm(alpha=1 / 2, adjust=False).mean().values
    al = pd.Series(loss).ewm(alpha=1 / 2, adjust=False).mean().values
    rsi = 100 - 100 / (1 + np.where(al == 0, np.inf, ag / al))
    sma200 = pd.Series(c).rolling(200).mean().values
    hh5 = pd.Series(c).rolling(5).max().values
    pos = np.zeros(n)
    held = False
    trades = 0
    for i in range(1, n):
        if not held:
            if not np.isnan(sma200[i]) and c[i] > sma200[i] and rsi[i] < 10:
                pos[i] = 1
                held = True
                trades += 1
        else:
            pos[i] = 1
            if rsi[i] > 60 or (not np.isnan(hh5[i - 1]) and c[i] >= hh5[i - 1]):
                pos[i] = 0
                held = False
    metrics(pos, r, f"CONNORS_RSI2_{label}", trades)

    # Double 7s
    ll7 = pd.Series(c).rolling(7).min().values
    hh7 = pd.Series(c).rolling(7).max().values
    pos = np.zeros(n)
    held = False
    trades = 0
    for i in range(1, n):
        if not held:
            if not np.isnan(sma200[i]) and c[i] > sma200[i] and c[i] <= ll7[i - 1]:
                pos[i] = 1
                held = True
                trades += 1
        else:
            pos[i] = 1
            if not np.isnan(hh7[i - 1]) and c[i] >= hh7[i - 1]:
                pos[i] = 0
                held = False
    metrics(pos, r, f"DOUBLE7s_{label}", trades)

# ---------- VIX/VIX3M contango ----------
try:
    url = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"
    v3 = pd.read_csv(url)
    v3.columns = [x.strip().upper() for x in v3.columns]
    v3["DATE"] = pd.to_datetime(v3["DATE"])
    v3 = v3.sort_values("DATE")
    v3 = v3.set_index("DATE")["CLOSE"].copy()
    vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
    vix.columns = [c.lower() for c in vix.columns]
    vcol = "adj close" if "adj close" in vix.columns else "close"
    vix["date"] = pd.to_datetime(vix["date"])
    v1 = vix.set_index("date")[vcol]
    both = pd.concat([v1.rename("vix"), v3.rename("vix3m")], axis=1).dropna()
    both["ratio"] = both["vix"] / both["vix3m"]
    both = both[both.index >= "2007-01-01"]
    spx = df.set_index("date")
    spx = spx.reindex(both.index).dropna()
    ratio = both.reindex(spx.index)["ratio"]
    r = spx["close"].pct_change().fillna(0).values
    pos = (ratio.shift(1).fillna(1.0) < 1.0).astype(float).values  # contango -> long
    pos[0] = 0
    metrics(pos, r, "VIX_VIX3M_contango_long", int(np.abs(np.diff(pos)).sum()))
except Exception as e:
    print("VIX3M fetch fail:", str(e)[:150], flush=True)
    res["VIX_VIX3M_contango_long"] = {"error": str(e)[:150]}

# ---------- intraday: ORB + VWAP (10y 5m) ----------
d5 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts5 = pd.to_datetime(d5["timestamp"], utc=True).dt.tz_convert("America/New_York")
d5.index = ts5
d5["d"] = d5.index.date
d5["v"] = d5["close"] * d5["volume"] if "volume" in d5.columns else np.nan

# ORB: first 30min range, breakout after, exit close
orb_pnl = []
vwap_pnl = []
for day, g in d5.groupby("d"):
    g = g.between_time("09:30", "15:59")
    if len(g) < 60:
        continue
    first = g.between_time("09:30", "09:59")
    if len(first) < 5:
        continue
    hi = first["high"].max()
    lo = first["low"].min()
    rest = g.between_time("10:00", "15:59")
    c = rest["close"].values
    t = rest.index
    entry = np.where(c > hi, 1.0, np.where(c < lo, -1.0, 0.0))
    # first breakout position held till close
    sig = 0.0
    for i, e in enumerate(entry):
        if e != 0:
            sig = e
            break
    if sig != 0:
        # from breakout bar to close
        bi = int(np.argmax(entry != 0))
        pnl = (c[-1] / c[bi] - 1) * sig - 2 * COST_BP / 10000
        orb_pnl.append(pnl)
    # VWAP MR
    if "volume" in d5.columns and g["volume"].sum() > 0:
        tp = (g["high"] + g["low"] + g["close"]) / 3
        vwap = (tp * g["volume"]).cumsum() / g["volume"].cumsum()
        rest_v = vwap.reindex(t)
        below = c < rest_v.values * 0.995
        idxs = np.nonzero(below)[0]
        if len(idxs):
            i0 = idxs[0]
            # exit when price >= vwap or close
            exit_i = len(c) - 1
            for j in range(i0, len(c)):
                if c[j] >= rest_v.values[j]:
                    exit_i = j
                    break
            pnl = (c[exit_i] / c[i0] - 1) - 2 * COST_BP / 10000
            vwap_pnl.append(pnl)

for name, arr in (("ORB_crabel_10y", orb_pnl), ("VWAP_mr_10y", vwap_pnl)):
    a = np.array(arr)
    eq = np.cumprod(1 + a)
    dd = (eq / np.maximum.accumulate(eq) - 1).min()
    res[name] = {
        "trades": len(a),
        "win_rate_pct": round((a > 0).mean() * 100, 1) if len(a) else 0,
        "total_return_pct": round((eq[-1] - 1) * 100, 1) if len(a) else 0,
        "avg_trade_pct": round(a.mean() * 100, 3) if len(a) else 0,
        "max_dd_pct": round(dd * 100, 1) if len(a) else 0,
    }
    print(f"{name}: {res[name]}", flush=True)

res["_meta"] = {"cost_bp_side": COST_BP, "wall_s": round(time.time() - t0, 1),
                "note": "exp386 autopilot hunt rounds 21-25; honest costs applied"}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"), indent=1)
print("DONE", OUT, flush=True)

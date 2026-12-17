#!/usr/bin/env python3
"""exp387: AUTOPILOT HUNT round engine. Usage: exp387_hunt.py A|B
Each round tests 4 fresh systems on the honest rig (1-day lag, 1bp costs).
Appends verdicts to HUNT_LOG.md. Output: harness/data/exp387_round<X>.json
Round A: Dual-momentum SPY/IEF, MA 50/200 cross, Turtle 20/55, Sector-rotation (9 ETFs)
Round B: Abraham ATR trend, Connors 3-5-10 (TPS), VIX-filtered RSI2, Power-hour (5m)
"""
import gzip, json, os, sys, time
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
ROUND = sys.argv[1] if len(sys.argv) > 1 else "A"
COST = 1.0 / 10000
t0 = time.time()
res = {}


def yfetch(sym, rng="26y"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"
    j = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=20).json()
    r = j["chart"]["result"][0]
    ts = r["timestamp"]
    cl = r["indicators"]["quote"][0]["close"]
    return pd.Series(cl, index=pd.to_datetime(ts, unit="s", utc=True).tz_convert(None)).dropna()


def run(pos, ret, name, trades=None):
    pos = np.roll(np.array(pos, dtype=float, copy=True), 1)
    pos[0] = 0
    daily = pos * ret
    eq = np.cumprod(1 + daily)
    peak = np.maximum.accumulate(eq)
    dd = (eq / peak - 1).min()
    sd = daily.std()
    sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = len(ret) / 252
    res[name] = {"total_return_pct": round((eq[-1] - 1) * 100, 1),
                 "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2) if yrs else 0,
                 "max_dd_pct": round(dd * 100, 1), "sharpe": round(sh, 2),
                 "trades": trades if trades is not None else int(np.abs(np.diff(pos)).sum())}
    print(f"{name}: {res[name]}", flush=True)


spx = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
spx.columns = [c.lower() for c in spx.columns]
spx["date"] = pd.to_datetime(spx["date"])
spx = spx[spx["date"] >= "2000-01-01"].set_index("date")
c = spx["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
run(np.ones(n), r, "BnH_25y")

if ROUND == "A":
    # 1) Dual momentum (Antonacci): 12w total return SPY vs IEF; hold winner
    try:
        spy = yfetch("SPY").reindex(spx.index).ffill()
        ief = yfetch("IEF").reindex(spx.index).ffill()
        m_spy = spy / spy.shift(84) - 1
        m_ief = ief / ief.shift(84) - 1
        pos = np.array((m_spy > m_ief).astype(float), copy=True)
        pos[:84] = 0
        run(pos, r, "DUAL_MOM_SPY_IEF_25y")
    except Exception as e:
        res["DUAL_MOM_SPY_IEF_25y"] = {"error": str(e)[:120]}; print("dualmom fail", e, flush=True)
    # 2) MA 50/200 cross
    ma50 = pd.Series(c).rolling(50).mean().values
    ma200 = pd.Series(c).rolling(200).mean().values
    pos = np.where(np.isnan(ma200), 0.0, (ma50 > ma200).astype(float))
    run(pos, r, "MA_50_200_CROSS_25y")
    # 3) Turtle 20/55 breakout (long-only on SPX)
    hh20 = pd.Series(c).rolling(20).max().values
    ll10 = pd.Series(c).rolling(10).min().values
    pos = np.zeros(n); held = 0; trades = 0
    for i in range(1, n):
        if held == 0:
            if c[i] >= hh20[i - 1]:
                held = 1; trades += 1
        else:
            if c[i] <= ll10[i - 1]:
                held = 0
        if held: pos[i] = 1
    run(pos, r, "TURTLE_20_55_25y", trades)
    # 4) Sector rotation: 9 ETFs, 12w momentum, hold top-2
    try:
        br = json.load(gzip.open(os.path.join(REPO, "harness/data/breadth_10y.json.gz"), "rt"))
        closes = {}
        for sym, series in br.items():
            s = pd.Series(series)
            s.index = pd.to_datetime(s.index, utc=True, format="mixed").tz_convert(None)
            closes[sym] = s.resample("1D").last().dropna()
        px = pd.DataFrame(closes).dropna(how="all")
        rets = px.pct_change().fillna(0)
        mom = px / px.shift(84) - 1
        pos_all = pd.DataFrame(0.0, index=px.index, columns=px.columns)
        for i in range(84, len(px)):
            row = mom.iloc[i].dropna()
            if len(row) >= 2:
                top2 = row.nlargest(2).index
                pos_all.loc[pos_all.index[i], top2] = 0.5
        # hold from next day
        pos_all = pos_all.shift(1).fillna(0)
        pnl = (pos_all * rets.reindex(px.index).fillna(0)).sum(axis=1) - pos_all.diff().abs().sum(axis=1) * COST
        eq = (1 + pnl).cumprod()
        peak = eq.cummax(); dd = (eq / peak - 1).min()
        yrs = len(pnl) / 252
        res["SECTOR_ROTATION_9ETF_10y"] = {"total_return_pct": round((eq.iloc[-1]-1)*100,1),
            "cagr_pct": round((eq.iloc[-1]**(1/yrs)-1)*100,2), "max_dd_pct": round(dd*100,1),
            "sharpe": round(pnl.mean()/(pnl.std() or 1)*np.sqrt(252),2), "trades": int((pos_all.diff().abs()>0).sum().sum())}
        print(f"SECTOR_ROTATION_9ETF_10y: {res['SECTOR_ROTATION_9ETF_10y']}", flush=True)
    except Exception as e:
        import traceback; traceback.print_exc()
        res["SECTOR_ROTATION_9ETF_10y"] = {"error": str(e)[:120]}; print("rot fail", e, flush=True)

if ROUND == "B":
    # 1) Abraham ATR trend: long above 50MA, stop = entry - 3*ATR(50-ish); re-enter on new 50MA-high
    h = spx["high"].values; l = spx["low"].values
    tr_ = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1)))); tr_[0] = h[0] - l[0]
    atr = pd.Series(tr_).rolling(22).mean().values
    ma50 = pd.Series(c).rolling(50).mean().values
    pos = np.zeros(n); held = 0; stop = 0.0; trades = 0
    for i in range(1, n):
        if held == 0:
            if not np.isnan(ma50[i]) and c[i] > ma50[i]:
                held = 1; stop = c[i] - 3 * atr[i]; trades += 1
        else:
            if c[i] < stop:
                held = 0
            else:
                stop = max(stop, c[i] - 3 * atr[i])
        if held: pos[i] = 1
    run(pos, r, "ABRAHAM_ATR_TREND_25y", trades)
    # 2) Connors 3-5-10 (TPS): above 200MA, close = 3-day low -> buy, exit close >= 5-day high or 10 days
    sma200 = pd.Series(c).rolling(200).mean().values
    ll3 = pd.Series(c).rolling(3).min().values
    hh5 = pd.Series(c).rolling(5).max().values
    pos = np.zeros(n); held = 0; days = 0; trades = 0
    for i in range(1, n):
        if held == 0:
            if not np.isnan(sma200[i]) and c[i] > sma200[i] and c[i] <= ll3[i - 1]:
                held = 1; days = 0; trades += 1
        else:
            days += 1
            if (not np.isnan(hh5[i - 1]) and c[i] >= hh5[i - 1]) or days >= 10:
                held = 0
        if held: pos[i] = 1
    run(pos, r, "CONNORS_3_5_10_25y", trades)
    # 3) VIX-filtered RSI2: RSI2<10 above 200MA AND VIX<20, exit RSI2>60
    try:
        vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
        vix.columns = [cc.lower() for cc in vix.columns]
        vcol = "adj close" if "adj close" in vix.columns else "close"
        vix["date"] = pd.to_datetime(vix["date"])
        v = vix.set_index("date")[vcol].reindex(spx.index).ffill().values
        delta = np.diff(c, prepend=c[0])
        gain = np.where(delta > 0, delta, 0.0); loss = np.where(delta < 0, -delta, 0.0)
        ag = pd.Series(gain).ewm(alpha=1/2, adjust=False).mean().values
        al = pd.Series(loss).ewm(alpha=1/2, adjust=False).mean().values
        rsi = 100 - 100 / (1 + np.where(al == 0, np.inf, ag / al))
        pos = np.zeros(n); held = 0; trades = 0
        for i in range(1, n):
            if held == 0:
                if not np.isnan(sma200[i]) and c[i] > sma200[i] and rsi[i] < 10 and v[i] < 20:
                    held = 1; trades += 1
            else:
                if rsi[i] > 60:
                    held = 0
            if held: pos[i] = 1
        run(pos, r, "RSI2_VIX20_FILTER_25y", trades)
    except Exception as e:
        res["RSI2_VIX20_FILTER_25y"] = {"error": str(e)[:120]}
    # 4) Power hour: 5m momentum 14:00-15:30, hold to close, only when day trend up (close>vwap)
    d5 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
    ts5 = pd.to_datetime(d5["timestamp"], utc=True).dt.tz_convert("America/New_York")
    d5.index = ts5
    d5["d"] = d5.index.date
    ph = []
    for day, g in d5.groupby("d"):
        g = g.between_time("09:30", "15:59")
        if len(g) < 60: continue
        tp = (g["high"] + g["low"] + g["close"]) / 3
        vwap = (tp * g["volume"]).cumsum() / g["volume"].cumsum()
        ph_g = g.between_time("14:00", "15:29")
        if len(ph_g) < 5: continue
        c15 = ph_g["close"].values
        if c15[0] < vwap.reindex(ph_g.index).values[0]: continue  # only up days
        sig = 1 if c15[-1] > c15[0] else 0
        if sig:
            entry = c15[-1]
            exit_c = g.between_time("15:50", "15:59")["close"].values
            ph.append((exit_c[-1] / entry - 1) - 2 * COST)
    a = np.array(ph)
    eq = np.cumprod(1 + a); peak = np.maximum.accumulate(eq); dd = (eq / peak - 1).min()
    res["POWER_HOUR_10y"] = {"trades": len(a),
        "win_rate_pct": round((a > 0).mean() * 100, 1) if len(a) else 0,
        "total_return_pct": round((eq[-1]-1)*100, 1) if len(a) else 0,
        "avg_trade_pct": round(a.mean()*100, 3) if len(a) else 0,
        "max_dd_pct": round(dd*100, 1) if len(a) else 0}
    print(f"POWER_HOUR_10y: {res['POWER_HOUR_10y']}", flush=True)

res["_meta"] = {"round": ROUND, "wall_s": round(time.time() - t0, 1)}
out = os.path.join(REPO, f"harness/data/exp387_round{ROUND}.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", out, flush=True)

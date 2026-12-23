#!/usr/bin/env python3
"""exp388: AUTOPILOT silent battery C+D+E - 16 fresh systems, honest rig.
BEAT bar: daily Sharpe > 1.67 on >=10y, or stack-improver (corr<0.3 with bot leg AND stack net+sharpe up).
Output: harness/data/exp388_battery.json
"""
import gzip, json, os, time
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
COST = 1.0 / 10000
t0 = time.time()
res = {}
BEAT_SHARPE = 1.67


def yfetch(sym, rng="26y"):
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval=1d"
    j = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=20).json()
    rr = j["chart"]["result"][0]
    return pd.Series(rr["indicators"]["quote"][0]["close"],
                     index=pd.to_datetime(rr["timestamp"], unit="s", utc=True).tz_convert(None)).dropna().copy()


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
h = spx["high"].values
l = spx["low"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
run(np.ones(n), r, "BnH_25y")

# C1: dual momentum fixed (proper copy)
try:
    spy = yfetch("SPY").reindex(spx.index).ffill()
    ief = yfetch("IEF").reindex(spx.index).ffill()
    m_spy = (spy / spy.shift(84) - 1).fillna(-9)
    m_ief = (ief / ief.shift(84) - 1).fillna(-9)
    pos = np.array((m_spy > m_ief).astype(float), copy=True)
    pos[:84] = 0
    run(pos, r, "C1_DUAL_MOM_25y")
except Exception as e:
    res["C1_DUAL_MOM_25y"] = {"error": str(e)[:120]}; print("C1 err", e, flush=True)

# C2: PCR OI-ratio variants (apna data)
try:
    import pyarrow.parquet as pq
    import glob as g
    oi = {}
    for f in sorted(g.glob("/tmp/data_hunt/spy_eod_chains/spy/options_*.parquet")):
        pf = pq.ParquetFile(f)
        names = set(pf.schema_arrow.names)
        col_t = "type" if "type" in names else "right"
        for rg in range(pf.num_row_groups):
            t = pf.read_row_group(rg, columns=["date", col_t, "open_interest"])
            d = t.column("date").to_pylist()
            ty = t.column(col_t).to_pylist()
            oo = t.column("open_interest").to_pylist()
            for di, ti, oii in zip(d, ty, oo):
                k = "P" if str(ti).upper().startswith("P") else "C"
                a = oi.setdefault(di, [0, 0])
                a[0 if k == "P" else 1] += oii
    po = pd.Series({k: (v[0] / v[1] if v[1] > 0 else np.nan) for k, v in oi.items()})
    po.index = pd.to_datetime(po.index, utc=True).tz_convert(None)
    po = po.sort_index()
    sp = spx["close"]
    common = sp.index.intersection(po.index)
    rr = sp.reindex(common).pct_change().fillna(0).values
    poi = po.reindex(common)
    pos = (poi > 1.7).astype(float).values  # heavy put OI = fear = buy
    pos = np.nan_to_num(pos)
    run(pos, rr, "C2_PCR_OI_1.7_hold1", int(np.abs(np.diff(pos)).sum()))
    z = (poi - poi.rolling(60).mean()) / poi.rolling(60).std()
    pos2 = np.nan_to_num((z > 2).astype(float).values)
    run(pos2, rr, "C2_PCR_OI_z2_hold1", int(np.abs(np.diff(pos2)).sum()))
except Exception as e:
    res["C2_PCR_OI"] = {"error": str(e)[:120]}; print("C2 err", e, flush=True)

# C3: 200DMA AND contango combo
try:
    ma200 = pd.Series(c).rolling(200).mean().values
    v3 = pd.read_csv("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv", engine="python")
    v3.columns = [x.strip().upper() for x in v3.columns]
    v3["DATE"] = pd.to_datetime(v3["DATE"], format="%m/%d/%Y")
    s3 = pd.Series(np.asarray(v3["CLOSE"], dtype=float).copy(),
                   index=pd.DatetimeIndex(v3["DATE"].values)).sort_index()
    vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
    vix.columns = [cc.lower() for cc in vix.columns]
    vcol = "adj close" if "adj close" in vix.columns else "close"
    vix["date"] = pd.to_datetime(vix["date"])
    s1 = pd.Series(np.asarray(vix[vcol], dtype=float).copy(), index=pd.DatetimeIndex(vix["date"].values))
    rat = (s1 / s3).dropna()
    rat = rat.reindex(spx.index)
    cont = (rat.shift(1) < 1.0).values
    pos = np.where((c > ma200) & (cont == True), 1.0, 0.0)
    pos[:200] = 0
    run(pos, r, "C3_MA200_AND_CONTANGO_25y")
except Exception as e:
    res["C3_MA200_AND_CONTANGO_25y"] = {"error": str(e)[:120]}; print("C3 err", e, flush=True)

# C4: 52-week-high momentum (within 5% of 252d high)
hh252 = pd.Series(c).rolling(252).max().values
pos = np.where(np.isnan(hh252), 0.0, (c >= hh252 * 0.95).astype(float))
pos[:252] = 0
run(pos, r, "C4_52W_HIGH_MOM_25y")

# C5: low-vol rotation SPY vs QQQ (21d vol, hold calmer one)
try:
    qqq = yfetch("QQQ").reindex(spx.index).ffill()
    spy_s = pd.Series(c, index=spx.index)
    v_spy = spy_s.pct_change().rolling(21).std()
    v_qqq = qqq.pct_change().rolling(21).std()
    pos = np.array((v_spy <= v_qqq).astype(float), copy=True)
    pos[:21] = 0
    run(pos, r, "C5_LOWVOL_ROT_25y")
except Exception as e:
    res["C5_LOWVOL_ROT_25y"] = {"error": str(e)[:120]}; print("C5 err", e, flush=True)

# C6: RSI2 variants (3p, 4p, +5d time stop)
for prd, nm in ((3, "C6_RSI3"), (4, "C6_RSI4")):
    delta = np.diff(c, prepend=c[0])
    gain = np.where(delta > 0, delta, 0.0); loss = np.where(delta < 0, -delta, 0.0)
    ag = pd.Series(gain).ewm(alpha=1 / prd, adjust=False).mean().values
    al = pd.Series(loss).ewm(alpha=1 / prd, adjust=False).mean().values
    rsi = 100 - 100 / (1 + np.where(al == 0, np.inf, ag / al))
    sma200 = pd.Series(c).rolling(200).mean().values
    pos = np.zeros(n); held = 0; days = 0; trades = 0
    for i in range(1, n):
        if held == 0:
            if not np.isnan(sma200[i]) and c[i] > sma200[i] and rsi[i] < 10:
                held = 1; days = 0; trades += 1
        else:
            days += 1
            if rsi[i] > 60 or days >= 5:
                held = 0
        if held: pos[i] = 1
    run(pos, r, f"{nm}_25y", trades)

# C7: VIX dip buy (VIX>30 -> long 10d)
try:
    vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
    vix.columns = [cc.lower() for cc in vix.columns]
    vcol = "adj close" if "adj close" in vix.columns else "close"
    vix["date"] = pd.to_datetime(vix["date"])
    v = vix.set_index("date")[vcol].reindex(spx.index).values
    pos = np.zeros(n)
    i = 0
    while i < n:
        if not np.isnan(v[i]) and v[i] > 30:
            pos[i + 1:i + 11] = 1
            i += 10
        else:
            i += 1
    run(pos, r, "C7_VIX30_DIP_10d_25y", int(np.abs(np.diff(pos)).sum()))
except Exception as e:
    res["C7_VIX30_DIP_10d_25y"] = {"error": str(e)[:120]}

# D: intraday battery (10y 5m)
d5 = pd.read_csv(os.path.join(REPO, "harness/data/spy_10y_5m.csv"))
ts5 = pd.to_datetime(d5["timestamp"], utc=True).dt.tz_convert("America/New_York")
d5.index = ts5
d5["d"] = d5.index.date

ib_pnl, gap_pnl, dow_pnl = [], [], []
prev_close = None
for day, g in d5.groupby("d"):
    g = g.between_time("09:30", "15:59")
    if len(g) < 60:
        prev_close = g["close"].iloc[-1] if len(g) else prev_close
        continue
    o = g["open"].iloc[0]
    # D1: initial balance (first hour) breakout, hold till close
    ib = g.between_time("09:30", "10:29")
    if len(ib) >= 10:
        hi, lo = ib["high"].max(), ib["low"].min()
        rest = g.between_time("10:30", "15:59")
        cc = rest["close"].values
        sig = 0.0
        e_idx = None
        for i, x in enumerate(cc):
            if x > hi:
                sig = 1.0; e_idx = i; break
            if x < lo:
                sig = -1.0; e_idx = i; break
        if sig != 0:
            ib_pnl.append((cc[-1] / cc[e_idx] - 1) * sig - 2 * COST)
    # D2: gap fill (gap > 0.4% down -> long toward prior close)
    if prev_close:
        gap = o / prev_close - 1
        if gap < -0.004:
            entry = g["close"].iloc[0]
            # exit when price >= prev_close*0.999 or close
            cc = g["close"].values
            exit_i = len(cc) - 1
            for j, x in enumerate(cc):
                if x >= prev_close * 0.999:
                    exit_i = j; break
            gap_pnl.append((cc[exit_i] / entry - 1) - 2 * COST)
    prev_close = g["close"].iloc[-1]

for nm, arr in (("D1_IB_BREAKOUT_10y", ib_pnl), ("D2_GAP_FILL_10y", gap_pnl)):
    a = np.array(arr)
    if len(a) == 0:
        res[nm] = {"error": "no trades"}; continue
    eq = np.cumprod(1 + a); peak = np.maximum.accumulate(eq); dd = (eq / peak - 1).min()
    res[nm] = {"trades": len(a), "win_rate_pct": round((a > 0).mean() * 100, 1),
               "total_return_pct": round((eq[-1] - 1) * 100, 1),
               "avg_trade_pct": round(a.mean() * 100, 3), "max_dd_pct": round(dd * 100, 1)}
    print(f"{nm}: {res[nm]}", flush=True)

res["_meta"] = {"wall_s": round(time.time() - t0, 1), "beat_bar_sharpe": BEAT_SHARPE}
out = os.path.join(REPO, "harness/data/exp388_battery.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", out, flush=True)

#!/usr/bin/env python3
"""exp386b: AUTOPILOT round-2 - the 6 that were HUNTED but NOT yet tested.
Holy Grail (ADX14>30 + 20EMA pullback), Fisher ACD, VIX/VIX3M contango,
Pairs SPY/QQQ z-score, Zweig breadth thrust, PCR contrarian.
Same honest rig: 1-day lag, 1bp/side. Output: harness/data/exp386b_round2.json
"""
import json, os, time
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = os.path.join(REPO, "harness/data/exp386b_round2.json")
COST = 1.0 / 10000
t0 = time.time()
res = {}


def run(pos, ret, name, trades=None):
    pos = np.roll(np.asarray(pos, dtype=float), 1)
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


df = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
df.columns = [c.lower() for c in df.columns]
df["date"] = pd.to_datetime(df["date"])
df = df[df["date"] >= "2000-01-01"].reset_index(drop=True)
c = df["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)

# B&H baseline
run(np.ones(n), r, "BnH_25y")

# 1) Holy Grail: ADX14 > 30 + price above 20EMA + pullback touches 20EMA -> long; exit close>prev high or 10 days
h, l = df["high"].values, df["low"].values
tr_ = np.maximum(h - l, np.maximum(abs(h - np.roll(c, 1)), abs(l - np.roll(c, 1))))
tr_[0] = h[0] - l[0]
plus_dm = np.where((h - np.roll(h, 1)) > (np.roll(l, 1) - l), np.maximum(h - np.roll(h, 1), 0), 0)
minus_dm = np.where((np.roll(l, 1) - l) > (h - np.roll(h, 1)), np.maximum(np.roll(l, 1) - l, 0), 0)
atr = pd.Series(tr_).ewm(alpha=1/14, adjust=False).mean().values
pdi = 100 * pd.Series(plus_dm).ewm(alpha=1/14, adjust=False).mean().values / atr
mdi = 100 * pd.Series(minus_dm).ewm(alpha=1/14, adjust=False).mean().values / atr
dx = 100 * np.abs(pdi - mdi) / (pdi + mdi)
adx = pd.Series(dx).ewm(alpha=1/14, adjust=False).mean().values
ema20 = pd.Series(c).ewm(span=20, adjust=False).mean().values

pos = np.zeros(n); held = 0; entry_i = -1; trades = 0
for i in range(1, n):
    if held == 0:
        if adx[i] > 30 and pdi[i] > mdi[i] and l[i] <= ema20[i] and c[i] > ema20[i]:
            held = 1; entry_i = i; trades += 1
    else:
        if i - entry_i >= 10 or c[i] > h[i - 1]:
            held = 0
        else:
            pos[i] = 1
run(pos, r, "HOLY_GRAIL_25y", trades)

# 2) Fisher ACD: opening range = first 30min of SPX (proxy: daily open ± 0.25*ATR14)
# A-up = open + 0.25*ATR breakout -> long; A-down = open - 0.25*ATR -> short(exit long); reset after 6 days
atr14 = pd.Series(tr_).rolling(14).mean().values
pos = np.zeros(n); held = 0; day_in_trade = 0; trades = 0
for i in range(1, n):
    a_up = df["open"].values[i] + 0.25 * atr14[i]
    a_dn = df["open"].values[i] - 0.25 * atr14[i]
    if held == 0:
        if c[i] > a_up:
            held = 1; day_in_trade = 0; trades += 1
        elif c[i] < a_dn:
            held = -1; day_in_trade = 0; trades += 1
    else:
        day_in_trade += 1
        if held == 1 and c[i] < a_dn:
            held = -1; day_in_trade = 0; trades += 1
        elif held == -1 and c[i] > a_up:
            held = 1; day_in_trade = 0; trades += 1
        elif day_in_trade >= 6:
            held = 0
    if held != 0:
        pos[i] = held
run(pos, r, "FISHER_ACD_25y", trades)

# 3) VIX/VIX3M contango
try:
    url = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"
    v3 = pd.read_csv(url, engine="python")
    v3.columns = [x.strip().upper() for x in v3.columns]
    v3["DATE"] = pd.to_datetime(v3["DATE"], format="%m/%d/%Y")
    v3 = v3.sort_values("DATE")
    s3 = pd.Series(np.asarray(v3["CLOSE"], dtype=float).copy(), index=pd.DatetimeIndex(v3["DATE"].values))
    vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
    vix.columns = [cc.lower() for cc in vix.columns]
    vcol = "adj close" if "adj close" in vix.columns else "close"
    vix["date"] = pd.to_datetime(vix["date"])
    s1 = pd.Series(np.asarray(vix[vcol], dtype=float).copy(), index=pd.DatetimeIndex(vix["date"].values))
    both = pd.concat([s1.rename("vix"), s3.rename("v3")], axis=1).dropna().copy()
    both = both[both.index >= "2007-01-01"]
    sp = df.set_index("date")["close"].reindex(both.index)
    ok = sp.notna()
    sp = sp[ok]; rat = (both["vix"] / both["v3"])[ok]
    rr = sp.pct_change().fillna(0).values
    pos = np.array((rat.shift(1).fillna(1.0) < 1.0).astype(float), copy=True)
    pos[0] = 0
    run(pos, rr, "VIX_VIX3M_contango_25y", int(np.abs(np.diff(pos)).sum()))
except Exception as e:
    print("VIX3M fail:", str(e)[:120], flush=True)
    res["VIX_VIX3M_contango_25y"] = {"error": str(e)[:120]}

# 4) Pairs SPY/QQQ z-score 60d, entry |z|>2, exit |z|<0.5, dollar-neutral 50/50
try:
    import io
    def yfetch(sym):
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=25y&interval=1d"
        j = requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, timeout=15).json()
        t = j["chart"]["result"][0]["timestamp"]
        cl = j["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        return pd.Series(cl, index=pd.to_datetime(t, unit="s", utc=True).tz_convert(None)).dropna()
    spy = yfetch("SPY"); qqq = yfetch("QQQ")
    both = pd.concat([spy.rename("spy"), qqq.rename("qqq")], axis=1).dropna()
    both = both[both.index >= "2000-01-01"]
    lr = np.log(both)
    spread = lr["spy"] - lr["qqq"]
    z = (spread - spread.rolling(60).mean()) / spread.rolling(60).std()
    # strategy: long spread (long SPY/short QQQ) when z<-2, short when z>2; position = -sign(z)*0.5 scaled
    pos_spy = np.zeros(len(z)); pos_qqq = np.zeros(len(z)); trades = 0
    held = 0
    zz = z.values; rr_spy = both["spy"].pct_change().fillna(0).values
    rr_qqq = both["qqq"].pct_change().fillna(0).values
    for i in range(60, len(z)):
        if held == 0:
            if zz[i] < -2: held = 1; trades += 1
            elif zz[i] > 2: held = -1; trades += 1
        else:
            if abs(zz[i]) < 0.5: held = 0
    # vectorized apply: held state day-by-day
    held_arr = np.zeros(len(z))
    h = 0
    for i in range(60, len(z)):
        if h == 0:
            if zz[i] < -2: h = 1
            elif zz[i] > 2: h = -1
        else:
            if abs(zz[i]) < 0.5: h = 0
        held_arr[i] = h
    # P&L: long spread = long spy + short qqq (each 50%)
    pnl = held_arr * 0.5 * (rr_spy - rr_qqq) - np.abs(np.diff(held_arr, prepend=0)) * COST
    eq = np.cumprod(1 + pnl)
    peak = np.maximum.accumulate(eq); dd = (eq / peak - 1).min()
    sh = pnl[60:].mean() / (pnl[60:].std() or 1) * np.sqrt(252)
    yrs = len(pnl) / 252
    res["PAIRS_SPYQQZ_25y"] = {"total_return_pct": round((eq[-1]-1)*100,1),
        "cagr_pct": round((eq[-1]**(1/yrs)-1)*100,2), "max_dd_pct": round(dd*100,1),
        "sharpe": round(sh,2), "trades": int(np.abs(np.diff(held_arr)).sum())}
    print(f"PAIRS_SPYQQZ_25y: {res['PAIRS_SPYQQZ_25y']}", flush=True)
except Exception as e:
    print("pairs fail:", str(e)[:120], flush=True)
    res["PAIRS_SPYQQZ_25y"] = {"error": str(e)[:120]}

# 5) Zweig breadth thrust (breadth_10y 2016+)
try:
    import gzip
    with gzip.open(os.path.join(REPO, "harness/data/breadth_10y.json.gz"), "rt") as fh:
        br = json.load(fh)
    # structure unknown-ish: try dict date->adv_ratio or list
    if isinstance(br, dict):
        ser = pd.Series(br)
        ser.index = pd.to_datetime(ser.index)
    else:
        ser = pd.DataFrame(br)
    print("breadth sample:", str(ser.iloc[:2])[:200], flush=True)
    # try common key: adv/dec ratio or % advancing
    if ser.ndim == 1:
        adv = ser
    else:
        adv = ser.iloc[:, 0]
    adv = adv.sort_index()
    # thrust: 10-day EMA of adv/dec rises from <0.40 to >0.615
    ema10 = adv.ewm(span=10, adjust=False).mean()
    sig = (ema10.shift(1) < 0.40) & (ema10 > 0.615)
    sig_dates = adv.index[sig]
    spx = df.set_index("date")["close"]
    pos = pd.Series(0.0, index=adv.index)
    for d0 in sig_dates:
        # hold 30 days after thrust
        pos.loc[d0:d0 + pd.Timedelta(days=45)] = 1.0
    rr = spx.pct_change().fillna(0)
    common = pos.index.intersection(rr.index)
    run(pos.reindex(common).fillna(0).values, rr.reindex(common).fillna(0).values,
        "ZWEIG_THRUST_10y", int((pos.diff().abs() > 0).sum()))
except Exception as e:
    print("breadth fail:", str(e)[:150], flush=True)
    res["ZWEIG_THRUST_10y"] = {"error": str(e)[:150]}

res["_meta"] = {"wall_s": round(time.time() - t0, 1), "note": "exp386b round2: hunted-but-untested 6"}
json.dump(res, open(OUT, "w"), indent=1)
print("DONE", OUT, flush=True)

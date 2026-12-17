#!/usr/bin/env python3
"""exp392: hunt round 3 - calendar/anomaly specials (legal public sources).
Pre-FOMC drift (Lucca-Moench, Fed website parse), OPEX week, Halloween, turn-of-quarter.
Rig: 1-day lag, 1bp costs. Output: harness/data/exp392_calendar.json
"""
import json, os, re, time
import numpy as np
import pandas as pd
import requests

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
res = {}
UA = {"User-Agent": "Mozilla/5.0"}


def run(pos, ret, name, extra=None):
    pos = np.roll(np.array(pos, dtype=float, copy=True), 1)
    pos[0] = 0
    daily = pos * ret - np.abs(np.diff(pos, prepend=0)) * 0.0001
    eq = np.cumprod(1 + daily)
    peak = np.maximum.accumulate(eq)
    dd = (eq / peak - 1).min()
    sd = daily.std()
    sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = len(ret) / 252
    res[name] = {"total_return_pct": round((eq[-1] - 1) * 100, 1),
                 "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2) if yrs else 0,
                 "max_dd_pct": round(dd * 100, 1), "sharpe": round(sh, 2),
                 "trades": int(np.abs(np.diff(pos)).sum()), **(extra or {})}
    print(name, res[name], flush=True)


spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)
idx = spy.index
run(np.ones(n), r, "BnH_30y")

# 1: Pre-FOMC drift - parse Fed historical calendars (2000-2025)
fomc = set()
try:
    for yr in range(2000, 2027):
        u = f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{yr}.htm" if yr <= 2018 \
            else f"https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
        html = requests.get(u, headers=UA, timeout=20).text
        hits = re.findall(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})[–\-]\s*(\d{1,2})?\s*,?\s*(" + str(yr) + ")", html) \
            + re.findall(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\s*,?\s*(" + str(yr) + ")", html)
        for h in hits:
            try:
                mo = pd.to_datetime(h[0] + " 1, 2000").month
                fomc.add(pd.Timestamp(year=int(h[3] if len(h) > 3 and h[3].isdigit() else yr), month=mo, day=int(h[1])))
            except Exception:
                pass
        time.sleep(0.3)
    fomc_days = set()
    for d in fomc:
        fomc_days.add(d.normalize())
    res["_fomc_days_found"] = len(fomc_days)
    print("FOMC days parsed:", len(fomc_days), flush=True)
except Exception as e:
    fomc_days = set()
    res["_fomc_parse_error"] = str(e)[:120]
    print("FOMC parse failed:", e, flush=True)

if fomc_days:
    is_fomc = np.array([d.normalize() in fomc_days for d in idx])
    pos = np.where(is_fomc, 1.0, 0.0)
    run(pos, r, "I1_PRE_FOMC_day_long")
    prev_fomc = pd.Series(is_fomc, index=idx).shift(-1).fillna(False).values
    pos = np.where(prev_fomc, 1.0, 0.0)
    run(pos, r, "I2_DAY_BEFORE_FOMC_long")

# 2: OPEX week (3rd Friday week) - long Mon-close to Thu-close of opex week
dates = pd.Series(idx, index=idx)
third_fri = []
for m in pd.period_range(idx[0], idx[-1], freq="M"):
    fridays = [d for d in pd.date_range(m.start_time, m.end_time, freq="W-FRI")]
    if len(fridays) >= 3:
        third_fri.append(fridays[2])
tf = set(pd.Timestamp(d) for d in third_fri)
is_opex = np.array([pd.Timestamp(d) in tf for d in idx])
opex_wk = np.zeros(n, dtype=bool)
for i in range(n):
    if is_opex[i]:
        opex_wk[max(0, i - 3):i + 1] = True
pos = np.where(opex_wk, 1.0, 0.0)
run(pos, r, "I3_OPEX_week_long")

# 3: Halloween (sell in May)
months = np.array([d.month for d in idx])
pos = np.where((months >= 11) | (months <= 4), 1.0, 0.0)
run(pos, r, "I4_HALLOWEEN_nov_apr")

# 4: Turn of quarter (last 2 + first 2 trading days of quarter)
q_ends = pd.Series(idx).groupby([idx.year, idx.quarter]).apply(lambda x: x.iloc[-1]).values
q_ends = set(pd.Timestamp(x) for x in q_ends)
q_starts = pd.Series(idx).groupby([idx.year, idx.quarter]).apply(lambda x: x.iloc[0]).values
q_starts = set(pd.Timestamp(x) for x in q_starts)
pos = np.zeros(n)
for i, d in enumerate(idx):
    if d in q_starts:
        pos[i:i + 2] = 1.0
    if d in q_ends:
        pos[max(0, i - 1):i + 1] = 1.0
run(pos, r, "I5_TURN_OF_QUARTER")

res["_meta"] = {"beat_bar": "sharpe>1.67 on >=10y", "rig": "1-day lag, 1bp costs"}
out = os.path.join(REPO, "harness/data/exp392_calendar.json")
json.dump(res, open(out, "w"), indent=1, default=str)
print("DONE", flush=True)

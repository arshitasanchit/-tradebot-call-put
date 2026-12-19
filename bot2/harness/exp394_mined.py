#!/usr/bin/env python3
"""exp394: GitHub strategy MINING - 476 real strategy files (freqtrade collections, 5.7k+5.6k star repos).
Method: extract entry-condition ATOMS (indicator/op/threshold) from populate_entry_trend,
evaluate each as standalone long rule on SPY daily 30y (1-day lag, 1bp cost).
Honesty: multiple-testing - report N and best Sharpe; Bonferroni-style skepticism.
Output: harness/data/exp394_mined.json
"""
import glob, json, os, re
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"

spy = pd.read_csv(os.path.join(REPO, "harness/data/spy_daily_1996_2026_yahoo.csv.gz"))
spy.columns = [c.lower() for c in spy.columns]
spy["date"] = pd.to_datetime(spy["date"])
spy = spy.set_index("date").sort_index()
c = spy["close"].values
r = np.zeros(len(c)); r[1:] = c[1:] / c[:-1] - 1
n = len(c)

FEAT = {}
FEAT["open"] = spy["open"].values
FEAT["close"] = c
FEAT["high"] = spy["high"].values
FEAT["low"] = spy["low"].values
FEAT["volume"] = spy["volume"].values


def colval(name):
    name = name.lower()
    if name in FEAT:
        return FEAT[name]
    m = re.match(r"(rsi|ema|sma|wma|tema|t3|cci|mfi|adx|atr|stoch|stochf|bb|bb_lowerband|bb_middleband|bb_upperband|macd|macdsignal|macdhist|fastk|fastd|vwap|obv|roc|willr|uo|dx|ppo|apo|tsf|linearreg)(?:_?(.*))?$", name)
    if not m:
        return None
    base, tail = m.group(1), m.group(2) or ""
    nums = re.findall(r"\d+(?:\.\d+)?", tail)
    p = float(nums[0]) if nums else None
    key = f"{base}_{tail}"
    if key in FEAT:
        return FEAT[key]
    s = pd.Series(c)
    if base == "rsi":
        per = int(p or 14)
        d = np.diff(c, prepend=c[0])
        g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0)
        ag = pd.Series(g).ewm(alpha=1 / per, adjust=False).mean()
        al = pd.Series(l).ewm(alpha=1 / per, adjust=False).mean()
        v = 100 - 100 / (1 + ag / al.replace(0, np.inf))
    elif base in ("ema", "sma", "wma", "tema", "t3"):
        per = int(p or 20)
        v = s.ewm(span=per, adjust=False).mean() if base in ("ema", "tema", "t3") else s.rolling(per).mean()
    elif base == "cci":
        per = int(p or 20)
        tp = (spy["high"] + spy["low"] + c) / 3
        v = (tp - tp.rolling(per).mean()) / (0.015 * tp.rolling(per).std())
    elif base == "mfi":
        per = int(p or 14)
        tp = (spy["high"] + spy["low"] + c) / 3
        mf = tp * spy["volume"]
        pos_m = mf.where(tp > tp.shift(1), 0).rolling(per).sum()
        neg_m = mf.where(tp < tp.shift(1), 0).rolling(per).sum()
        v = 100 - 100 / (1 + pos_m / neg_m.replace(0, np.inf))
    elif base == "adx":
        per = int(p or 14)
        up = spy["high"].diff(); dn = -spy["low"].diff()
        plus = np.where((up > dn) & (up > 0), up, 0.0)
        minus = np.where((dn > up) & (dn > 0), dn, 0.0)
        tr = pd.concat([spy["high"] - spy["low"], (spy["high"] - pd.Series(c).shift()).abs(),
                        (spy["low"] - pd.Series(c).shift()).abs()], axis=1).max(axis=1)
        atr = tr.ewm(alpha=1 / per, adjust=False).mean()
        pdi = 100 * pd.Series(plus).ewm(alpha=1 / per, adjust=False).mean() / atr
        mdi = 100 * pd.Series(minus).ewm(alpha=1 / per, adjust=False).mean() / atr
        dx = 100 * (pdi - mdi).abs() / (pdi + mdi).replace(0, np.inf)
        v = dx.ewm(alpha=1 / per, adjust=False).mean()
    elif base == "atr":
        per = int(p or 14)
        tr = pd.concat([spy["high"] - spy["low"], (spy["high"] - pd.Series(c).shift()).abs(),
                        (spy["low"] - pd.Series(c).shift()).abs()], axis=1).max(axis=1)
        v = tr.rolling(per).mean()
    elif base in ("bb_lowerband", "bb_middleband", "bb_upperband"):
        per, k = 20, 2.0
        if tail:
            ks = re.findall(r"(\d+(?:\.\d+)?)", tail)
            per = int(ks[0]) if ks else 20
            k = float(ks[1]) if len(ks) > 1 else 2.0
        mids = s.rolling(per).mean(); sds = s.rolling(per).std()
        v = mids - k * sds if base == "bb_lowerband" else (mids + k * sds if base == "bb_upperband" else mids)
    elif base == "macd":
        v = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean()
    elif base == "macdsignal":
        macd = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean()
        v = macd.ewm(span=9, adjust=False).mean()
    elif base == "macdhist":
        macd = s.ewm(span=12, adjust=False).mean() - s.ewm(span=26, adjust=False).mean()
        v = macd - macd.ewm(span=9, adjust=False).mean()
    elif base in ("stoch", "stochf", "fastk"):
        per = int(p or 14)
        hh = spy["high"].rolling(per).max(); ll = spy["low"].rolling(per).min()
        v = 100 * (c - ll) / (hh - ll).replace(0, np.inf)
    elif base == "fastd":
        v = FEAT.get("fastk_14", None)
        if v is None:
            per = 14
            hh = spy["high"].rolling(per).max(); ll = spy["low"].rolling(per).min()
            fk = 100 * (c - ll) / (hh - ll).replace(0, np.inf)
            v = pd.Series(fk).rolling(3).mean()
    elif base == "vwap":
        v = (spy["high"] + spy["low"] + c) / 3
    elif base == "obv":
        v = (np.sign(np.diff(c, prepend=c[0])) * spy["volume"]).cumsum()
    elif base == "roc":
        per = int(p or 12)
        v = s.pct_change(per)
    elif base == "willr":
        per = int(p or 14)
        hh = spy["high"].rolling(per).max(); ll = spy["low"].rolling(per).min()
        v = -100 * (hh - c) / (hh - ll).replace(0, np.inf)
    elif base == "dx":
        return None
    elif base in ("ppo", "apo", "tsf", "linearreg", "uo"):
        return None
    else:
        return None
    FEAT[key] = np.asarray(v, dtype=float)
    return FEAT[key]


# mine atoms
cond_re = re.compile(r"dataframe\[['\"](\w+)['\"]\]\s*(<=|>=|<|>|==)\s*([\w\.\[\]'\"]+)")
atoms = {}
files = sorted(glob.glob("/tmp/strategies/*.py"))
for f in files:
    try:
        src = open(f, encoding="utf-8", errors="ignore").read()
    except Exception:
        continue
    m = re.search(r"def populate_entry_trend.*?(?=\ndef |\Z)|def populate_buy_trend.*?(?=\ndef |\Z)", src, re.S)
    if not m:
        continue
    body = m.group(0)
    for cm in cond_re.finditer(body):
        lhs, op, rhs = cm.group(1).lower(), cm.group(2), cm.group(3)
        rhs_c = rhs.strip().strip("'\"").lower()
        atoms[(lhs, op, rhs_c)] = atoms.get((lhs, op, rhs_c), 0) + 1

print("files:", len(files), "distinct atoms:", len(atoms), flush=True)

lv = colval("close")
results = {}
tested = 0
for (lhs, op, rhs), cnt in sorted(atoms.items(), key=lambda x: -x[1]):
    a = colval(lhs)
    if a is None:
        continue
    b = colval(rhs) if rhs and (rhs[0].isalpha() or rhs[0] == "_") else None
    if b is not None:
        thr = b
        thr_s = rhs
    else:
        try:
            thr_s = float(rhs)
            thr = np.full(n, thr_s)
        except Exception:
            continue
    if a.shape[0] != thr.shape[0] if isinstance(thr, np.ndarray) else False:
        continue
    with np.errstate(invalid="ignore", divide="ignore"):
      try:
        if op == "<":
            cond = a < thr
        elif op == ">":
            cond = a > thr
        elif op == "<=":
            cond = a <= thr
        elif op == ">=":
            cond = a >= thr
        else:
            continue
      except Exception:
        continue
    cond = np.nan_to_num(cond.astype(float), nan=0.0).astype(bool)
    if cond.sum() < 60 or cond.sum() > 0.95 * n:
        continue
    pos = np.where(cond, 1.0, 0.0)
    pos = np.roll(pos, 1); pos[0] = 0
    daily = pos * r - np.abs(np.diff(pos, prepend=0)) * 0.0001
    eq = np.cumprod(1 + daily)
    peak = np.maximum.accumulate(eq)
    dd = (eq / peak - 1).min()
    sd = daily.std()
    sh = daily.mean() / sd * np.sqrt(252) if sd > 0 else 0
    yrs = n / 252
    tag = f"{lhs}{op}{rhs_c}"
    results[tag] = {"used_in": cnt, "days_on": int(cond.sum()), "net_pct": round((eq[-1] - 1) * 100, 1),
                    "cagr_pct": round((eq[-1] ** (1 / yrs) - 1) * 100, 2), "max_dd_pct": round(dd * 100, 1),
                    "sharpe": round(sh, 2)}
    tested += 1

ranked = sorted(results.items(), key=lambda x: -x[1]["sharpe"])
res = {"meta": {"files_mined": len(files), "distinct_atoms": len(atoms), "rules_tested": tested,
                "rig": "SPY 30y daily, 1-day lag, 1bp cost, long-while-condition-true",
                "multiple_testing_note": f"best-of-{tested} needs inflated bar; Sharpe>1.67 pre-registered BEAT bar"},
       "top20_by_sharpe": {k: v for k, v in ranked[:20]},
       "bottom5": {k: v for k, v in ranked[-5:]},
       "all": results}
out = os.path.join(REPO, "harness/data/exp394_mined.json")
json.dump(res, open(out, "w"), indent=1)
print("TESTED:", tested, flush=True)
for k, v in ranked[:15]:
    print(k, v, flush=True)
print("DONE", flush=True)

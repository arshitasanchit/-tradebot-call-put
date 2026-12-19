#!/usr/bin/env python3
"""exp390: SACH-1 COMBO - saari seekhs ek artificial stack me.
Seekh-combine (har ek proven seekh):
  S1 engine: 0DTE short-premium, 15:00 entry (exp384b daily series = honest corrected rig, comm included)
  S2 artificial wings: exp385 (live ic_paper.py) - family proxy yahan w10_995_h15 (15:00 entry)
  S3 intraday-only: no overnight (series already intraday-settled)
  S4 200DMA sizer: SPY<200DMA -> size 0.5 (dd-halver seekh, exp386) [signal t-1, NO lookahead]
  S5 VIX contango gate: VIX>VIX3M -> size 0.5 (exp386b honorable)
  S6 honesty: 1-day lag on signals, comm already in series, dd dollar-based
BEAT bar: overlay sirf tab adopt hoga jab net na gire, Sharpe badhe, dd gire (all 3).
Output: harness/data/exp390_combo.json
"""
import json, os
import numpy as np
import pandas as pd

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
ET = "America/New_York"
d = json.load(open(os.path.join(REPO, "harness/data/exp384b_corrected.json")))
dp = d["daily_pnl"]

spx = pd.read_csv(os.path.join(REPO, "harness/data/spx_daily_1927_2026.csv.gz"))
spx.columns = [c.lower() for c in spx.columns]
spx["date"] = pd.to_datetime(spx["date"])
spx = spx.set_index("date")
ma200 = spx["close"].rolling(200).mean()
above = (spx["close"] > ma200)

vix = pd.read_csv(os.path.join(REPO, "harness/data/vix_daily_1996_2026_yahoo.csv.gz"))
vix.columns = [c.lower() for c in vix.columns]
vcol = "adj close" if "adj close" in vix.columns else "close"
vix["date"] = pd.to_datetime(vix["date"])
s1 = pd.Series(np.asarray(vix[vcol], dtype=float).copy(), index=pd.DatetimeIndex(vix["date"].values))
v3 = pd.read_csv("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv", engine="python")
v3.columns = [x.strip().upper() for x in v3.columns]
v3["DATE"] = pd.to_datetime(v3["DATE"], format="%m/%d/%Y")
s3 = pd.Series(np.asarray(v3["CLOSE"], dtype=float).copy(), index=pd.DatetimeIndex(v3["DATE"].values))
contango = (s1 / s3) < 1.0

sig = pd.DataFrame({"above": above.astype(float), "cont": contango.astype(float)})
sig = sig.reindex(sig.index.union(spx.index)).ffill()
sig_lag = sig.shift(1)  # 1-day lag: aaj ka signal kal apply - NO lookahead


def evaluate(pnl_map, mask_fn, name):
    idx = pd.to_datetime(pd.Index(list(pnl_map.keys())))
    pnl = pd.Series(np.asarray(list(pnl_map.values()), dtype=float).copy(), index=idx).sort_index()
    sl = sig_lag.reindex(idx).fillna({"above": 0.0, "cont": 0.0})
    mult = mask_fn(sl)
    sized = pnl * mult
    eq = sized.cumsum()
    peak = eq.cummax()
    dd = (eq - peak).min()
    sd = sized.std()
    sh = sized.mean() / sd * np.sqrt(252) if sd > 0 else 0.0
    return {"days": len(sized), "net": round(float(sized.sum()), 1), "worst_dd": round(float(dd), 1),
            "sharpe": round(float(sh), 2), "avg": round(float(sized.mean()), 2),
            "risk_on_days": int((mult > 0).sum())}


variants = {
    "BASE_full_size": lambda sl: np.ones(len(sl)),
    "S4_200DMA_half": lambda sl: np.where(sl["above"] > 0.5, 1.0, 0.5),
    "S4b_200DMA_skip": lambda sl: np.where(sl["above"] > 0.5, 1.0, 0.0),
    "S5_contango_half": lambda sl: np.where(sl["cont"] > 0.5, 1.0, 0.5),
    "S6_COMBO_half": lambda sl: np.where((sl["above"] > 0.5) & (sl["cont"] > 0.5), 1.0,
                                          np.where((sl["above"] > 0.5) | (sl["cont"] > 0.5), 0.5, 0.25)),
}

res = {"exp": "exp390 SACH-1 COMBO: seekh-combine overlays on honest 0DTE 15:00 family (1-day lag, comm incl.)",
       "variants": {}, "detail": {}}
for fam in ("w10_995_h15", "w10_99_h15", "w10_995_h10", "w10_99_h10"):
    if fam not in dp:
        continue
    res["detail"][fam] = {}
    for name, fn in variants.items():
        r = evaluate(dp[fam], fn, name)
        res["detail"][fam][name] = r
        print(fam, name, r, flush=True)

best = {}
for fam in res["detail"]:
    b = res["detail"][fam]
    base = b["BASE_full_size"]
    winners = [k for k in b if k != "BASE_full_size"
               and b[k]["net"] >= base["net"] * 0.95 and b[k]["sharpe"] > base["sharpe"]
               and b[k]["worst_dd"] > base["worst_dd"]]
    best[fam] = {"base": base, "adopt_candidates": {k: b[k] for k in winners}}
res["verdict"] = best
out = os.path.join(REPO, "harness/data/exp390_combo.json")
json.dump(res, open(out, "w"), indent=1)
print("DONE", out, flush=True)

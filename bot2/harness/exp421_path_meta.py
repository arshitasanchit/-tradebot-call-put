"""exp421 — META-LABELING v2: INTRADAY-PATH FEATURES + SIDE-SPECIFIC (exp420 bridge).

exp420 root-cause: entry-causal daily/context features me signal absent — residual =
intraday path noise. Bridge (a): entry ke waqt ka INTRADAY PATH naapo (sirf CLOSED
bars, ts < etime — Pine-style next-bar-open fill ke pehle ka data, look-ahead zero).

Features (entry-time, all causal):
  vwap_dist  = (close - vwap_so_far)/close*100
  hi_dist    = (close - day_high_so_far)/close*100
  lo_dist    = (close - day_low_so_far)/close*100
  vel3/vel12 = 15min/1h momentum %
  bars_into  = day ke kitne bars band ho chuke
  last3_rng  = last-3-bar range %
  dist_open  = (close - day_open)/close*100
  atr14      = 14-bar mean range %

Pre-registered trials (multiple-testing sach): 2 models x 2 thresholds + 2 side-strata
AUC = 6 trials. CV wahi exp420 purged folds (comparability). Impact sim scan-stage only.
Chunkkit: ye data-prep + CV hai, standalone backtest nahi; koi PnL-sim ka decision
sirf engine re-run + bake-bar 5/5 pe.
"""
import bisect, csv, glob, json, os
from collections import defaultdict
from datetime import datetime, timezone

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import log_loss, roc_auc_score

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "harness", "data", "exp421_path_meta_results.json")

# ---------- trades ----------
trades = []
for f in sorted(glob.glob("/tmp/exp419ml/trades_*.json")):
    trades.extend(json.load(open(f)))
trades.sort(key=lambda t: t["ts"])
assert len(trades) == 4149

# ---------- 5m bars ----------
path = os.path.join(REPO, "harness", "data", "spy_10y_5m.csv")
days = defaultdict(list)
with open(path) as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        ts = datetime.fromisoformat(row[0])
        if ts.tzinfo:
            ts = ts.astimezone(timezone.utc).replace(tzinfo=None)
        days[ts.date().isoformat()].append(
            (ts, float(row[1]), float(row[2]), float(row[3]), float(row[4]), float(row[5])))

FEATS = ["vwap_dist", "hi_dist", "lo_dist", "vel3", "vel12", "bars_into",
         "last3_rng", "dist_open", "atr14", "side_put", "tod"]

def path_feats(t):
    dy = t["ts"]
    et = datetime.fromisoformat(t["etime"]).astimezone(timezone.utc).replace(tzinfo=None) \
        if datetime.fromisoformat(t["etime"]).tzinfo else datetime.fromisoformat(t["etime"])
    bars = [b for b in days.get(dy, []) if b[0] < et]
    if len(bars) < 4:
        return None
    c = bars[-1][4]
    cpv = cpv_vol = 0.0
    hi = lo = bars[0][4]
    for _, o, h, l, cl, v in bars:
        cpv += (h + l + cl) / 3 * v
        cpv_vol += v
        hi = max(hi, h)
        lo = min(lo, l)
    vwap = cpv / cpv_vol if cpv_vol else c
    closes = [b[4] for b in bars]
    i3 = max(0, len(bars) - 3)
    i12 = max(0, len(bars) - 12)
    l3h = max(b[2] for b in bars[i3:])
    l3l = min(b[3] for b in bars[i3:])
    rngs = [(b[2] - b[3]) / b[4] * 100 for b in bars[-14:]]
    return [
        (c - vwap) / c * 100, (c - hi) / c * 100, (c - lo) / c * 100,
        (c - closes[i3]) / c * 100, (c - closes[i12]) / c * 100, float(len(bars)),
        (l3h - l3l) / c * 100, (c - bars[0][1]) / c * 100,
        float(np.mean(rngs)), 1.0 if t["side"] == "put" else 0.0, float(t["tod"]),
    ]

X, y, meta = [], [], []
for t in trades:
    f = path_feats(t)
    if f is None:
        continue
    X.append(f)
    y.append(1.0 if t["pnl"] > 0 else 0.0)
    meta.append(t)
X = np.array(X)
y = np.array(y)
print(f"matrix {X.shape}, win-rate {y.mean():.3f}")

# ---------- purged CV (exp420 folds) ----------
uniq_days = sorted({t["ts"] for t in meta})
K = 5
fold_sz = len(uniq_days) // K

def run_cv(make_model, name, idx=None):
    idx = list(range(len(meta))) if idx is None else idx
    oos_p = np.full(len(idx), np.nan)
    oos_y = np.full(len(idx), np.nan)
    for k in range(K):
        lo, hi = k * fold_sz, (k + 1) * fold_sz if k < K - 1 else len(uniq_days)
        test_days = set(uniq_days[lo:hi])
        emb = {uniq_days[max(0, lo - 1)], uniq_days[min(len(uniq_days) - 1, hi)]}
        te = [pos for pos in range(len(idx)) if meta[idx[pos]]["ts"] in test_days]
        tr = [pos for pos in range(len(idx))
              if meta[idx[pos]]["ts"] not in test_days and meta[idx[pos]]["ts"] not in emb]
        if not tr or not te:
            continue
        tr_i = [idx[pos] for pos in tr]
        m = make_model()
        m.fit(X[tr_i], y[tr_i])
        p = m.predict_proba(X[[idx[pos] for pos in te]])[:, 1]
        for o, pos in enumerate(te):
            oos_p[pos] = p[o]
            oos_y[pos] = y[idx[pos]]
    mask = ~np.isnan(oos_p)
    ll = log_loss(oos_y[mask], oos_p[mask], labels=[0, 1])
    auc = roc_auc_score(oos_y[mask], oos_p[mask])
    base_ll = log_loss(oos_y[mask], np.full(mask.sum(), oos_y[mask].mean()))
    print(f"[{name}] ll {ll:.4f} (base {base_ll:.4f}) AUC {auc:.4f} n={int(mask.sum())}")
    return dict(name=name, ll=round(ll, 4), base_ll=round(base_ll, 4),
                auc=round(auc, 4), lift=round(base_ll - ll, 4), pred=oos_p.copy())

res_lr = run_cv(lambda: LogisticRegression(max_iter=2000, C=0.5), "logreg")
res_dt = run_cv(lambda: DecisionTreeClassifier(max_depth=4, min_samples_leaf=50,
                                               random_state=7), "tree_d4")
res_side = {}
for side, lbl in (("call", "CALL"), ("put", "PUT")):
    idx = [i for i, t in enumerate(meta) if t["side"] == side]
    r = run_cv(lambda: LogisticRegression(max_iter=2000, C=0.5), f"logreg_{lbl}", idx)
    res_side[lbl] = {k: v for k, v in r.items() if k != "pred"}

def filter_impact(pred, th):
    keep, cut = [], []
    for i, t in enumerate(meta):
        (cut if pred[i] < th else keep).append(t)
    def stats(trs):
        daily = defaultdict(float)
        for t in trs:
            daily[t["ts"]] += t["pnl"]
        eq = peak = dd = 0.0
        for d in sorted(daily):
            eq += daily[d]
            peak = max(peak, eq)
            dd = min(dd, eq - peak)
        return dict(net=round(sum(t["pnl"] for t in trs), 2), trades=len(trs),
                    dd=round(dd, 2), cut_n=len(cut),
                    cut_wr=round(sum(1 for t in cut if t["pnl"] > 0) / len(cut), 3) if cut else None,
                    cut_pnl=round(sum(t["pnl"] for t in cut), 2))
    return dict(th=th, **stats(keep))

best = res_lr if res_lr["lift"] > res_dt["lift"] else res_dt
impacts = [filter_impact(best["pred"], th) for th in (0.50, 0.45)]

out = dict(
    exp="exp421_path_meta_v2",
    date="2026-12-18",
    trades=len(meta),
    base_win_rate=round(float(y.mean()), 4),
    cv={k: {kk: vv for kk, vv in r.items() if kk != "pred"} for k, r in
        (("logreg", res_lr), ("tree_d4", res_dt))},
    side_specific=res_side,
    best_model=best["name"],
    filter_impacts=impacts,
    pre_registered_trials=6,
    verdict=None,
)
aucs = [res_lr["auc"], res_dt["auc"], res_side["CALL"]["auc"], res_side["PUT"]["auc"]]
if max(aucs) < 0.56:
    out["verdict"] = ("NO-EDGE (v2, positive proof): best OOS AUC "
                      f"{max(aucs):.3f} < 0.56 pre-registered bar — intraday-path features bhi "
                      "per-trade outcome predict nahi karte. exp420 ka root-cause confirm: "
                      "residual = intraday path NOISE hi hai, signal nahi. "
                      "Meta-labeling family TERMINAL (v1+v2, 14 trials total, zero AUC>0.56). "
                      "SETU: is family ka agla bridge DATA-CLASS unlock (IV/OI features) — "
                      "indicator/price-space me kuch nahi bacha.")
else:
    out["verdict"] = f"CANDIDATE: max AUC {max(aucs):.3f} >= 0.56 — engine-knob + bake-bar 5/5 chahiye"
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps({k: out[k] for k in ("cv", "side_specific", "filter_impacts", "verdict")}, indent=1)[:2200])
print("SAVED", OUT)

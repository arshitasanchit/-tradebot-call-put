"""exp420 — META-LABELING PILOT (AFML/Lopez de Prado, BOOK#6) on bot's own 10y trades.

AFML doctrine applied:
- Primary signal = bot (proven, live-12y); meta-model sirf TRADE/NO-TRADE decide karta hai.
- Labels: y = 1 if trade pnl > 0 (win). Triple-barrier lite (0DTE intraday — 1-bar horizon).
- PURGED time-series K-fold CV (k=5, contiguous by date, 1-day embargo/purge each side
  of test fold) — standard k-fold finance me FAIL karta hai (AFML Ch7).
- Features SIRF entry-time-causal: side, tod, pdchg, entry-type flags, dow,
  prev-VIX, VIX-252d-pctl, DMA200-below, gap. Exit-info (bars/reason/peak) EXCLUDED.
- Models: LogisticRegression + shallow DecisionTree (bagging family preferred; boosting
  avoid — AFML: overfit > underfit risk).
- Multiple-testing note: ye SCAN hai — koi bhi candidate engine-knob + bake-bar 5/5 ke
  bina BAKE nahi hoga. n=4,149 chhota hai (AFML: SE = sd/sqrt(n)).
- Chunkkit discipline: trade extraction engine ke apne 120-chunk STATE-CARRY pipeline se
  (exp189_batch JOBS, staged /tmp/exp419ml/trades_*.json); koi standalone sim is round me
  chunkkit.run_state_carry(verify=True) ke bina nahi.
"""
import csv, glob, gzip, json, os
from collections import defaultdict
from datetime import date

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import log_loss, roc_auc_score

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "harness", "data", "exp420_metalabel_results.json")

# ---------- trades (engine 120-chunk extract) ----------
trades = []
for f in sorted(glob.glob("/tmp/exp419ml/trades_*.json")):
    trades.extend(json.load(open(f)))
trades.sort(key=lambda t: t["ts"])
assert len(trades) == 4149, f"trade count mismatch {len(trades)}"

# ---------- causal daily context (full history) ----------
dpath = os.path.join(REPO, "harness", "data", "spy_daily_1996_2026_yahoo.csv.gz")
dates, closes, opens = [], [], []
with gzip.open(dpath, "rt") as f:
    r = csv.reader(f)
    hdr = next(r)
    ci, oi = hdr.index("Close"), hdr.index("Open")
    for row in r:
        if len(row) > ci and row[ci]:
            dates.append(row[0])
            closes.append(float(row[ci]))
            opens.append(float(row[oi]))
dma200_days = set()
for i in range(200, len(closes)):
    if closes[i - 1] < sum(closes[i - 200:i]) / 200.0:
        dma200_days.add(dates[i])

vix_d, vix_v = [], []
with open(os.path.join(REPO, "harness", "data", "fred_vixcls.csv")) as f:
    r = csv.reader(f)
    next(r)
    for row in r:
        if len(row) >= 2 and row[1] not in (".", ""):
            vix_d.append(row[0])
            vix_v.append(float(row[1]))

import bisect

def prev_vix(dy):
    i = bisect.bisect_left(vix_d, dy)
    return vix_v[i - 1] if i > 0 else None

def vix_pctl(dy):
    i = bisect.bisect_left(vix_d, dy)
    if i < 60:
        return None
    win = sorted(vix_v[max(0, i - 252):i])
    pv = vix_v[i - 1]
    return sum(1 for x in win if x <= pv) / len(win)

def gap_pct(dy):
    i = bisect.bisect_left(dates, dy)
    if i == 0:
        return None
    pc = closes[i - 1]
    o = opens[i]
    return (o / pc - 1.0) * 100.0 if pc > 0 and o > 0 else None

def prev_close_chg(dy):
    i = bisect.bisect_left(dates, dy)
    if i < 1:
        return None
    pc = closes[i - 1]
    ppc = closes[i - 2] if i >= 2 else None
    return (pc / ppc - 1.0) * 100.0 if ppc else None

# ---------- feature matrix (entry-time causal only) ----------
FEATS = ["side_put", "tod", "pdchg", "pdchg_null", "m15", "bs", "brkdn", "rsilo_rec",
         "bf", "gc", "zsup", "div", "opbelow", "pma_dn_anti", "pma_up_anti", "orb",
         "doji", "nocsd", "dow", "pvix", "vpctl", "dma200_below", "gap", "pcchg"]

X, y, meta = [], [], []
for t in trades:
    dy = t["ts"]
    pdchg = t.get("pdchg")
    pv = prev_vix(dy)
    vp = vix_pctl(dy)
    gp = gap_pct(dy)
    pc = prev_close_chg(dy)
    X.append([
        1.0 if t["side"] == "put" else 0.0,
        float(t["tod"]),
        float(pdchg) if pdchg is not None else 0.0,
        1.0 if pdchg is None else 0.0,
        1.0 if t.get("m15") else 0.0,
        float(t.get("bs", 0) or 0),
        1.0 if t.get("brkdn") else 0.0,
        1.0 if t.get("rsilo_rec") else 0.0,
        1.0 if t.get("bf") else 0.0,
        1.0 if t.get("gc") else 0.0,
        1.0 if t.get("zsup") else 0.0,
        1.0 if t.get("div") else 0.0,
        1.0 if t.get("opbelow") else 0.0,
        1.0 if t.get("pma_dn_anti") else 0.0,
        1.0 if t.get("pma_up_anti") else 0.0,
        1.0 if t.get("orb") else 0.0,
        1.0 if t.get("doji") else 0.0,
        1.0 if t.get("nocsd") else 0.0,
        float(date(int(dy[:4]), int(dy[5:7]), int(dy[8:10])).weekday()),
        float(pv) if pv is not None else 0.0,
        float(vp) if vp is not None else 0.5,
        1.0 if dy in dma200_days else 0.0,
        float(gp) if gp is not None else 0.0,
        float(pc) if pc is not None else 0.0,
    ])
    y.append(1.0 if t["pnl"] > 0 else 0.0)
    meta.append(t)
X = np.array(X)
y = np.array(y)
print(f"matrix {X.shape}, base win-rate {y.mean():.3f}")

# ---------- purged time-series K-fold (k=5 contiguous by date, 1-day embargo) ----------
uniq_days = sorted({t["ts"] for t in trades})
day_idx = {d: i for i, d in enumerate(uniq_days)}
K = 5
n_days = len(uniq_days)
fold_sz = n_days // K

def run_cv(make_model, name):
    oos_pred = np.full(len(trades), np.nan)
    oos_y = np.full(len(trades), np.nan)
    fold_stats = []
    fi_acc = np.zeros(X.shape[1])
    for k in range(K):
        lo, hi = k * fold_sz, (k + 1) * fold_sz if k < K - 1 else n_days
        test_days = set(uniq_days[lo:hi])
        emb_lo = uniq_days[max(0, lo - 1)]
        emb_hi = uniq_days[min(n_days - 1, hi - 1 + 1)]
        tr_i = [i for i, t in enumerate(trades)
                if t["ts"] not in test_days and not (emb_lo <= t["ts"] <= emb_hi)]
        te_i = [i for i, t in enumerate(trades) if t["ts"] in test_days]
        if not tr_i or not te_i:
            continue
        m = make_model()
        m.fit(X[tr_i], y[tr_i])
        p = m.predict_proba(X[te_i])[:, 1]
        for j, i in enumerate(te_i):
            oos_pred[i] = p[j]
            oos_y[i] = y[i]
        fold_stats.append(log_loss(y[te_i], p, labels=[0, 1]))
        if hasattr(m, "feature_importances_"):
            fi_acc += m.feature_importances_
    mask = ~np.isnan(oos_pred)
    ll = log_loss(oos_y[mask], oos_pred[mask], labels=[0, 1])
    auc = roc_auc_score(oos_y[mask], oos_pred[mask])
    base_ll = log_loss(oos_y[mask], np.full(mask.sum(), y[mask].mean()))
    print(f"[{name}] OOS log-loss {ll:.4f} (base {base_ll:.4f}) AUC {auc:.4f} "
          f"n={int(mask.sum())} folds_ll={[round(s, 4) for s in fold_stats]}")
    return dict(name=name, ll=round(ll, 4), base_ll=round(base_ll, 4),
                auc=round(auc, 4), pred=oos_pred.copy(), fi=(fi_acc / max(1, K)).tolist(),
                lift=round(base_ll - ll, 4))

res_lr = run_cv(lambda: LogisticRegression(max_iter=2000, C=0.5), "logreg")
res_dt = run_cv(lambda: DecisionTreeClassifier(max_depth=4, min_samples_leaf=50,
                                               random_state=7), "tree_d4")

# ---------- loss-filter impact sim (daily-aggregated equity, scan-stage approx) ----------
def filter_impact(pred, th):
    keep_pnl, cut = [], []
    for i, t in enumerate(meta):
        (cut if pred[i] < th else keep_pnl).append(t)
    def eq_maxdd(trs):
        daily = defaultdict(float)
        for t in trs:
            daily[t["ts"]] += t["pnl"]
        eq, peak, dd = 0.0, 0.0, 0.0
        for d in sorted(daily):
            eq += daily[d]
            peak = max(peak, eq)
            dd = min(dd, eq - peak)
        return sum(t["pnl"] for t in trs), len(trs), round(dd, 2)
    base = eq_maxdd(meta)
    kept = eq_maxdd(keep_pnl)
    cut_n = len(cut)
    cut_win = sum(1 for t in cut if t["pnl"] > 0)
    cut_pnl = sum(t["pnl"] for t in cut)
    return dict(th=th, net=kept[0], trades=kept[1], dd=kept[2],
                cut_n=cut_n, cut_win_rate=round(cut_win / cut_n, 3) if cut_n else None,
                cut_pnl=round(cut_pnl, 2))

best = res_dt if res_dt["lift"] > res_lr["lift"] else res_lr
impacts = [filter_impact(best["pred"], th) for th in (0.50, 0.45, 0.40, 0.35)]

fi = sorted(zip(FEATS, best["fi"]), key=lambda kv: -kv[1])[:8]
out = dict(
    exp="exp420_metalabel_pilot",
    date="2026-12-18",
    trades=4149,
    base_win_rate=round(float(y.mean()), 4),
    cv=dict(lr={k: v for k, v in res_lr.items() if k != "pred"},
            tree={k: v for k, v in res_dt.items() if k != "pred"}),
    best_model=best["name"],
    feature_importance_top=[dict(feat=f, imp=round(float(i), 4)) for f, i in fi],
    filter_impacts=impacts,
    notes="PURGED 5-fold time-series CV (1-day embargo). Scan-stage dd approx = daily-aggregated "
          "equity (chunk-level exact dd sirf engine re-run pe). Koi bake nahi — sirf pilot evidence. "
          "Multiple-testing: threshold grid 4 values = 4 trials; candidate ko bake-bar 5/5 chahiye.",
    discipline="chunkkit: trade-extract = engine 120-chunk STATE-CARRY pipeline (staged, resume-safe); "
               "koi standalone sim chunkkit.run_state_carry(verify=True) ke bina nahi.",
)
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps({k: out[k] for k in ("best_model", "filter_impacts")}, indent=1))
print("FI top:", fi)
print("SAVED", OUT)

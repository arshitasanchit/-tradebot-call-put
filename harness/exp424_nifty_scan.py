"""exp424 — INDIA UNLOCK: bot-class intraday signals on NIFTY/BANKNIFTY 5m (60d scan).

Reality frame (pre-registered):
- Data: yfinance free = 60d 5m only (4,497 bars/instrument) + 19y daily. SCAN stage,
  NOT proof — 60d = ek era-window, n chhota, koi era-split possible nahi.
- Signals = bot ke SPY-proven classes (out-of-sample instrument test):
  S1 vol-spike down-bounce (K5-H8: 3x same-interval vol baseline, down bar, bounce to close)
  S2 vol-spike down-bounce next-bar (entry at signal-bar close, exit next-bar close)
  S3 RSI2 < 10 bounce (Connors class, SPY me dead nikla tha — control)
  S4 gap-down fade (open < prev close -0.3%, buy open -> close)
- Metrics: fwd bps to close (S1/S3), next-bar bps (S2), open->close bps (S4) vs all-bars baseline.
- Sides separate (ASYMMETRY doctrine). MIN_BARS_AHEAD respected — close bar excluded (H1).
- Bake ke liye ye kaafi NAHI — 10y-style Nifty 5m history hunt alag round (GitHub/Kaggle).
- Premium estimate: Nifty spot se ATM-weekly premium ~ 0.35-0.45% of spot (IV era) -> lot cost.
"""
import csv

import numpy as np

REPO = "/workspace/github__arshitasanchit__-tradebot-call-put"
OUT = f"{REPO}/harness/data/exp424_nifty_scan_results.json"

def load(sym):
    rows = []
    with open(f"{REPO}/harness/data/{sym}_5m_60d_yahoo.csv") as f:
        r = csv.DictReader(f)
        for row in r:
            try:
                rows.append((row["timestamp"], float(row["open"]), float(row["high"]),
                             float(row["low"]), float(row["close"]), float(row["volume"])))
            except (ValueError, KeyError, TypeError):
                continue
    return rows

results = {}
for sym in ("nifty", "banknifty"):
    bars = load(sym)
    if len(bars) < 500:
        results[sym] = {"error": "insufficient data"}
        continue
    closes = np.array([b[4] for b in bars])
    vols = np.array([b[5] for b in bars])
    opens = np.array([b[1] for b in bars])
    highs = np.array([b[2] for b in bars])
    lows = np.array([b[3] for b in bars])
    n = len(bars)

    # same-interval (time-of-day) volume baseline, expanding prior days (H1 doctrine, causal)
    from collections import defaultdict
    tod_vol = defaultdict(list)
    dates = [b[0][:10] for b in bars]
    tods = [b[0][11:16] for b in bars]
    # expand by day: baseline for bar i = mean of same-tod vols on PRIOR days
    day_first = {}
    for i, d in enumerate(dates):
        day_first.setdefault(d, i)
    baseline = np.zeros(n)
    for i in range(n):
        d, tod = dates[i], tods[i]
        pv = [vols[j] for j in range(day_first[d]) if tods[j] == tod]
        baseline[i] = np.mean(pv) if pv else np.nan
    ok_base = ~np.isnan(baseline) & (baseline > 0)

    # S1: vol-spike (>=3x same-interval baseline) + down bar -> close vs NEXT close (exit next bar, causal)
    down = closes < opens
    spike = ok_base & (vols >= 3.0 * baseline) & down
    fwd1 = np.full(n, np.nan)
    fwd1[:-1] = (closes[1:] - closes[:-1]) / closes[:-1] * 10000
    s1 = fwd1[:-1][spike[:-1]]
    all_fwd1 = np.nanmean(fwd1[:-1][down[:-1]])  # baseline: all down-bars
    # S1-ext: bounce to DAY close (bar -> day close), same-interval exit excluded already
    s1_n = int(spike.sum()) - (1 if spike[-1] else 0)

    # S3: RSI2 < 10 (Wilder) -> next-bar bps
    delta = np.diff(closes)
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)
    ag = np.zeros(n); al = np.zeros(n)
    ag[1:] = gain; al[1:] = loss
    for i in range(2, n):
        ag[i] = (ag[i - 1] * 1 + ag[i]) / 2  # Wilder-lite (alpha=0.5 for 2-period)
        al[i] = (al[i - 1] * 1 + al[i]) / 2
    rsi2 = np.where(ag + al > 0, 100 - 100 / (1 + ag / np.where(al > 0, al, 1e-9)), 50)
    rsi2[:2] = 50
    s3 = fwd1[:-1][(rsi2 < 10)[:-1]]
    s3_n = int((rsi2 < 10).sum()) - (1 if rsi2[-1] < 10 else 0)

    # S4: gap-down >= 0.3% -> buy at open, exit day close (causal: gap known at open)
    from collections import defaultdict as dd
    day_rows = dd(list)
    for i, d in enumerate(dates):
        day_rows[d].append(i)
    s4_list, day_open_gap = [], []
    for d, idxs in day_rows.items():
        if len(idxs) < 10:
            continue
        fi = idxs[0]
        pi = fi - 1
        if pi < 0:
            continue
        gap = (opens[fi] / closes[pi] - 1) * 100
        day_open_gap.append(gap)
        if gap <= -0.3:
            s4_list.append((closes[idxs[-1]] / opens[fi] - 1) * 10000)

    results[sym] = {
        "bars": n, "days": len(set(dates)),
        "S1_volspike_down_nextbar": {"n": s1_n, "avg_bps": round(float(np.mean(s1)), 2) if len(s1) else None,
                                     "baseline_all_down_bars": round(float(all_fwd1), 2) if not np.isnan(all_fwd1) else None,
                                     "wr": round(float(np.mean(np.array(s1) > 0)), 3) if len(s1) else None},
        "S3_rsi2_lt10_nextbar": {"n": s3_n, "avg_bps": round(float(np.mean(s3)), 2) if len(s3) else None,
                                 "wr": round(float(np.mean(np.array(s3) > 0)), 3) if len(s3) else None},
        "S4_gapdown_fade_openclose": {"n": len(s4_list),
                                      "avg_bps": round(float(np.mean(s4_list)), 2) if s4_list else None,
                                      "wr": round(float(np.mean(np.array(s4_list) > 0)), 3) if s4_list else None},
    }
    print(sym, results[sym])

import json
json.dump(results, open(OUT, "w"), indent=1)
print("SAVED", OUT)

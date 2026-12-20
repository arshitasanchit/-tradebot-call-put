#!/usr/bin/env python3
"""exp471 — CHOP-DAY UP-DOWN PATTERN SURGERY (user order: "dead time ka raaz nikalo").
Question: kitni niche-giri ke baad kaise upar jaata hai (aur ulta)? Chop din me kya
bounce-pattern hai jo trend din me nahi?
Method (knowledge study, entry-time observable): 1-min close-to-close sign runs.
Run of k DOWN bars = k consecutive negative 1-min returns; ENTRY at close AFTER k-th
down bar completes (c[j+1]). Stats: P(next bar reverses), mean next-bar move, mean
move over next 5/15 bars, MFE in 15 bars. Split: CHOP (|day move|<0.3%) vs TREND(>=0.7%).
Study B: tradeable bounce — buy at that entry, exit +15/+30 bars; PnL % + win%.
DOWN bounce = CE side, UP fade = PE side (buy-only system).
Sources: kaggle nifty+banknifty spot 2020-24, india_1min NIFTY 2021-25.
Honest bar: mean edge >= 0.10% of spot AND consistent across sources.
"""
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd
import numpy as np

OUTD = V.OUTD
KAG = V.KAG
SPOTD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                      '..', '..', 'harness', 'data', 'india_1min'))

CHOP_T, TREND_T = 0.003, 0.007
KS = (1, 2, 3, 5, 8, 10)


def day_bars_kag(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    for f in glob.glob(os.path.join(KAG, f'{sub}_data', f'{sub}_spot', '*', '*',
                                    f'{sub}_spot*.csv')):
        m = re.search(r'_spot(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        try:
            df = pd.read_csv(f, usecols=['close'])
        except Exception:
            continue
        yield date, df['close'].astype(float).to_numpy()


def day_bars_india1min():
    for yr in ('2021', '2022', '2023', '2024', '2025'):
        f = os.path.join(SPOTD, f'NIFTY50_1min_{yr}.csv')
        if not os.path.exists(f):
            continue
        try:
            df = pd.read_csv(f, usecols=['Timestamp', 'Close'])
        except Exception:
            continue
        day = df['Timestamp'].astype(str).str[:10]
        for d, g in df.groupby(day):
            yield d, g['Close'].astype(float).to_numpy()


def run_stats(closes, tag, rows_a, rows_b):
    c = closes
    n = len(c) - 1  # number of returns
    if n < 60:
        return
    r = np.diff(c)
    sign = np.sign(r)
    day_ret = c[-1] / c[0] - 1
    dtype = 'CHOP' if abs(day_ret) < CHOP_T else ('TREND' if abs(day_ret) >= TREND_T else 'MID')
    i = 0
    while i < n:
        s = sign[i]
        if s == 0:
            i += 1
            continue
        j = i
        while j + 1 < n and sign[j + 1] == s:
            j += 1
        k = j - i + 1
        side = 'DOWN' if s < 0 else 'UP'
        e = j + 1  # entry bar index in c (close AFTER k-th bar of run completes)
        if e <= n - 1:
            entry = c[e]
            nxt = r[e] if e <= n - 1 else None
            w5 = c[min(e + 5, n)] / entry - 1
            w15 = c[min(e + 15, n)] / entry - 1
            seg = c[e:min(e + 16, n + 1)]
            mfe15 = ((seg.max() - entry) if side == 'DOWN' else (entry - seg.min())) / entry if len(seg) else 0.0
            for kb in KS:
                if k < kb:
                    continue
                rows_a.append({'src': tag, 'dtype': dtype, 'side': side, 'k': kb,
                               'next_rev': 1 if (nxt is not None and np.sign(nxt) != s) else 0,
                               'next_ret': (nxt / entry) if nxt is not None else np.nan,
                               'w5': w5, 'w15': w15, 'mfe15': mfe15})
            for kb in (5, 8):
                if k == kb:
                    rows_b.append({'src': tag, 'dtype': dtype, 'side': side, 'k': kb,
                                   'p15': c[min(e + 15, n)] / entry - 1,
                                   'p30': c[min(e + 30, n)] / entry - 1})
        i = j + 1


def agg_a(rows):
    df = pd.DataFrame(rows)
    out = {}
    for dt in ('ALL', 'CHOP', 'TREND'):
        sub = df if dt == 'ALL' else df[df['dtype'] == dt]
        for side in ('DOWN', 'UP'):
            for k in KS:
                g = sub[(sub['side'] == side) & (sub['k'] == k)]
                if len(g) < 100:
                    continue
                out[f'{dt}|{side}|k{k}'] = {
                    'n': int(len(g)),
                    'P_reverse_next': round(float(g['next_rev'].mean()), 3),
                    'next_bar_%': round(float(g['next_ret'].mean() * 100), 4),
                    'w5_%': round(float(g['w5'].mean() * 100), 4),
                    'w15_%': round(float(g['w15'].mean() * 100), 4),
                    'mfe15_%': round(float(g['mfe15'].mean() * 100), 4),
                }
    return out


def agg_b(rows):
    df = pd.DataFrame(rows)
    out = {}
    for dt in ('ALL', 'CHOP', 'TREND'):
        sub = df if dt == 'ALL' else df[df['dtype'] == dt]
        for side in ('DOWN', 'UP'):
            for k in (5, 8):
                g = sub[(sub['side'] == side) & (sub['k'] == k)]
                if len(g) < 50:
                    continue
                for ex in ('p15', 'p30'):
                    out[f'{dt}|{side}|k{k}|{ex}'] = {
                        'n': int(len(g)),
                        'mean_%': round(float(g[ex].mean() * 100), 4),
                        'win%': round(float((g[ex] > 0).mean() * 100), 1),
                    }
    return out


def main():
    rows_a, rows_b = [], []
    for inst in ('NIFTY', 'BANKNIFTY'):
        for date, closes in day_bars_kag(inst):
            run_stats(closes, f'KAG-{inst}', rows_a, rows_b)
        print(f'kag {inst} done', flush=True)
    for date, closes in day_bars_india1min():
        run_stats(closes, 'I1M-NIFTY', rows_a, rows_b)
    print('india1min done', flush=True)

    a = agg_a(rows_a)
    b = agg_b(rows_b)
    with open(os.path.join(OUTD, 'exp471_results.json'), 'w') as f:
        json.dump({'studyA_run_stats': a, 'studyB_trades': b,
                   'comment': 'exp471 chop-day up-down run surgery (entry AFTER k-th bar); '
                              'DOWN bounce = CE side, UP fade = PE side; '
                              'honest bar mean edge >= 0.10% consistent across sources.'},
                  f, indent=1)
    print('--- STUDY A ---', flush=True)
    for k2, v in a.items():
        print(k2, v, flush=True)
    print('--- STUDY B (trades) ---', flush=True)
    for k2, v in b.items():
        print(k2, v, flush=True)


if __name__ == '__main__':
    main()

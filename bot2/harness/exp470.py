#!/usr/bin/env python3
"""exp470 — DEAD-WEEK DETECTOR (user order, LAST filter-test).
Ilaaj-hunt for the 17-day chop-streak. Signal is ENTRY-TIME OBSERVABLE (previous days'
data only — no lookahead): dead flag = sum(|daily % move|) of last N trading days < T.
Variants (N,T): (3,1.0%) (5,1.0%) (3,1.5%) (5,1.5%) x {SKIP, HALF}.
Sources: kaggle 2020-24 (NIFTY+BANKNIFTY non-king max-3) + dhan NIFTY 2021-26 (exp466b BASE).
Spots: kaggle spot files + india_1min NIFTY (dhan era).
Success bar: variant total > BASE (skipped days count 0 — denominator = ALL days).
Honest prior: 14/14 filter-tests failed; this is the 15th and LAST.
"""
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
KAG = V.KAG
SPOTD = os.path.join(BASE := os.path.dirname(os.path.abspath(__file__)), '..', '..', 'harness', 'data', 'india_1min')
SPOTD = os.path.normpath(SPOTD)


def daily_moves_kag(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    out = {}
    for f in glob.glob(os.path.join(KAG, f'{sub}_data', f'{sub}_spot', '*', '*', f'{sub}_spot*.csv')):
        m = re.search(r'_spot(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        try:
            df = pd.read_csv(f, usecols=['close'])
            out[date] = float(df['close'].iloc[-1]) / float(df['close'].iloc[0]) - 1
        except Exception:
            pass
    return out


def daily_moves_india1min():
    """NIFTY daily % move from harness india_1min files (2015-2026) — for dhan era."""
    out = {}
    for f in glob.glob(os.path.join(SPOTD, 'NIFTY50_1min_*.csv')):
        yr = re.search(r'_(\d{4})\.csv$', f)
        yr = yr.group(1) if yr else None
        try:
            df = pd.read_csv(f)
            col = 'Timestamp' if 'Timestamp' in df.columns else 'Date'
            ts = df[col].astype(str)
            day = ts.str[:10]
            cl = df['Close'].astype(float)
            tmp = pd.DataFrame({'d': day, 'c': cl})
            g = tmp.groupby('d')['c']
            mv = g.last() / g.first() - 1
            for d, v in mv.items():
                if isinstance(d, str) and len(d) == 10:
                    out[d] = v
        except Exception:
            continue
    return out


def dead_flags(moves, N, T):
    """date -> dead flag from previous N days (sorted)."""
    dates = sorted(moves)
    pos = {d: i for i, d in enumerate(dates)}
    flags = {}
    for d in dates:
        i = pos[d]
        if i < N:
            flags[d] = False
            continue
        tot = sum(abs(moves[dates[i - k]]) for k in range(1, N + 1))
        flags[d] = tot < T / 100.0
    return flags


def main():
    results = {}
    # ---- kaggle ----
    day_rows = []
    for inst in ('NIFTY', 'BANKNIFTY'):
        rows = [json.loads(l) for l in open(os.path.join(OUTD, 'exp462_trades.jsonl'))]
        b = [r for r in rows if r['sys'] == 'BRK-ALL' and r['inst'] == inst
             and not V.king_day(inst, r['date']) and r['n'] <= 3]
        df = pd.DataFrame(b)
        if df.empty:
            continue
        d = df.groupby('date')['rs'].sum()
        for date, rs in d.items():
            day_rows.append({'inst': inst, 'date': date, 'rs': rs})
    kag = pd.DataFrame(day_rows)
    moves = {'NIFTY': daily_moves_kag('NIFTY'), 'BANKNIFTY': daily_moves_kag('BANKNIFTY')}
    base_kag = kag['rs'].sum()
    print('KAGGLE BASE max-3 non-king:', round(base_kag, 0), '(', len(kag), 'inst-days )', flush=True)
    res_k = {'BASE': round(base_kag, 0)}
    for N in (3, 5):
        for T in (1.0, 1.5):
            fl = {i: dead_flags(moves[i], N, T) for i in moves}
            skip = half = 0.0
            nskip = nhalf = 0
            for _, r in kag.iterrows():
                dead = fl[r['inst']].get(r['date'], False)
                if dead:
                    half += r['rs'] * 0.5
                    nhalf += 1
                else:
                    skip += r['rs']
                    nskip += 1
            res_k[f'N{N}_T{T}_SKIP'] = round(skip, 0)
            res_k[f'N{N}_T{T}_HALF'] = round(half, 0)
            dead_kag = kag[kag.apply(lambda r: fl[r['inst']].get(r['date'], False), axis=1)]
            res_k[f'N{N}_T{T}_deadsum'] = round(dead_kag['rs'].sum(), 0)
            res_k[f'N{N}_T{T}_deadn'] = int(len(dead_kag))
    results['KAGGLE'] = res_k
    print(json.dumps(res_k, indent=1), flush=True)

    # ---- dhan NIFTY ----
    rows = [json.loads(l) for l in open(os.path.join(OUTD, 'exp466b_dhan.jsonl'))]
    d = pd.DataFrame(rows)
    db = d[d['cfg'] == 'BASE'].groupby('date')['rs'].sum()
    mvn = daily_moves_india1min()
    mvn = {k: v for k, v in mvn.items() if '2021-11-01' <= k}
    base_d = db.sum()
    print('DHAN BASE max-3 non-king NIFTY:', round(base_d, 0), '(', len(db), 'din )', flush=True)
    res_d = {'BASE': round(base_d, 0)}
    for N in (3, 5):
        for T in (1.0, 1.5):
            fl = dead_flags(mvn, N, T)
            skip = half = 0.0
            for date, rs in db.items():
                if fl.get(date, False):
                    half += rs * 0.5
                else:
                    skip += rs
            res_d[f'N{N}_T{T}_SKIP'] = round(skip, 0)
            res_d[f'N{N}_T{T}_HALF'] = round(half, 0)
            deadsum = sum(rs for date, rs in db.items() if fl.get(date, False))
            res_d[f'N{N}_T{T}_deadsum'] = round(deadsum, 0)
    results['DHAN'] = res_d
    print(json.dumps(res_d, indent=1), flush=True)

    verdict = {'comment': 'exp470 dead-week detector — SUCCESS BAR: variant > BASE. '
                          '15th and final filter-test (14/14 prior failed).'}
    with open(os.path.join(OUTD, 'exp470_results.json'), 'w') as f:
        json.dump({'results': results, 'verdict': verdict}, f, indent=1, default=float)


if __name__ == '__main__':
    main()

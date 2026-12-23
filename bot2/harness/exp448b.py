#!/usr/bin/env python3
"""exp448b.py — A4-N24 next-expiry EOD-approximation (BANKNIFTY only; NSE EOD
has no NIFTY files, and no keyless 1-min next-expiry source exists).
For each BN BASE trade day (exp447 BASE rows): same ATM strike, compare
current-expiry vs next-expiry same-day open->close P&L (1 leg each, full costs).
Honest limits: EOD has no intraday -> X4 exits impossible; open->close is the
best available approximation of the theta-shield claim.
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
EOD = os.path.join(REPO, 'bot2', 'harness', 'data', 'india_eod_options')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
FEAT = os.path.join(OUTD, 'exp448b_trades.jsonl')


def cost(entry, exit_, lot):
    exch = 0.0005 * (entry + exit_) * lot
    stt = 0.000625 * exit_ * lot
    gst = 0.18 * (20.0 + exch)
    return 20.0 + exch + stt + gst


def lot_size(date):
    return 15 if date >= '2023-07-01' else 25


def main():
    base = [json.loads(l) for l in open(os.path.join(OUTD, 'exp447_trades.jsonl'))]
    base = [r for r in base if r['exp'] == 'BASE' and r['inst'] == 'BANKNIFTY']
    ff = open(FEAT, 'a')
    n_done = 0
    for r in base:
        date = r['date']
        K = float(r['K'])
        ym = date[:7].replace('-', '')
        f = os.path.join(EOD, date[:4], f'banknifty_eod_{ym}.csv.gz')
        if not os.path.exists(f):
            continue
        try:
            df = pd.read_csv(f, compression='gzip',
                             usecols=['date', 'expiry', 'strike', 'cp', 'open', 'close'])
        except Exception:
            continue
        d = df[df['date'] == date]
        if d.empty:
            continue
        exps = sorted(pd.to_datetime(d['expiry'], format='%d-%b-%Y').unique())
        if len(exps) < 2:
            continue
        out = {}
        for tag, e in (('CUR', exps[0]), ('NEXT', exps[1])):
            sub = d[(pd.to_datetime(d['expiry'], format='%d-%b-%Y') == e) & (d['cp'] == 'CE')]
            if sub.empty:
                continue
            strikes = sorted(sub['strike'].unique())
            Kuse = min(strikes, key=lambda s: abs(s - K))
            row = sub[sub['strike'] == Kuse]
            o = float(row['open'].iloc[0]); c = float(row['close'].iloc[0])
            lot = lot_size(date)
            if o > 0 and c > 0:
                out[tag] = {'K': int(Kuse), 'open': o, 'close': c,
                            'rs': round((c - o) * lot - cost(o, c, lot), 2)}
        if 'CUR' in out and 'NEXT' in out:
            ff.write(json.dumps({'date': date, 'K_signal': K, 'CUR': out['CUR'],
                                 'NEXT': out['NEXT']}, ensure_ascii=False) + '\n')
            n_done += 1
    ff.close()
    print(f'DONE n={n_done}', flush=True)


if __name__ == '__main__':
    main()

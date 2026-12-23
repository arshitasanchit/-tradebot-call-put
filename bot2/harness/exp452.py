#!/usr/bin/env python3
"""exp452.py — UTAR-CHADHAV CODE (user order): up->down / down->up reversal
pattern engineering on king days.
Zigzag swing detector on 5-min spot closes (thresholds 0.3% and 0.5%).
Per swing-pair (fall then bounce / rise then drop) record:
  size %, points, duration (5-min bars), bottom/top time, day_type, time-of-day.
Track-code questions answered:
  given fall >= x%, P(bounce >= x%), P(bounce >= 0.5%), median bars to bottom,
  median bars bottom->recovery, bounce-ratio (up-size/down-size) distribution.
Mirror for rise->drop. Honest: measurement only (no trade rule yet).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
SW = os.path.join(OUTD, 'exp452_swings.jsonl')
PROG = os.path.join(OUTD, 'exp452_progress.jsonl')
THRS = [0.003, 0.005]


def zigzag(closes, hms, thr):
    """Return list of swings: [(dir, i0, i1, size_pct, bars)], alternating."""
    swings = []
    if len(closes) < 3:
        return swings
    ext_i = 0
    ext_p = closes[0]
    direction = 0  # 0 unknown, 1 up-leg, -1 down-leg
    for i in range(1, len(closes)):
        p = closes[i]
        if direction >= 0:
            if p > ext_p:
                ext_p, ext_i = p, i
            elif p <= ext_p * (1 - thr):
                if direction == 1:
                    swings.append(('up', None, ext_i, (ext_p / closes[0] - 1) * 100 if False else None))
                swings.append(('up-leg-end', None, ext_i, None))
                direction = -1
                ext_p, ext_i = p, i
        if direction <= 0:
            if p < ext_p:
                ext_p, ext_i = p, i
    return swings


def swings(closes, thr):
    """Clean zigzag: alternating pivots with sizes relative to previous pivot."""
    pivots = []
    if len(closes) < 3:
        return pivots
    hi_i, lo_i = 0, 0
    trend = 0
    for i in range(1, len(closes)):
        p = closes[i]
        if trend >= 0:
            if p > closes[hi_i]:
                hi_i = i
            if p <= closes[hi_i] * (1 - thr):
                if hi_i > lo_i:
                    pivots.append(('UP', lo_i, hi_i, (closes[hi_i] / closes[lo_i] - 1) * 100))
                trend = -1
                lo_i = i
        if trend <= 0:
            if p < closes[lo_i]:
                lo_i = i
            if p >= closes[lo_i] * (1 + thr):
                if lo_i > hi_i:
                    pivots.append(('DOWN', hi_i, lo_i, (closes[lo_i] / closes[hi_i] - 1) * 100))
                trend = 1
                hi_i = i
    return pivots


def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    ff = open(SW, 'a')
    for inst in ('NIFTY', 'BANKNIFTY'):
        for date, path in V.eligible(inst):
            key = f'{inst}|{date}'
            if key in done:
                continue
            sp = V.spot_file(inst, date)
            if not sp:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nospot'}) + '\n')
                continue
            try:
                df = pd.read_csv(sp, usecols=['open', 'close'])
                df['hm'] = pd.read_csv(sp, usecols=['time'])['time'].astype(str).str.slice(0, 5)
            except Exception:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            df = df.drop_duplicates('hm', keep='last')
            # 5-min bars: every 5th minute close from 09:15
            d = df.set_index('hm').loc['09:15':'15:25']
            cl = d['close'].values
            hms = list(d.index)
            if len(cl) < 20:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'short'}) + '\n')
                continue
            px = cl[0]
            day_move = (cl[-1] / cl[0] - 1) * 100
            day_type = 'trend' if abs(day_move) > 0.5 else 'chop'
            for thr in THRS:
                pv = swings(list(cl), thr)
                tag = f'{thr*100:.1f}%'
                for k in range(len(pv)):
                    typ, i0, i1, size = pv[k]
                    ff.write(json.dumps({'key': key, 'inst': inst, 'date': date,
                                         'thr': tag, 'dir': typ, 'i0': i0, 'i1': i1,
                                         't0': hms[i0], 't1': hms[i1],
                                         'bars': i1 - i0, 'size_pct': round(size, 3),
                                         'pts': round((cl[i1] - cl[i0]), 1),
                                         'day_type': day_type}, ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    ff.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

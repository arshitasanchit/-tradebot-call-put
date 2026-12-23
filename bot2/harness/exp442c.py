#!/usr/bin/env python3
"""exp442c.py — T5-X4 target-multiple sweep (1.5x/2x/3x) on kaggle, overfit check.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp442c_trades.jsonl')
PROG = os.path.join(OUTD, 'exp442c_progress.jsonl')

def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(TRADES, 'a')
    for inst in ('NIFTY', 'BANKNIFTY'):
        for date, path in V.eligible(inst):
            key = f'{inst}|{date}'
            if key in done:
                continue
            try:
                ce, pe, smap = V.load_day(path, V.spot_file(inst, date))
            except Exception:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = V.lot_size(inst, date)
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                continue
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            if '09:45' not in spot.index:
                continue
            seg = spot.loc['09:15':'09:45']
            hi, lo = seg.max(), seg.min()
            five = [h for h in hms if '09:50' <= h <= '11:30']
            for i5 in range(4, len(five)):
                w = five[i5 - 4:i5 + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    continue
                side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                if not side:
                    continue
                K5 = min(ce_st, key=lambda s: abs(s - cs[-1]))
                mp = ce if side == 'CE' else pe
                ep = mp.get(w[-1], {}).get(K5, (None,))[0]
                if not ep:
                    break
                hms2 = [h for h in hms if h > w[-1]]
                c2c = next((h for h in hms2 if (mp.get(h, {}).get(K5, (None,))[0] or 9e9) <= ep), None)
                x25 = before('15:25')
                for mult in (1.5, 2.0, 3.0):
                    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K5, (None,))[0] or 0) >= ep * mult), None)
                    xf = tgt or c2c or x25
                    xp = mp.get(xf, {}).get(K5, (None,))[0]
                    if xp:
                        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
                        tf.write(json.dumps({'mult': mult, 'date': date, 'inst': inst,
                                             'rs': round(rs, 2), 'key': key}) + '\n')
                break
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()

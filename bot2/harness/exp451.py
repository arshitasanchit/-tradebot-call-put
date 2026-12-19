#!/usr/bin/env python3
"""exp451.py — LIVE direction-alignment filter (no lookahead).
Rule candidate from exp450 cause-map (#4): only take breakouts aligned with the
day's direction SO FAR at entry time (spot vs 09:15 open).
Pre-registered thresholds: L1-0 (spot>=open for CE / <=open for PE),
L1-0.1 (+0.1%), L1-0.25 (+0.25%). BASE = locked breakout trade#1. X4 exit, full costs.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp451_trades.jsonl')
PROG = os.path.join(OUTD, 'exp451_progress.jsonl')
THRS = {'L1-0': 0.0, 'L1-0.1': 0.001, 'L1-0.25': 0.0025}


def x4(mp, K, hms, et, ep, before):
    hms2 = [h for h in hms if h > et]
    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
    x = tgt or c2c or before('15:25')
    if x is None:
        return None, None
    return x, mp.get(x, {}).get(K, (None,))[0]


def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(TRADES, 'a')

    def emit(tag, date, inst, side, K, et, ep, xt, xp, lot):
        if ep is None or xp is None or ep <= 0 or xp <= 0:
            return
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        tf.write(json.dumps({'exp': tag, 'date': date, 'inst': inst, 'side': side,
                             'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                             'xp': round(xp, 2), 'rs': round(rs, 2),
                             'key': f'{inst}|{date}'}, ensure_ascii=False) + '\n')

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
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            seg = spot.loc['09:15':'09:45']
            if seg.empty or '09:45' not in spot.index:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nobox'}) + '\n')
                continue
            hi, lo = seg.max(), seg.min()
            openp = spot.get('09:15', spot.iloc[0])
            five = [h for h in hms if '09:50' <= h <= '14:30']
            sig = None
            for i in range(4, len(five)):
                w = five[i - 4:i + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    continue
                side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                if side:
                    sig = (side, w[-1], cs[-1])
                    break
            if sig is None:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nosignal'}) + '\n')
                continue
            side, et0, sp0 = sig
            K = min(ce_st, key=lambda s: abs(s - sp0))
            mp = ce if side == 'CE' else pe
            ep0 = mp.get(et0, {}).get(K, (None,))[0]
            if not ep0 or ep0 <= 0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noep0'}) + '\n')
                continue
            emit('BASE', date, inst, side, K, et0, ep0, *x4(mp, K, hms, et0, ep0, before), lot)
            for tag, thr in THRS.items():
                if side == 'CE' and sp0 >= openp * (1 + thr):
                    emit(tag, date, inst, side, K, et0, ep0, *x4(mp, K, hms, et0, ep0, before), lot)
                elif side == 'PE' and sp0 <= openp * (1 - thr):
                    emit(tag, date, inst, side, K, et0, ep0, *x4(mp, K, hms, et0, ep0, before), lot)
                # else vetoed -> absent
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

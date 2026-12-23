#!/usr/bin/env python3
"""exp444.py — USER IDEA TEST: "buy at least price of the day" (premium-dip entry).
PAIRED design: same option, same X4 exit (2x target else C2C else 15:25), same costs,
ONLY entry time differs. Baseline = breakout entry (exp442d trade#1 logic).
Pre-registered variants (no post-hoc mining):
  BASE    : first 5-min close outside 09:15-09:45 box (09:50-14:30), ATM at signal.
  D1-GOD  : entry at day-min premium of that same option >= 09:50 (LOOKAHEAD = upper
            bound only, untradeable — recorded as ceiling, not a rule).
  D2-10/20/30: first time >= 09:50 premium < (1-thr) * mean(09:15-09:45 premiums).
Tradeable verdict = D2 vs BASE (paired diff). D1 tells max possible gain from timing.
Resume-safe: exp444_progress.jsonl.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp444_trades.jsonl')
PROG = os.path.join(OUTD, 'exp444_progress.jsonl')
VARIANTS = ('D2-10', 'D2-20', 'D2-30')
THR = {'D2-10': 0.10, 'D2-20': 0.20, 'D2-30': 0.30}


def x4_exit(mp, K, hms, et, ep, before):
    """Locked X4: target 2x else C2C else 15:25 (same priority as exp442 var_exit)."""
    hms2 = [h for h in hms if h > et]
    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
    x25 = before('15:25')
    x = tgt or c2c or x25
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

    def emit(tag, date, inst, side, K, et, ep, xt, xp, lot, note=''):
        if ep is None or xp is None or ep <= 0 or xp <= 0:
            return None
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        row = {'exp': tag, 'date': date, 'inst': inst, 'side': side, 'K': K,
               'et': et, 'ep': round(ep, 2), 'xt': xt, 'xp': round(xp, 2),
               'rs': round(rs, 2), 'key': f'{inst}|{date}'}
        if note:
            row['note'] = note
        tf.write(json.dumps(row, ensure_ascii=False) + '\n')
        return rs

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

            # baseline breakout signal (exp442d trade#1)
            seg = spot.loc['09:15':'09:45']
            if seg.empty or '09:45' not in spot.index:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nobox'}) + '\n')
                continue
            hi, lo = seg.max(), seg.min()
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

            # premium series for this option from 09:50
            pr = [(h, mp.get(h, {}).get(K, (None,))[0]) for h in hms
                  if h >= '09:50' and h <= '15:20']
            pr = [(h, p) for h, p in pr if p and p > 0]
            if not pr:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noprem'}) + '\n')
                continue

            # BASE exit
            xt0, xp0 = x4_exit(mp, K, hms, et0, ep0, before)
            emit('BASE', date, inst, side, K, et0, ep0, xt0, xp0, lot)

            # D1-GOD: day-min premium entry (lookahead ceiling)
            hmin, pmin = min(pr, key=lambda t: t[1])
            if hmin > et0:
                xt, xp = x4_exit(mp, K, hms, hmin, pmin, before)
                emit('D1-GOD', date, inst, side, K, hmin, pmin, xt, xp, lot)

            # D2 realistic: dip below mean of 09:15-09:45 premiums
            pre = [mp.get(h, {}).get(K, (None,))[0] for h in hms if '09:15' <= h <= '09:45']
            pre = [p for p in pre if p and p > 0]
            m0 = sum(pre) / len(pre) if pre else None
            if m0:
                for tag in VARIANTS:
                    thr = THR[tag]
                    hit = next(((h, p) for h, p in pr if p < m0 * (1 - thr)), None)
                    if hit and hit[0] > et0:
                        h2, p2 = hit
                        xt, xp = x4_exit(mp, K, hms, h2, p2, before)
                        emit(tag, date, inst, side, K, h2, p2, xt, xp, lot,
                             note=f'm0={round(m0,2)}')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE all days', flush=True)


if __name__ == '__main__':
    run()

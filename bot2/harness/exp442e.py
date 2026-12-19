#!/usr/bin/env python3
"""exp442e.py — E8 (prev-day direction bias) + E9 (dynamic lot sizing on cheap premium).
E8: multi-trade engine (3 trades, 30-min re-arm, X4) filtered by PREV-DAY direction:
  with-bias (prev green -> CE only, prev red -> PE only) vs anti-bias vs ALL.
E9: compound sim with lots = min(3, floor(capital / (ep*lot_size))) on ALL trades.
Stores ep + lot per trade. Resume-safe: exp442e_progress.jsonl.
"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp442e_trades.jsonl')
PROG = os.path.join(OUTD, 'exp442e_progress.jsonl')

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
        cl = pd.Series(V.daily_closes('nifty' if inst == 'NIFTY' else 'banknifty')).sort_index()
        dates = list(cl.index)
        for date, path in V.eligible(inst):
            key = f'{inst}|{date}'
            if key in done:
                continue
            i = dates.index(date) if date in dates else None
            prev_dir = None
            if i is not None and i >= 1:
                prev_dir = 1 if cl.iloc[i - 1] > cl.iloc[i - 2] else -1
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
            after = lambda t: next((h for h in hms if h >= t), None)

            seg = spot.loc['09:15':'09:45']
            box_hi, box_lo = seg.max(), seg.min()
            n_trades = 0
            five = [h for h in hms if '09:50' <= h <= '14:30']
            i5 = 4
            while i5 < len(five) and n_trades < 3:
                w = five[i5 - 4:i5 + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    i5 += 1
                    continue
                c, cp = cs[-1], cs[-2]
                side = None
                if c > box_hi and cp <= box_hi:
                    side = 'CE'
                elif c < box_lo and cp >= box_lo:
                    side = 'PE'
                if not side:
                    i5 += 1
                    continue
                K = min(ce_st, key=lambda s: abs(s - c))
                mp = ce if side == 'CE' else pe
                ep = mp.get(w[-1], {}).get(K, (None,))[0]
                if not ep:
                    i5 += 1
                    continue
                hms2 = [h for h in hms if h > w[-1]]
                c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
                tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
                x25 = before('15:25')
                xf = tgt or c2c or x25
                xp = mp.get(xf, {}).get(K, (None,))[0]
                if xp:
                    rs = round((xp - ep) * lot - V.cost(ep, xp, lot), 2)
                    bias = 'with' if ((side == 'CE') == (prev_dir == 1)) else 'anti'
                    tf.write(json.dumps({'trade_no': n_trades + 1, 'date': date, 'inst': inst,
                                         'side': side, 'ep': round(ep, 2), 'rs': rs,
                                         'lot': lot, 'bias': bias, 'prev_dir': prev_dir,
                                         'key': key}, ensure_ascii=False) + '\n')
                n_trades += 1
                idx = hms.index(w[-1])
                hi2 = lo2 = None
                for h in hms[max(0, idx - 30):idx + 1]:
                    v = spot.get(h)
                    if v is not None:
                        hi2 = v if hi2 is None else max(hi2, v)
                        lo2 = v if lo2 is None else min(lo2, v)
                if hi2 is None:
                    break
                box_hi, box_lo = hi2, lo2
                five = [h for h in five if h > w[-1]]
                i5 = 4
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()

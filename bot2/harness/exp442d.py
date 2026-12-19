#!/usr/bin/env python3
"""exp442d.py — E7: MULTIPLE TRADES per king day (user question: Bot1-style
condition re-reading + re-entry). Pre-registered:
- After each exit, NEW box = high/low of last 30 min from exit time.
- Next signal = 5-min close outside that new box (window 09:50-14:30, max 3 trades/day).
- Exits: X4 = target 2x premium else C2C else 15:25. Costs full.
Answer: trade #1 vs #2 vs #3 average — multiple trades ka sach.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp442d_trades.jsonl')
PROG = os.path.join(OUTD, 'exp442d_progress.jsonl')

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
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)
            after = lambda t: next((h for h in hms if h >= t), None)

            seg = spot.loc['09:15':'09:45']
            box_hi, box_lo = seg.max(), seg.min()
            n_trades = 0
            cursor = '09:50'
            five = [h for h in hms if '09:50' <= h <= '14:30']
            i = 4
            while i < len(five) and n_trades < 3:
                w = five[i - 4:i + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    i += 1
                    continue
                c, cp = cs[-1], cs[-2]
                side = None
                if c > box_hi and cp <= box_hi:
                    side = 'CE'
                elif c < box_lo and cp >= box_lo:
                    side = 'PE'
                if not side:
                    i += 1
                    continue
                K = min(ce_st, key=lambda s: abs(s - c))
                mp = ce if side == 'CE' else pe
                ep = mp.get(w[-1], {}).get(K, (None,))[0]
                if not ep:
                    i += 1
                    continue
                hms2 = [h for h in hms if h > w[-1]]
                c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
                tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
                x25 = before('15:25')
                xf = tgt or c2c or x25
                xp = mp.get(xf, {}).get(K, (None,))[0]
                rs = None
                if xp:
                    rs = round((xp - ep) * lot - V.cost(ep, xp, lot), 2)
                    tf.write(json.dumps({'trade_no': n_trades + 1, 'date': date, 'inst': inst,
                                         'side': side, 'et': w[-1], 'xt': xf, 'rs': rs,
                                         'exit_kind': 'tgt' if tgt else ('c2c' if c2c else 'eod'),
                                         'key': key}, ensure_ascii=False) + '\n')
                n_trades += 1
                new_hi = new_lo = None
                idx = hms.index(w[-1])
                for h in hms[max(0, idx - 30):idx + 1]:
                    v = spot.get(h)
                    if v is not None:
                        new_hi = v if new_hi is None else max(new_hi, v)
                        new_lo = v if new_lo is None else min(new_lo, v)
                if new_hi is None:
                    break
                box_hi, box_lo = new_hi, new_lo
                nxt = after(w[-1])
                five = [h for h in five if h > w[-1]]
                i = 4
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok', 'n': n_trades}) + '\n')
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()

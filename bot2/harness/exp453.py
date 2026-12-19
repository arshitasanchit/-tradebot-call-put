#!/usr/bin/env python3
"""exp453.py — SWING-CODE TRADE RULE backtested (user order), unlimited both sides.
Live translation of exp452 track-code:
  CE entry when spot <= rolling-30-min-high * (1 - thr)  [fall near median bottom]
  PE entry when spot >= rolling-30-min-low  * (1 + thr)  [mirror]
Pre-registered thr: 0.5% (SW-0.5) and 0.7% (SW-0.7). X4 exit (2x/C2C/15:25),
sequential (1 trade at a time), unlimited re-entries (cap 15/day), full costs.
Cause buckets: day_type, gap, t_bucket, n.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp453_trades.jsonl')
PROG = os.path.join(OUTD, 'exp453_progress.jsonl')
THRS = {'SW-0.5': 0.005, 'SW-0.7': 0.007}
CAP = 15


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
            i = dates.index(date) if date in dates else None
            prev_close = cl.iloc[i - 1] if i is not None and i >= 1 else None
            openp = spot.get('09:15', spot.iloc[0])
            closep = spot.iloc[-1]
            day_move = (closep / openp - 1) * 100
            day_type = 'trend' if abs(day_move) > 0.5 else 'chop'
            gap = (openp / prev_close - 1) * 100 if prev_close else None
            gap_type = 'up' if (gap is not None and gap >= 0.3) else ('down' if (gap is not None and gap <= -0.3) else 'flat')

            for tag, thr in THRS.items():
                n = 0
                cursor = '09:50'
                while n < CAP:
                    win = [h for h in hms if '09:15' <= h <= cursor]
                    if len(win) < 6:
                        break
                    last30 = [h for h in win if (int(cursor[:2]) * 60 + int(cursor[3:5])) - (int(h[:2]) * 60 + int(h[3:5])) <= 30]
                    rh = max(spot.get(h) for h in last30 if spot.get(h) is not None)
                    rl = min(spot.get(h) for h in last30 if spot.get(h) is not None)
                    fwd = [h for h in hms if h >= cursor]
                    sig = None
                    for h in fwd:
                        p = spot.get(h)
                        if p is None:
                            continue
                        if p <= rh * (1 - thr):
                            sig = ('CE', h, p)
                            break
                        if p >= rl * (1 + thr):
                            sig = ('PE', h, p)
                            break
                    if sig is None:
                        break
                    side, et, sp0 = sig
                    K = min(ce_st, key=lambda s: abs(s - sp0))
                    mp = ce if side == 'CE' else pe
                    ep = mp.get(et, {}).get(K, (None,))[0]
                    if not ep or ep <= 0:
                        cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
                        continue
                    hms2 = [h for h in hms if h > et]
                    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
                    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
                    xt = tgt or c2c or before('15:25')
                    xp = mp.get(xt, {}).get(K, (None,))[0] if xt else None
                    if xp is None or xp <= 0:
                        cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
                        continue
                    rs = (xp - ep) * lot - V.cost(ep, xp, lot)
                    t_mins = int(et[:2]) * 60 + int(et[3:5])
                    t_b = 'T1_0950-1030' if t_mins < 630 else ('T2_1030-1130' if t_mins < 690 else ('T3_1130-1300' if t_mins < 780 else 'T4_1300-1430'))
                    tf.write(json.dumps({'exp': tag, 'date': date, 'inst': inst, 'side': side,
                                         'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                                         'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1,
                                         'day_type': day_type, 'gap': gap_type, 't_b': t_b,
                                         'day_move': round(day_move, 2), 'key': key},
                                        ensure_ascii=False) + '\n')
                    n += 1
                    cursor = xt
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

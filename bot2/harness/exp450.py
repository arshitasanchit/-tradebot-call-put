#!/usr/bin/env python3
"""exp450.py — UNLIMITED king-day trades, PART A (calls only) vs PART B (puts only),
plus WIN/LOSS CAUSE analysis (user order: 'jeet ka cause aur haar ka cause').
Signals: exp442d re-entry logic — box = last-30-min high/low from last exit,
5-min close outside box -> ATM buy, X4 exit (2x/C2C/15:25), window 09:50-14:30,
UNLIMITED trades/day (sanity cap 15). Full costs.
Causes measured (pre-registered buckets):
  C1 entry-time (09:50-10:30 / 10:30-11:30 / 11:30-13:00 / 13:00-14:30)
  C2 trade-number (1 / 2 / 3 / 4+)
  C3 day-type: trend-day (|close-open| > 0.5% ) vs chop
  C4 gap: gap-up >= +0.3% / gap-down <= -0.3% / flat (prev close)
  C5 premium at entry (<=50 / 50-150 / >150)
Output: exp450_trades.jsonl + exp450_causes.json
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp450_trades.jsonl')
PROG = os.path.join(OUTD, 'exp450_progress.jsonl')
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
            gap = (openp / prev_close - 1) * 100 if prev_close else None
            day_type = 'trend' if abs(day_move) > 0.5 else 'chop'
            gap_type = 'up' if (gap is not None and gap >= 0.3) else ('down' if (gap is not None and gap <= -0.3) else 'flat')

            n = 0
            cursor = '09:50'
            while n < CAP:
                lo_t = cursor
                box_from = before((pd.Timestamp(f'2000-01-01 {lo_t}') - pd.Timedelta(minutes=30)).strftime('%H:%M')) or '09:15'
                seg = spot.loc[box_from:lo_t]
                if seg.empty:
                    break
                hi, lo = seg.max(), seg.min()
                five = [h for h in hms if lo_t <= h <= '14:30']
                sig = None
                for j in range(4, len(five)):
                    w = five[j - 4:j + 1]
                    cs = [spot.get(h) for h in w]
                    if None in cs:
                        continue
                    side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                    if side:
                        sig = (side, w[-1], cs[-1])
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
                prem_b = 'cheap' if ep <= 50 else ('mid' if ep <= 150 else 'rich')
                t_mins = int(et[:2]) * 60 + int(et[3:5])
                t_b = 'A1_0950-1030' if t_mins < 630 else ('A2_1030-1130' if t_mins < 690 else ('A3_1130-1300' if t_mins < 780 else 'A4_1300-1430'))
                tf.write(json.dumps({'exp': 'PART-A' if side == 'CE' else 'PART-B',
                                     'date': date, 'inst': inst, 'side': side, 'K': K,
                                     'et': et, 'ep': round(ep, 2), 'xt': xt,
                                     'xp': round(xp, 2), 'rs': round(rs, 2),
                                     'n': n + 1, 'day_type': day_type, 'gap': gap_type,
                                     'prem_b': prem_b, 't_b': t_b, 'day_move': round(day_move, 2),
                                     'key': key}, ensure_ascii=False) + '\n')
                n += 1
                cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok', 'n_trades': n}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

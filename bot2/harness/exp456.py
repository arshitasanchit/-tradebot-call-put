#!/usr/bin/env python3
"""exp456.py — SWING trend-day VETO test (from exp455 autopsy candidate #1).
Pre-registered BEFORE run (2026-12-19):
  BASE = SW-0.5 (exp453 exact re-run, sanity anchor)
  Trend state AT SIGNAL TIME (intraday-observable, no lookahead):
    move = spot(t)/spot(09:20) - 1; trend_up if move >= T, trend_down if <= -T
  V1-FULL-VETO (T=0.3%, 0.5%): trending state -> NO swing entry; advance 5 min.
  V2-DIR-VETO (T=0.3%, 0.5%): only veto AGAINST-trend signals
    (trend_up + PE, trend_down + CE); with-trend swing = pullback entry allowed.
X4 exit, sequential, cap 15/day, full costs — same engine as exp453.
Success bar: veto variant beats BASE total AND per-trade, all-years check.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp456_trades.jsonl')
PROG = os.path.join(OUTD, 'exp456_progress.jsonl')
THRS = {'BASE': 0.005, 'V1-0.3': 0.003, 'V1-0.5': 0.005, 'V2-0.3': 0.003, 'V2-0.5': 0.005}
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
            ref = spot.get('09:20', spot.iloc[0])

            def trend_state(t, T):
                p = spot.get(t)
                if p is None:
                    return None
                mv = p / ref - 1
                if mv >= T:
                    return 'up'
                if mv <= -T:
                    return 'down'
                return None

            def minutes(h):
                return int(h[:2]) * 60 + int(h[3:5])

            for tag, thr in THRS.items():
                if tag == 'BASE':
                    veto = 'none'
                else:
                    veto = 'full' if tag.startswith('V1') else 'dir'
                    T = thr
                n = 0
                cursor = '09:50'
                while n < CAP:
                    win = [h for h in hms if '09:15' <= h <= cursor]
                    if len(win) < 6:
                        break
                    last30 = [h for h in win if minutes(cursor) - minutes(h) <= 30]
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
                    if veto != 'none':
                        ts = trend_state(et, T)
                        if ts and (veto == 'full' or
                                   (veto == 'dir' and ((ts == 'up' and side == 'PE') or (ts == 'down' and side == 'CE')))):
                            nm = minutes(et) + 5
                            if nm >= minutes('15:25'):
                                break
                            cursor = f'{nm // 60:02d}:{nm % 60:02d}'
                            continue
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
                                         't_b': t_b, 'key': key},
                                        ensure_ascii=False) + '\n')
                    n += 1
                    cursor = xt
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

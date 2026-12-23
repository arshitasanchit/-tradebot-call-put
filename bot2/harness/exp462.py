#!/usr/bin/env python3
"""exp462 — ALL-DAYS test (user order): breakout + swing engines on EVERY trading day
(2020-24 kaggle), king-day filter REMOVED. Same engines as exp450/exp456-BASE.
Pre-registered success bar: compare per-day profit + per-trade vs king-day-only runs.
Output tags: BRK-ALL (unlimited, max-3 computed in analysis), SW-ALL (SW-0.5).
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp462_trades.jsonl')
PROG = os.path.join(OUTD, 'exp462_progress.jsonl')
CAP_SW, CAP_BRK = 15, 15


def all_days(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    out = []
    for f in sorted(glob.glob(os.path.join(KAG_G, f'{sub}_data', f'{sub}_options', '*', '*', f'{sub}_options_*.csv'))):
        m = re_m(f)
        if m:
            out.append((m, f))
    return out


import re
KAG_G = V.KAG
def re_m(f):
    m = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', f)
    if not m:
        return None
    return f'{m.group(3)}-{m.group(2)}-{m.group(1)}'


def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5])


def swing(spot, hms, ce, pe, lot, ce_st, before):
    out = []
    n = 0
    cursor = '09:50'
    while n < CAP_SW:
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
            if p <= rh * (1 - 0.005):
                sig = ('CE', h, p)
                break
            if p >= rl * (1 + 0.005):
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
        out.append({'sys': 'SW-ALL', 'side': side, 'K': K, 'et': et, 'ep': round(ep, 2),
                    'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt
    return out


def breakout(spot, hms, ce, pe, lot, ce_st, before):
    out = []
    n = 0
    cursor = '09:50'
    while n < CAP_BRK:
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
        out.append({'sys': 'BRK-ALL', 'side': side, 'K': K, 'et': et, 'ep': round(ep, 2),
                    'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
    return out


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
        for date, path in all_days(inst):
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
            for t in breakout(spot, hms, ce, pe, lot, ce_st, before) + swing(spot, hms, ce, pe, lot, ce_st, before):
                t['date'] = date
                t['inst'] = inst
                t['key'] = key
                tf.write(json.dumps(t, ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

#!/usr/bin/env python3
"""exp441f_stageB.py — universal exam on dhan_rolling (NIFTY+SENSEX, 2021-2026).
Same tests as exp441f_universal (T1-T8, N13-N36 variants), fixed-strike reconstruction
(lesson #24): per-minute strike->(close,oi) maps from rolling ATM+-10 series.
King days: NIFTY Thu <=2025-08-31, Tue >=2025-09-01 | SENSEX Tue <=2025-08-31, Thu >=2025-09-01.
Resume-safe: exp441fB_progress.jsonl. Trades: exp441fB_trades.jsonl.
"""
import os, re, json, glob, gzip
import pandas as pd
import numpy as np

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'extracted', 'rolling')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp441fB_trades.jsonl')
PROG = os.path.join(OUTD, 'exp441fB_progress.jsonl')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18

def king_day(inst, date):
    dow = pd.Timestamp(date).day_of_week
    if date <= '2025-08-31':
        return dow == (3 if inst == 'NIFTY' else 1)
    return dow == (1 if inst == 'NIFTY' else 3)

def cost(entry, exit_, lot, legs=1):
    exch = EXCH * (entry + exit_) * lot * legs
    stt = STT * exit_ * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst

def lot_size(inst, date):
    if inst == 'NIFTY':
        return 75 if date >= '2024-12-01' else 25
    return 20 if date >= '2024-12-01' else 10

def load_day(path):
    day = json.load(gzip.open(path))
    ce, pe, smap = {}, {}, {}
    ts = None
    for key, s in day['series'].items():
        side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
        if side is None:
            continue
        t = pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True)).tz_convert('Asia/Kolkata')
        hhmm = t.strftime('%H:%M')
        if ts is None:
            ts = hhmm
        for i in range(len(s['strike'])):
            if s['strike'][i] is None or s['close'][i] is None:
                continue
            hh = hhmm[i] if hasattr(hhmm, '__getitem__') else str(hhmm)
            m = side and (ce if side == 'CE' else pe)
            m.setdefault(hh, {})[float(s['strike'][i])] = (
                float(s['close'][i]), float(s['oi'][i]) if s.get('oi') and s['oi'][i] is not None else 0.0)
            if side == 'CE' and s.get('spot') and s['spot'][i] is not None:
                smap[hh] = float(s['spot'][i])
    return ce, pe, smap

def nearest(strikes, target):
    return min(strikes, key=lambda s: abs(s - target))

def trade_day(inst, date, ce, pe, smap, lot, prev_close, tf):
    spot = pd.Series(smap).sort_index()
    if len(spot) < 100:
        return prev_close
    s0915 = spot.get('09:15'); s0920 = spot.get('09:20')
    if s0915 is None or s0920 is None:
        s0915 = spot.iloc[0]; s0920 = spot.iloc[min(5, len(spot) - 1)]
    ce_st = sorted(ce.get('09:20', {}))
    if not ce_st:
        return prev_close
    K0 = nearest(ce_st, s0920)
    step = float(np.median(np.diff(ce_st))) if len(ce_st) > 1 else 50.0
    gap = (s0920 / prev_close - 1) * 100 if prev_close else None
    new_prev = spot.iloc[-1]
    hms = sorted(spot.index)
    before = lambda t: next((h for h in reversed(hms) if h <= t), None)
    after = lambda t: next((h for h in hms if h >= t), None)
    recs = []

    def emit(test, side, K, et, ep, xt, xp, note=''):
        if ep is None or xp is None or ep <= 0 or xp <= 0:
            return
        pts = xp - ep
        rs = pts * lot - cost(ep, xp, lot)
        recs.append({'test': test, 'date': date, 'inst': inst, 'side': side, 'K': K,
                     'et': et, 'ep': round(ep, 2), 'xt': xt, 'xp': round(xp, 2),
                     'pts': round(pts, 2), 'rs': round(rs, 2), 'gap': gap, 'note': note})

    if gap is not None and gap <= -0.3:
        ep = pe.get('09:20', {}).get(K0, (None,))[0]
        if ep:
            e2 = after('09:45'); ep2 = pe.get(e2, {}).get(K0, (None,))[0] if e2 else None
            for tag, et, epv in (('A', '09:20', ep), ('B', e2, ep2)):
                if epv:
                    for xt in (before('15:25'), before('15:15')):
                        emit('T1', 'PE', K0, et, epv, xt, pe.get(xt, {}).get(K0, (None,))[0], tag)
                    xt3 = next((h for h in hms if h > et and pe.get(h, {}).get(K0, (9e9,))[0] <= epv), before('15:25'))
                    if xt3:
                        emit('T1', 'PE', K0, et, epv, xt3, pe.get(xt3, {}).get(K0, (None,))[0], tag + '-X3')

    runhi = s0915; dip_et = None
    for h in hms:
        sp_h = spot.get(h)
        if sp_h is None:
            continue
        if dip_et is None and h >= '09:30' and sp_h <= runhi * 0.997:
            dip_et = h
        runhi = max(runhi, sp_h)
    if dip_et:
        K2 = nearest(ce_st, spot.get(dip_et) or s0920)
        ep = ce.get(dip_et, {}).get(K2, (None,))[0]
        if ep:
            for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
                emit('T2', 'CE', K2, dip_et, ep, xt, ce.get(xt, {}).get(K2, (None,))[0], tag)

    c920 = ce.get('09:20', {}).get(K0, (None,))[0]
    p920 = pe.get('09:20', {}).get(K0, (None,))[0]
    if c920 and p920:
        comb = c920 + p920
        for tag, xt in (('A', before('15:25')), ('X2', before('15:15'))):
            xpc = ce.get(xt, {}).get(K0, (None,))[0]; xpp = pe.get(xt, {}).get(K0, (None,))[0]
            if xpc and xpp:
                emit('T3', 'CE+PE', K0, '09:20', comb, xt, xpc + xpp, tag)
        x14 = before('14:00')
        c14 = ce.get(x14, {}).get(K0, (None,))[0]; p14 = pe.get(x14, {}).get(K0, (None,))[0]
        if c14 and p14 and c14 + p14 < comb:
            emit('T3', 'CE+PE', K0, '09:20', comb, x14, c14 + p14, 'N17')

    s0945 = spot.get('09:45')
    if s0945:
        r1545 = (s0945 / s0915 - 1) * 100
        if abs(r1545) >= 0.2:
            K4 = K0 + (1 if r1545 > 0 else -1) * step
            e = after('09:45'); side = 'CE' if r1545 > 0 else 'PE'
            mp = ce if side == 'CE' else pe
            ep = mp.get(e, {}).get(K4, (None,))[0]
            if ep:
                emit('T4', side, K4, e, ep, before('15:25'), mp.get(before('15:25'), {}).get(K4, (None,))[0], 'N21')

        seg = spot.loc['09:15':'09:45']
        hi, lo = seg.max(), seg.min()
        five = [h for h in hms if '09:50' <= h <= '11:30']
        for i in range(4, len(five)):
            w = five[i - 4:i + 1]
            cs = [spot.get(h) for h in w]
            if None in cs:
                continue
            side = None
            if cs[-1] > hi and cs[-2] <= hi:
                side = 'CE'
            elif cs[-1] < lo and cs[-2] >= lo:
                side = 'PE'
            if side:
                K5 = nearest(ce_st, cs[-1])
                mp = ce if side == 'CE' else pe
                ep = mp.get(w[-1], {}).get(K5, (None,))[0]
                if ep:
                    emit('T5', side, K5, w[-1], ep, before('15:25'), mp.get(before('15:25'), {}).get(K5, (None,))[0], 'N20')
                break

        if '13:30' in spot.index and '14:30' in spot.index:
            r = (spot.get('14:30') / spot.get('13:30') - 1) * 100
            if abs(r) >= 0.3:
                K6 = K0 + (3 if r > 0 else -3) * step
                side = 'CE' if r > 0 else 'PE'
                mp = ce if side == 'CE' else pe
                ep = mp.get('14:30', {}).get(K6, (None,))[0]
                if ep:
                    emit('T6', side, K6, '14:30', ep, before('15:15'), mp.get(before('15:15'), {}).get(K6, (None,))[0], 'N21/N35')

    close1515 = spot.get('15:15', spot.iloc[-1])
    xt_last = before('15:25') or '15:25'
    cestr = ce.get(xt_last, {})
    maxoi_K = max(cestr, key=lambda s: cestr[s][1]) if cestr else None
    recs.append({'test': 'T7pin', 'date': date, 'inst': inst, 'close': close1515,
                 'maxoi_K': maxoi_K, 'pin_dist': round(close1515 - maxoi_K, 1) if maxoi_K else None,
                 'atm_K': K0, 'step': step, 'gap': gap})
    o920 = ce.get('09:20', {}).get(K0, (None, 0))[1] or 0
    o1200 = ce.get('12:00', {}).get(K0, (None, 0))[1] or o920
    recs.append({'test': 'T8oi', 'date': date, 'inst': inst, 'oi_0920': o920,
                 'oi_1200': o1200, 'K': K0, 'gap': gap})
    for r in recs:
        r['key'] = f'{inst}|{date}'
        tf.write(json.dumps(r, ensure_ascii=False) + '\n')
    return new_prev

def run():
    done = set()
    if os.path.exists(PROG):
        with open(PROG) as fh:
            for line in fh:
                try:
                    done.add(json.loads(line)['key'])
                except Exception:
                    pass
    tf = open(TRADES, 'a')
    prev = {}
    for inst in ('NIFTY', 'SENSEX'):
        files = sorted(glob.glob(os.path.join(ROLL, f'{inst}_*.json.gz')))
        print(f'{inst}: {len(files)} files', flush=True)
        n = 0
        for f in files:
            date = os.path.basename(f)[len(inst) + 1:len(inst) + 11]
            key = f'{inst}|{date}'
            if not king_day(inst, date) or key in done:
                continue
            try:
                ce, pe, smap = load_day(f)
            except Exception as e:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err', 'e': str(e)[:80]}) + '\n')
                continue
            lot = lot_size(inst, date)
            prev[inst] = trade_day(inst, date, ce, pe, smap, lot, prev.get(inst), tf)
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
            n += 1
            if n % 25 == 0:
                print(f'{inst} {date} ({n} done)', flush=True)
    tf.close()
    print('ALL_DONE', flush=True)

if __name__ == '__main__':
    run()

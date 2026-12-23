#!/usr/bin/env python3
"""exp445B.py — STAGE-B CONFIRMATION of exp445 W1-REVERSE-10% on dhan data
(NIFTY+SENSEX 2021-2026, rolling ATM±10 marks — corroborating-only, lesson #24).
Pre-registered: W1-10 only (CE-dip10% -> PE / PE-dip10% -> CE, morning-avg base,
first trigger >= 09:50) + BASE breakout trade#1. X4 exit, full costs.
NOTE: rolling strikes mean fixed-K premium can go stale after spot moves away —
recorded as limitation; result is corroboration, not primary.
Resume-safe: exp445B_progress.jsonl.
"""
import os, json, glob, gzip
import numpy as np
import pandas as pd

REPO = '/workspace/github__arshitasanchit__-tradebot-call-put'
ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'extracted', 'rolling')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
TRADES = os.path.join(OUTD, 'exp445B_trades.jsonl')
PROG = os.path.join(OUTD, 'exp445B_progress.jsonl')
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
    for key, s in day['series'].items():
        side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
        if side is None:
            continue
        t = pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True)).tz_convert('Asia/Kolkata')
        hhmm = [x.strftime('%H:%M') for x in t] if hasattr(t, '__iter__') else [t.strftime('%H:%M')]
        m = ce if side == 'CE' else pe
        for i in range(len(s['strike'])):
            if s['strike'][i] is None or s['close'][i] is None:
                continue
            m.setdefault(hhmm[i], {})[float(s['strike'][i])] = (
                float(s['close'][i]), float(s['oi'][i]) if s.get('oi') and s['oi'][i] is not None else 0.0)
            if s.get('spot') and s['spot'][i] is not None:
                smap[hhmm[i]] = float(s['spot'][i])
    return ce, pe, smap


def x4_exit(mp, K, hms, et, ep, before):
    hms2 = [h for h in hms if h > et]
    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
    x = tgt or c2c or before('15:25')
    if x is None:
        return None, None
    return x, mp.get(x, {}).get(K, (None,))[0]


def main():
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
            return None
        rs = (xp - ep) * lot - cost(ep, xp, lot)
        tf.write(json.dumps({'exp': tag, 'date': date, 'inst': inst, 'side': side,
                             'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                             'xp': round(xp, 2), 'rs': round(rs, 2),
                             'key': f'{inst}|{date}'}, ensure_ascii=False) + '\n')
        return rs

    for inst in ('NIFTY', 'SENSEX'):
        files = sorted(glob.glob(os.path.join(ROLL, f'{inst}_*.json.gz')))
        for f in files:
            date = os.path.basename(f)[len(inst) + 1:len(inst) + 11]
            key = f'{inst}|{date}'
            if not king_day(inst, date) or key in done:
                continue
            try:
                ce, pe, smap = load_day(f)
            except Exception:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'err'}) + '\n')
                continue
            spot = pd.Series(smap).sort_index()
            if len(spot) < 100 or not ce:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            lot = lot_size(inst, date)
            s0920 = spot.get('09:20', spot.iloc[min(5, len(spot) - 1)])
            ce_st = sorted(ce.get('09:20', {}))
            if not ce_st:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
            hms = sorted(spot.index)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)

            def mavg(mp, K):
                pre = [mp.get(h, {}).get(K, (None,))[0] for h in hms if '09:15' <= h <= '09:45']
                pre = [p for p in pre if p and p > 0]
                return sum(pre) / len(pre) if pre else None

            m_ce, m_pe = mavg(ce, K0), mavg(pe, K0)
            if not m_ce or not m_pe:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noavg'}) + '\n')
                continue

            # W1-10: first dip trigger >= 09:50
            fired = False
            for h in hms:
                if h < '09:50' or h > '15:20':
                    continue
                pc = ce.get(h, {}).get(K0, (None,))[0]
                pp = pe.get(h, {}).get(K0, (None,))[0]
                side = None
                if pc and pc > 0 and pc < m_ce * 0.90:
                    side = 'PE'
                elif pp and pp > 0 and pp < m_pe * 0.90:
                    side = 'CE'
                if not side:
                    continue
                sp_now = spot.get(h)
                if sp_now is None:
                    continue
                Kt = min(ce_st, key=lambda s: abs(s - sp_now))
                mp = pe if side == 'PE' else ce
                ep = mp.get(h, {}).get(Kt, (None,))[0]
                if ep and ep > 0:
                    xt, xp = x4_exit(mp, Kt, hms, h, ep, before)
                    emit('W1-10', date, inst, side, Kt, h, ep, xt, xp, lot)
                fired = True
                break

            # BASE breakout trade#1
            seg = spot.loc['09:15':'09:45']
            if seg.empty or '09:45' not in spot.index:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': f'ok_w1={fired}_nobox'}) + '\n')
                continue
            hi, lo = seg.max(), seg.min()
            five = [h for h in hms if '09:50' <= h <= '14:30']
            for i in range(4, len(five)):
                w = five[i - 4:i + 1]
                cs = [spot.get(h) for h in w]
                if None in cs:
                    continue
                side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                if not side:
                    continue
                K = min(ce_st, key=lambda s: abs(s - cs[-1]))
                mp = ce if side == 'CE' else pe
                ep = mp.get(w[-1], {}).get(K, (None,))[0]
                if ep and ep > 0:
                    emit('BASE', date, inst, side, K, w[-1], ep,
                         *x4_exit(mp, K, hms, w[-1], ep, before), lot)
                break
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""exp445.py — USER IDEA: "dip = against-trend, usko hathiyar banao".
Pre-registered (6 tests, no post-hoc mining):
  W1-10/20/30 (REVERSE): ATM CE premium < (1-thr)*mean(09:15-09:45 CE) -> market
     falling -> buy PE (ATM at trigger-time spot). Symmetric PE-dip -> CE.
     First trigger >= 09:50 wins (1 trade/day). Exit X4 (2x/C2C/15:25). Full costs.
  W2-10/20/30 (VETO): BASE breakout trade, but SKIP if at signal time the
     signal-side option premium already < (1-thr)*morning-avg.
     Paired comparison: filtered BASE vs BASE on same days.
Reference BASE = exp442d trade#1 logic (recomputed).
Resume-safe: exp445_progress.jsonl.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp445_trades.jsonl')
PROG = os.path.join(OUTD, 'exp445_progress.jsonl')
THRS = {'W1-10': 0.10, 'W1-20': 0.20, 'W1-30': 0.30,
        'W2-10': 0.10, 'W2-20': 0.20, 'W2-30': 0.30}


def x4_exit(mp, K, hms, et, ep, before):
    hms2 = [h for h in hms if h > et]
    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep), None)
    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep * 2), None)
    x = tgt or c2c or before('15:25')
    if x is None:
        return None, None
    return x, mp.get(x, {}).get(K, (None,))[0]


def morning_avg(mp, K, hms):
    pre = [mp.get(h, {}).get(K, (None,))[0] for h in hms if '09:15' <= h <= '09:45']
    pre = [p for p in pre if p and p > 0]
    return sum(pre) / len(pre) if pre else None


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
            return None
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        tf.write(json.dumps({'exp': tag, 'date': date, 'inst': inst, 'side': side,
                             'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                             'xp': round(xp, 2), 'rs': round(rs, 2),
                             'key': f'{inst}|{date}'}, ensure_ascii=False) + '\n')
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

            seg = spot.loc['09:15':'09:45']
            if seg.empty or '09:45' not in spot.index:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nobox'}) + '\n')
                continue
            hi, lo = seg.max(), seg.min()

            # ATM strikes fixed at 09:20 (morning anchors)
            s0920 = spot.get('09:20', spot.iloc[0])
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
            ce0, pe0 = ce.get('09:20', {}).get(K0, (None,))[0], pe.get('09:20', {}).get(K0, (None,))[0]
            if not ce0 or not pe0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noatm'}) + '\n')
                continue
            m_ce = morning_avg(ce, K0, hms)
            m_pe = morning_avg(pe, K0, hms)
            if not m_ce or not m_pe:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noavg'}) + '\n')
                continue

            # ---- W1: reverse on premium dip (first trigger >= 09:50)
            fired = {}
            for tag, thr in (('W1-10', .10), ('W1-20', .20), ('W1-30', .30)):
                for h in hms:
                    if h < '09:50' or h > '15:20':
                        continue
                    pc = ce.get(h, {}).get(K0, (None,))[0]
                    pp = pe.get(h, {}).get(K0, (None,))[0]
                    side = None
                    if pc and pc > 0 and pc < m_ce * (1 - thr):
                        side = 'PE'
                    elif pp and pp > 0 and pp < m_pe * (1 - thr):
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
                        emit(tag, date, inst, side, Kt, h, ep, xt, xp, lot)
                    fired[tag] = True
                    break

            # ---- BASE breakout trade#1 (for W2 paired veto)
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
            emit('BASE', date, inst, side, K, et0, ep0,
                 *x4_exit(mp, K, hms, et0, ep0, before), lot)

            # ---- W2: veto if signal-side premium already dipped at signal time
            m0 = morning_avg(mp, K, hms)
            if m0:
                for tag, thr in (('W2-10', .10), ('W2-20', .20), ('W2-30', .30)):
                    if ep0 >= m0 * (1 - thr):
                        # no veto -> trade as BASE (copy)
                        emit(tag, date, inst, side, K, et0, ep0,
                             *x4_exit(mp, K, hms, et0, ep0, before), lot)
                    # else: vetoed -> no row (absence = skip)
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

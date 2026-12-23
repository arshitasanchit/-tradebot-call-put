#!/usr/bin/env python3
"""exp447.py — EVERY untested YouTube seekh (N13-N36) backtested, pre-registered.
Tests on kaggle primary (full costs, X4 default exit unless variant says else):
  A1-N14 : gapdown-PE entry 09:45 (settlement wait) vs locked 09:20 (bear50 regime)
  A2-N15 : BASE breakout window 10:00-14:30 (avoid 09:50 decay burst)
  A3-N17 : straddle buy with 14:00 profit-book exit (combined >= entry -> exit 14:00)
  A4-N24 : afternoon breakout (12:00+) buys NEXT-expiry ATM (theta shield)
  A5-N26 : skip BASE trade if ATM-straddle premium at signal < running avg (VWAP proxy)
  A6-N29 : X4 but spot candle-SL first (CE: close < entry-candle-low; PE mirror)
  A7-N30 : pure candle-trail exit (no 2x/C2C; CE exit on close < prev 5-min low; 15:25 backstop)
  A8-N35 : X4 but 15:00 hard exit
  A10-N19: 1-strike OTM entry instead of ATM (same X4)
NOT-TESTABLE (honest, data-limited): N32 IV filter (no IV series), N34 (system already
complies: no averaging, fresh-signal re-entry only), N33 budget-day (A9: count only).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
TRADES = os.path.join(OUTD, 'exp447_trades.jsonl')
PROG = os.path.join(OUTD, 'exp447_progress.jsonl')
MON = V.MON
SYM = V.SYM_RE


def load_all_exp(path, spot_path):
    """Like V.load_day but keeps nearest + next expiry separately."""
    df = pd.read_csv(path, usecols=['time', 'symbol', 'close', 'oi'])
    m = df['symbol'].str.extract(SYM)
    m.columns = ['dd', 'mm', 'yy', 'strike', 'cp']
    m['mm'] = m['mm'].map(MON)
    df = df.join(m).dropna(subset=['strike', 'mm'])
    df['strike'] = df['strike'].astype(float)
    df['exp'] = pd.to_datetime('20' + df['yy'] + '-' + df['mm'] + '-' + df['dd'])
    exps = sorted(df['exp'].unique())
    df = df[df['exp'] == exps[0]]
    df['hm'] = df['time'].str.slice(0, 5)
    sp = pd.read_csv(spot_path)
    sp['hm'] = sp['time'].astype(str).str.slice(0, 5)
    smap = dict(zip(sp['hm'], sp['close'].astype(float)))
    o = sp.drop_duplicates('hm', keep='last').set_index('hm')

    def maps(sub):
        ce = sub[sub['cp'] == 'CE'].groupby('hm').apply(
            lambda g: dict(zip(g['strike'], g['close'])), include_groups=False).to_dict()
        pe = sub[sub['cp'] == 'PE'].groupby('hm').apply(
            lambda g: dict(zip(g['strike'], g['close'])), include_groups=False).to_dict()
        return ce, pe
    ce, pe = maps(df)
    if len(exps) > 1:
        df2 = pd.read_csv(path, usecols=['time', 'symbol', 'close'])
        m2 = df2['symbol'].str.extract(SYM)
        m2.columns = ['dd', 'mm', 'yy', 'strike', 'cp']
        m2['mm'] = m2['mm'].map(MON)
        df2 = df2.join(m2).dropna(subset=['strike', 'mm'])
        df2['strike'] = df2['strike'].astype(float)
        df2['exp'] = pd.to_datetime('20' + df2['yy'] + '-' + df2['mm'] + '-' + df2['dd'])
        df2 = df2[df2['exp'] == exps[1]]
        df2['hm'] = df2['time'].str.slice(0, 5)
        ce2, pe2 = maps(df2)
    else:
        ce2, pe2 = {}, {}
    return ce, pe, smap, o, ce2, pe2


def x4(mp, K, hms, et, ep, before, hard=None):
    hms2 = [h for h in hms if h > et]
    if hard:
        hms2 = [h for h in hms2 if h <= hard]
    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K) or 9e9) <= ep), None)
    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K) or 0) >= ep * 2), None)
    x = tgt or c2c or before(hard or '15:25')
    if x is None:
        return None, None
    return x, mp.get(x, {}).get(K)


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
            return
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        row = {'exp': tag, 'date': date, 'inst': inst, 'side': side, 'K': K,
               'et': et, 'ep': round(ep, 2), 'xt': xt, 'xp': round(xp, 2),
               'rs': round(rs, 2), 'key': f'{inst}|{date}'}
        if note:
            row['note'] = note
        tf.write(json.dumps(row, ensure_ascii=False) + '\n')

    for inst in ('NIFTY', 'BANKNIFTY'):
        cl = pd.Series(V.daily_closes('nifty' if inst == 'NIFTY' else 'banknifty')).sort_index()
        sma50 = cl.rolling(50).mean()
        dates = list(cl.index)
        for date, path in V.eligible(inst):
            key = f'{inst}|{date}'
            if key in done:
                continue
            try:
                ce, pe, smap, ohlc, ce2, pe2 = load_all_exp(path, V.spot_file(inst, date))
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
            s0920 = spot.get('09:20', spot.iloc[0])
            K0 = min(ce_st, key=lambda s: abs(s - s0920))
            i = dates.index(date) if date in dates else None
            bear50 = bool(i is not None and i >= 50 and cl.iloc[i - 1] < sma50.iloc[i - 1])

            # A1: gapdown-PE delayed entry 09:45
            if i is not None and i >= 1 and bear50:
                pc = cl.iloc[i - 1]
                s0945 = spot.get('09:45', spot.iloc[0])
                gap = (s0945 / pc - 1) * 100
                if gap <= -0.3:
                    ep = pe.get('09:45', {}).get(K0)
                    if ep and ep > 0:
                        emit('A1-N14', date, inst, 'PE', K0, '09:45', ep,
                             *x4(pe, K0, hms, '09:45', ep, before), lot)

            # signals: full window + late window
            def signal(t0, t1):
                seg = spot.loc['09:15':'09:45']
                hi, lo = seg.max(), seg.min()
                five = [h for h in hms if t0 <= h <= t1]
                for j in range(4, len(five)):
                    w = five[j - 4:j + 1]
                    cs = [spot.get(h) for h in w]
                    if None in cs:
                        continue
                    side = 'CE' if (cs[-1] > hi and cs[-2] <= hi) else ('PE' if (cs[-1] < lo and cs[-2] >= lo) else None)
                    if side:
                        return side, w, cs
                return None, None, None
            side, w, cs = signal('09:50', '14:30')
            if side:
                et0 = w[-1]
                sp0 = cs[-1]
                K = min(ce_st, key=lambda s: abs(s - sp0))
                mp = ce if side == 'CE' else pe
                ep0 = mp.get(et0, {}).get(K)
                if ep0 and ep0 > 0:
                    # A5 filter measurement (straddle running-avg proxy at signal)
                    strs = [ce.get(h, {}).get(K0, 0) + pe.get(h, {}).get(K0, 0) for h in hms if h <= et0]
                    strs = [s for s in strs if s > 0]
                    below_vwap = bool(strs and strs[-1] < sum(strs) / len(strs))
                    # BASE
                    xt0, xp0 = x4(mp, K, hms, et0, ep0, before)
                    emit('BASE', date, inst, side, K, et0, ep0, xt0, xp0, lot)
                    # A2: window 10:00+
                    side2, w2, cs2 = signal('10:00', '14:30')
                    if side2 and w2[-1] > et0:
                        K2 = min(ce_st, key=lambda s: abs(s - cs2[-1]))
                        mp2 = ce if side2 == 'CE' else pe
                        ep2 = mp2.get(w2[-1], {}).get(K2)
                        if ep2 and ep2 > 0:
                            emit('A2-N15', date, inst, side2, K2, w2[-1], ep2,
                                 *x4(mp2, K2, hms, w2[-1], ep2, before), lot)
                    # A10: 1-strike OTM
                    step = ce_st[1] - ce_st[0] if len(ce_st) > 1 else 50.0
                    Kotm = (K + step) if side == 'CE' else (K - step)
                    if Kotm in ce_st:
                        epo = mp.get(et0, {}).get(Kotm)
                        if epo and epo > 0:
                            emit('A10-N19', date, inst, side, Kotm, et0, epo,
                                 *x4(mp, Kotm, hms, et0, epo, before), lot)
                    # A6: candle-SL before C2C
                    row_o = ohlc.loc[et0]
                    if side == 'CE':
                        sl = next((h for h in hms if h > et0 and spot.get(h) is not None and spot[h] < row_o['low']), None)
                    else:
                        sl = next((h for h in hms if h > et0 and spot.get(h) is not None and spot[h] > row_o['high']), None)
                    hms2 = [h for h in hms if h > et0]
                    c2c = next((h for h in hms2 if (mp.get(h, {}).get(K) or 9e9) <= ep0), None)
                    tgt = next((h for h in hms2 if (mp.get(h, {}).get(K) or 0) >= ep0 * 2), None)
                    if tgt and (not sl or tgt < sl):
                        xa, pa = tgt, mp.get(tgt, {}).get(K)
                    elif sl and (not c2c or sl < c2c):
                        xa, pa = sl, mp.get(sl, {}).get(K)
                    elif c2c:
                        xa, pa = c2c, mp.get(c2c, {}).get(K)
                    else:
                        xa, pa = before('15:25'), mp.get(before('15:25'), {}).get(K)
                    emit('A6-N29', date, inst, side, K, et0, ep0, xa, pa, lot)
                    # A7: pure candle-trail (5-min closes)
                    lows = {}
                    seg5 = [h for h in hms if h > et0]
                    prev_low = row_o['low'] if side == 'CE' else None
                    prev_high = row_o['high'] if side == 'PE' else None
                    xa = pa = None
                    for h in seg5:
                        p = spot.get(h)
                        if p is None:
                            continue
                        hm_i = hms.index(h)
                        w5 = [x for x in hms[max(0, hm_i - 4):hm_i + 1] if spot.get(x) is not None]
                        if len(w5) == 5:
                            c_lo = min(spot[x] for x in w5)
                            c_hi = max(spot[x] for x in w5)
                            if side == 'CE' and prev_low is not None and p < prev_low:
                                xa, pa = h, mp.get(h, {}).get(K)
                                break
                            if side == 'PE' and prev_high is not None and p > prev_high:
                                xa, pa = h, mp.get(h, {}).get(K)
                                break
                            prev_low, prev_high = c_lo, c_hi
                    if xa is None:
                        xa = before('15:25')
                        pa = mp.get(xa, {}).get(K)
                    emit('A7-N30', date, inst, side, K, et0, ep0, xa, pa, lot)
                    # A8: 15:00 hard exit
                    emit('A8-N35', date, inst, side, K, et0, ep0,
                         *x4(mp, K, hms, et0, ep0, before, hard='15:00'), lot)
                    # A5: filter applied (skip if below vwap)
                    if not below_vwap:
                        emit('A5-N26', date, inst, side, K, et0, ep0, xt0, xp0, lot,
                             note='kept')
                    else:
                        emit('A5-N26-VETOED', date, inst, side, K, et0, ep0, xt0, xp0, lot,
                             note='vetoed-day')
                    # A4: next-expiry for afternoon entries
                    side4, w4, cs4 = signal('12:00', '14:30')
                    if side4 and ce2 and pe2:
                        K4 = min(sorted(ce2.get('09:20', {})) or ce_st, key=lambda s: abs(s - cs4[-1])) if sorted(ce2.get('09:20', {})) else None
                        if K4 is not None:
                            mp4 = ce2 if side4 == 'CE' else pe2
                            ep4 = mp4.get(w4[-1], {}).get(K4)
                            if ep4 and ep4 > 0:
                                emit('A4-N24', date, inst, side4, K4, w4[-1], ep4,
                                     *x4(mp4, K4, hms, w4[-1], ep4, before), lot, note='next-expiry')

            # A3: straddle with 14:00 profit-book
            ep_ce = ce.get('09:20', {}).get(K0)
            ep_pe = pe.get('09:20', {}).get(K0)
            if ep_ce and ep_pe and ep_ce > 0 and ep_pe > 0:
                s0 = ep_ce + ep_pe
                hms3 = [h for h in hms if h > '09:20']
                str_pre = {h: (ce.get(h, {}).get(K0) or 0) + (pe.get(h, {}).get(K0) or 0) for h in hms3}
                tgt3 = next((h for h in hms3 if str_pre.get(h, 0) >= s0 * 2), None)
                pb3 = next((h for h in hms3 if h >= '14:00' and str_pre.get(h, 0) >= s0), None)
                if tgt3:
                    emit('A3-N17', date, inst, 'STRADDLE', K0, '09:20', s0, tgt3, str_pre.get(tgt3), lot)
                elif pb3:
                    emit('A3-N17', date, inst, 'STRADDLE', K0, '09:20', s0, pb3, str_pre.get(pb3), lot)
                else:
                    x3 = before('15:25')
                    emit('A3-N17', date, inst, 'STRADDLE', K0, '09:20', s0, x3, str_pre.get(x3), lot)
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    tf.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

#!/usr/bin/env python3
"""exp446.py — BOT-1 BAKED RULES PORTED TO BOT-2 KING DAYS (user order).
Bot 1 honest-verified rules (SACH_CARD PASS list) -> features measured at BASE
breakout-trade entry time on kaggle primary data (full costs, X4 exit):
  R1 wmorning-India : block in months {11,12,1,2,3} with entry < 10:15 IST
                      (Bot1 #41 winter first-hour chop block; 870-930 UTC = first hour)
  R2 crashfade      : block PE when prev-day NIFTY chg <= -3% (Bot1 PASS weak)
  R3 upgap          : block PE when prev-day chg >= +2% and entry < 13:00 (Bot1 PASS weak)
  R4 callblock      : block CE entries at/after 13:30 (Bot1 block_call_after 13.5)
  R5 doji           : last 1-min spot candle doji |c-o| <= 0.25*(h-l) (Bot1 bake #31 boost)
  R6 no_csd         : NO fresh 1-min direction flip at entry (Bot1 bake #32 boost)
  R7 rsi_block      : 14-RSI(1m) > 75 for CE / < 25 for PE (Bot1 baked gate)
  R8 round_near     : spot within 25 pts (NIFTY) / 100 pts (BN) of 100-pt round level
Not portable (documented): m15-combo module, barsfriend module, delta_fade/operator/
crook_up mults (greeks needed), dow_block + lunch_block (Bot1 rejects).
Output: exp446_features.jsonl + exp446_results.json.
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
FEAT = os.path.join(OUTD, 'exp446_features.jsonl')
PROG = os.path.join(OUTD, 'exp446_progress.jsonl')


def rsi(closes, n=14):
    if len(closes) < n + 1:
        return None
    d = pd.Series(closes).diff().dropna()
    up = d.clip(lower=0).tail(n).mean()
    dn = (-d.clip(upper=0)).tail(n).mean()
    if dn == 0:
        return 100.0
    rs = up / dn
    return 100 - 100 / (1 + rs)


def run():
    done = set()
    if os.path.exists(PROG):
        for line in open(PROG):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    ff = open(FEAT, 'a')
    for inst in ('NIFTY', 'BANKNIFTY'):
        closes = V.daily_closes('nifty' if inst == 'NIFTY' else 'banknifty')
        cl = pd.Series(closes).sort_index()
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
            sp = V.spot_file(inst, date)
            ohlc = pd.read_csv(sp)
            ohlc['hm'] = ohlc['time'].astype(str).str.slice(0, 5)
            ohlc = ohlc.drop_duplicates('hm', keep='last')
            o = ohlc.set_index('hm')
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
            hms2 = [h for h in hms if h > et0]
            c2c = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 9e9) <= ep0), None)
            tgt = next((h for h in hms2 if (mp.get(h, {}).get(K, (None,))[0] or 0) >= ep0 * 2), None)
            xt = tgt or c2c or before('15:25')
            xp = mp.get(xt, {}).get(K, (None,))[0] if xt else None
            if xp is None or xp <= 0:
                with open(PROG, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'noxp'}) + '\n')
                continue
            rs_ = (xp - ep0) * lot - V.cost(ep0, xp, lot)

            # features
            i = dates.index(date) if date in dates else None
            prevchg = (cl.iloc[i] / cl.iloc[i - 1] - 1) * 100 if i is not None and i >= 1 else None
            mon = int(date[5:7])
            row_o = o.loc[et0] if et0 in o.index else None
            doji = None
            if row_o is not None and row_o['high'] > row_o['low']:
                doji = abs(row_o['close'] - row_o['open']) <= 0.25 * (row_o['high'] - row_o['low'])
            idx_et = list(o.index).index(et0) if et0 in o.index else None
            csd = None
            if idx_et is not None and idx_et >= 2:
                a = o.iloc[idx_et]; b = o.iloc[idx_et - 1]
                d1 = a['close'] - a['open']; d2 = b['close'] - b['open']
                if d1 != 0 and d2 != 0:
                    csd = (d1 > 0) != (d2 > 0)
            r = rsi(list(o['close'].iloc[:idx_et + 1])) if idx_et is not None else None
            rn_step = 25 if inst == 'NIFTY' else 100
            round_near = abs(sp0 - round(sp0 / 100.0) * 100) <= rn_step
            feat = {
                'key': key, 'inst': inst, 'date': date, 'side': side, 'et': et0,
                'rs': round(rs_, 2), 'lot': lot,
                'R1_wmorning': bool(mon in (11, 12, 1, 2, 3) and et0 < '10:15'),
                'R2_crashfade': bool(side == 'PE' and prevchg is not None and prevchg <= -3.0),
                'R3_upgap': bool(side == 'PE' and prevchg is not None and prevchg >= 2.0 and et0 < '13:00'),
                'R4_callblock': bool(side == 'CE' and et0 >= '13:30'),
                'R5_doji': bool(doji) if doji is not None else None,
                'R6_no_csd': (csd is False) if csd is not None else None,
                'R7_rsi_ext': bool(r is not None and ((side == 'CE' and r > 75) or (side == 'PE' and r < 25))),
                'R8_round_near': bool(round_near),
                'prevchg': round(prevchg, 2) if prevchg is not None else None,
                'rsi': round(r, 1) if r is not None else None,
            }
            ff.write(json.dumps(feat, ensure_ascii=False) + '\n')
            with open(PROG, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
    ff.close()
    print('DONE', flush=True)


if __name__ == '__main__':
    run()

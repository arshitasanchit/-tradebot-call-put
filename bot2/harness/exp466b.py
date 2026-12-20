#!/usr/bin/env python3
"""exp466b — entry-time TRADEABLE veto tests on the 10y non-king stack (exp466 follow-up).
exp466's veto-trend used full-day move (lookahead) — descriptive only. Here the
exp464 pre-registered ENTRY-TIME vetoes run on the two new sources (DHAN 2021-26,
ZENODO 2017-20 cache), max-3 config (same as exp464 on kaggle):
  BASE    : breakout max-3, no veto
  V-TREND : veto entry if |spot(et)/spot(09:20) - 1| < 0.3%  (entry-time observable)
  V-PREM  : veto entry if ATM premium < 50
  V-COMBO : both vetoes
Success bar: any veto > BASE per-day (ok-days denominator, same as exp466).
"""
import os, sys, json, glob, gzip, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import exp466 as E
import pandas as pd
import numpy as np

OUTD = V.OUTD


def breakout_veto(spot, hms, lot, ce_st, before, prem_get, spot0920, vetoes):
    """max-3 breakout with entry-time vetoes; returns (trades, vetoed_days_flags)."""
    out = []
    n = 0
    cursor = '09:50'
    while n < 3:
        lo_t = cursor
        box_from = before((pd.Timestamp(f'2000-01-01 {lo_t}') - pd.Timedelta(minutes=30)).strftime('%H:%M')) or '09:15'
        seg = pd.Series({h: spot.get(h) for h in hms if box_from <= h <= lo_t}).dropna()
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
        ep = prem_get(side, K, et)
        if not ep or ep <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        if 'trend' in vetoes and spot0920 and abs(sp0 / spot0920 - 1) < 0.003:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        if 'prem' in vetoes and ep < 50:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        hms2 = [h for h in hms if h > et]
        c2c = next((h for h in hms2 if (prem_get(side, K, h) or 9e9) <= ep), None)
        tgt = next((h for h in hms2 if (prem_get(side, K, h) or 0) >= ep * 2), None)
        xt = tgt or c2c or before('15:25')
        xp = prem_get(side, K, xt) if xt else None
        if xp is None or xp <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        out.append({'side': side, 'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                    'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
    return out


def run_source(src, days_iter, prog_file, out_file):
    prog = os.path.join(OUTD, prog_file)
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(os.path.join(OUTD, out_file), 'a')
    nday = 0
    for date, spot, ce, pe in days_iter:
        key = f'{src}|{date}'
        if key in done:
            continue
        hms = sorted(spot)
        ce_st = sorted(ce.get('09:20', ce[hms[0]])) if src == 'DHAN' else None
        spot0920 = spot.get('09:20', spot.get(hms[0]))
        lot = V.lot_size('NIFTY', date)
        before = lambda t: next((h for h in reversed(hms) if h <= t), None)
        if src == 'DHAN':
            def prem_get(side, K, t, _ce=ce, _pe=pe):
                mp = _ce if side == 'CE' else _pe
                v = mp.get(t, {}).get(K)
                if v is not None:
                    return v
                tm = E.minutes(t)
                for back in range(1, 6):
                    hh, mm = divmod(tm - back, 60)
                    v = mp.get(f'{hh:02d}:{mm:02d}', {}).get(K)
                    if v is not None:
                        return v
                return None
            strikes = ce_st
        else:
            def prem_get(side, K, t, _p=pe):
                bars = _p.get(f'{int(K)}{side}')
                if not bars:
                    return None
                return E.zen_prem_at(bars, E.minutes(t))
            strikes = ce
        res = {}
        for name, vet in (('BASE', set()), ('V-TREND', {'trend'}), ('V-PREM', {'prem'}), ('V-COMBO', {'trend', 'prem'})):
            tr = breakout_veto(spot, hms, lot, strikes, before, prem_get, spot0920, vet) if strikes else []
            res[name] = round(sum(t['rs'] for t in tr), 2)
        for name, tot in res.items():
            tf.write(json.dumps({'key': key, 'date': date, 'cfg': name, 'rs': tot}) + '\n')
        with open(prog, 'a') as pf:
            pf.write(json.dumps({'key': key, 'status': 'ok'}) + '\n')
        nday += 1
    tf.close()
    print(f'{src} done, +{nday} days', flush=True)


def dhan_iter():
    kings = E.king_set()
    prog = os.path.join(OUTD, 'exp466_dhan_progress.jsonl')
    have = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                d = json.loads(line)
                if d.get('status') == 'ok':
                    have.add(d['key'].split('|')[1])
            except Exception:
                pass
    for f in sorted(glob.glob(os.path.join(E.ROLL, 'NIFTY_*.json.gz'))):
        try:
            day = json.load(gzip.open(f))
        except Exception:
            continue
        rows_ce, rows_pe, spotv = [], [], []
        for key, s in day['series'].items():
            side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
            if side is None:
                continue
            t = pd.DatetimeIndex(pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True).tz_convert('Asia/Kolkata')))
            for i in range(min(len(t), len(s['close']))):
                st = s['strike'][i] if i < len(s['strike']) else None
                c = s['close'][i]
                if st is None or c is None:
                    continue
                (rows_ce if side == 'CE' else rows_pe).append(
                    (t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(st), float(c)))
                if side == 'CE' and s.get('spot') and i < len(s['spot']) and s['spot'][i] is not None:
                    spotv.append((t[i].strftime('%Y-%m-%d'), t[i].strftime('%H:%M'), float(s['spot'][i])))
        for date in sorted({r[0] for r in spotv}):
            if date in kings or date not in have:
                continue
            ce, pe = {}, {}
            for d_, h, st, c in rows_ce:
                if d_ == date:
                    ce.setdefault(h, {})[st] = c
            for d_, h, st, c in rows_pe:
                if d_ == date:
                    pe.setdefault(h, {})[st] = c
            spot = {h: v for d_, h, v in spotv if d_ == date}
            if len(spot) < 100 or not ce:
                continue
            yield date, spot, ce, pe


def zen_iter():
    kings = E.king_set()
    prem = E.zen_scan(kings)
    for date in sorted(prem):
        pday = prem[date]
        spot = E.zen_spot(date)
        if spot is None:
            continue
        spot = {k: v for k, v in spot.items() if '09:15' <= k <= '15:30'}
        if len(spot) < 100:
            continue
        strikes = sorted({float(m.group(1)) for s in pday
                          for m in [re.search(r'(\d+)(CE|PE)$', s)] if m})
        if not strikes:
            continue
        openp = spot.get('09:15', spot[sorted(spot)[0]])
        K = min(strikes, key=lambda s: abs(s - float(openp)))
        Ki = int(K)
        ce_b, pe_b = pday.get(f'{Ki}CE', []), pday.get(f'{Ki}PE', [])
        if len(ce_b) < 8 or len(pe_b) < 8:
            continue
        yield date, spot, strikes, pday


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('dhan', 'all'):
        run_source('DHAN', dhan_iter(), 'exp466b_dhan_progress.jsonl', 'exp466b_dhan.jsonl')
    if mode in ('zen', 'all'):
        run_source('ZEN', zen_iter(), 'exp466b_zen_progress.jsonl', 'exp466b_zen.jsonl')
    if mode in ('analyze', 'all'):
        outs = {}
        for tag, fn in (('DHAN_2021-26', 'exp466b_dhan.jsonl'), ('ZEN_2017-20', 'exp466b_zen.jsonl')):
            rows = [json.loads(l) for l in open(os.path.join(OUTD, fn))]
            df = pd.DataFrame(rows)
            days = df['date'].nunique()
            outs[tag] = {'days': int(days),
                         'per_day': {c: round(g['rs'].sum() / days, 0) for c, g in df.groupby('cfg')},
                         'total': {c: round(g['rs'].sum(), 0) for c, g in df.groupby('cfg')}}
            print(tag, outs[tag], flush=True)
        with open(os.path.join(OUTD, 'exp466b_results.json'), 'w') as f:
            json.dump(outs, f, indent=1, default=float)


if __name__ == '__main__':
    main()

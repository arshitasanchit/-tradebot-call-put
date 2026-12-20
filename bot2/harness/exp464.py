#!/usr/bin/env python3
"""exp464 — NON-KING secrets APPLIED (user order): exp463 ke cause-secrets ko
engine-level rules banake non-king days pe backtest.
Pre-registered (2026-12-20) — sirf entry-time-observable vetoes (no lookahead):
  BASE-NK : breakout max-3, no veto (sanity anchor ~ exp462 max-3 truncation Rs579/din)
  V-PREM  : veto entry jahan ATM premium ep < 50 (sirf rich premium kharido)
  V-TREND : veto entry jahan |spot(now)/spot(09:20)-1| < 0.3% (trend-state chahiye)
  V-COMBO : dono vetoes + max-3
Engine: exp450 breakout exact (box = last-30-min hi/lo from last exit, 5-min close
outside -> ATM buy, X4 exit 2x/C2C/15:25, full costs). Non-king days only.
Success bar: per-day profit vs BASE-NK, all-years check, worst-day.
"""
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd

OUTD = V.OUTD
KAG = V.KAG
TRADES = os.path.join(OUTD, 'exp464_trades.jsonl')
PROG = os.path.join(OUTD, 'exp464_progress.jsonl')
CAP = 3
VARIANTS = {
    'BASE-NK': {'prem': False, 'trend': False},
    'V-PREM': {'prem': True, 'trend': False},
    'V-TREND': {'prem': False, 'trend': True},
    'V-COMBO': {'prem': True, 'trend': True},
}


def all_days(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    out = []
    for f in sorted(glob.glob(os.path.join(KAG, f'{sub}_data', f'{sub}_options', '*', '*', f'{sub}_options_*.csv'))):
        m = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        if not V.king_day(inst, date):
            out.append((date, f))
    return out


def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5])


def run_variant(tag, cfg, spot, hms, ce, pe, lot, ce_st, before, ref):
    out = []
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
        p_now = spot.get(et)
        mv = abs(p_now / ref - 1) if p_now else 0
        if cfg['prem'] and ep < 50:
            nm = minutes(et) + 5
            if nm >= minutes('15:25'):
                break
            cursor = f'{nm // 60:02d}:{nm % 60:02d}'
            continue
        if cfg['trend'] and mv < 0.003:
            nm = minutes(et) + 5
            if nm >= minutes('15:25'):
                break
            cursor = f'{nm // 60:02d}:{nm % 60:02d}'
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
        out.append({'exp': tag, 'side': side, 'K': K, 'et': et, 'ep': round(ep, 2), 'xt': xt,
                    'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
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
            ref = spot.get('09:20', spot.iloc[0])
            for tag, cfg in VARIANTS.items():
                for t in run_variant(tag, cfg, spot, hms, ce, pe, lot, ce_st, before, ref):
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

#!/usr/bin/env python3
"""exp466 — 10-SAAL non-king raaz+sach (user order: "10 saal may karke do").
Sources (NIFTY 1-min, non-king days only):
  DHAN  2021-11 -> 2026-11: rolling ATM+-10, files hold TWO trading days each
        (from/to fields); both days split by timestamp date. Full rolling chain
        -> exact breakout engine (exp462 BRK-ALL, cap 15), ATM-at-entry.
  ZENODO 2017 -> 2020: sparse per-strike TXT (traded minutes only). Single
        fixed strike K = nearest-to-open ATM, prem = last traded close <= t
        (exp465 disclosed adaptation). ARTIFACT CAVEAT applies (exp465 proof).
  KAGGLE 2020-24 non-king: already done = exp462/463/464/464b (reused numbers).
Anatomy buckets = exp463 (entry-time A1-A4, trade# 1/2/3/4+, trend/chop,
premium cheap<=50/mid<=150/rich). Secret-tests pre-registered (exp464/464b set):
  cap-1, cap-2, subah-only (A1-A2), veto-trend (|move|<0.3% skip), veto-prem.
Success bar: any filter > base per-day. Chunk-rule: day-isolated + progress.
"""
import os, sys, json, glob, gzip, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
ROLL = os.path.join(BASE, 'data', 'dhan_rolling', 'rolling')
ZEN = os.path.join(BASE, 'data', 'zenodo_2017_2020', 'Nifty Options Data')
CAL = os.path.join(BASE, 'data', 'exp436_expiry_days', 'exp436_expiry_days_NIFTY.csv')
SPOTD = os.path.join(BASE, '..', '..', 'harness', 'data', 'india_1min')
OUTD = V.OUTD
CAP = 15


def king_set():
    df = pd.read_csv(CAL)
    df['date'] = pd.to_datetime(df['date'])
    return {d.strftime('%Y-%m-%d') for d in df['date']}


def minutes(h):
    return int(h[:2]) * 60 + int(h[3:5])


def day_move(spot):
    vals = [v for v in spot.values() if v is not None and v > 0]
    if len(vals) < 2:
        return None
    return vals[-1] / vals[0] - 1


# ---------------- breakout engine (exp462 exact, unlimited cap 15) ----------

def breakout(spot, hms, ce, pe, lot, ce_st, before, prem_get):
    out = []
    n = 0
    cursor = '09:50'
    while n < CAP:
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
        hms2 = [h for h in hms if h > et]
        c2c = next((h for h in hms2 if (prem_get(side, K, h) or 9e9) <= ep), None)
        tgt = next((h for h in hms2 if (prem_get(side, K, h) or 0) >= ep * 2), None)
        xt = tgt or c2c or before('15:25')
        xp = prem_get(side, K, xt) if xt else None
        if xp is None or xp <= 0:
            cursor = (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
            continue
        rs = (xp - ep) * lot - V.cost(ep, xp, lot)
        out.append({'sys': 'BRK-NK', 'side': side, 'K': K, 'et': et, 'ep': round(ep, 2),
                    'xt': xt, 'xp': round(xp, 2), 'rs': round(rs, 2), 'n': n + 1})
        n += 1
        cursor = xt if xt else (pd.Timestamp(f'2000-01-01 {et}') + pd.Timedelta(minutes=5)).strftime('%H:%M')
    return out


# ---------------- DHAN ----------------

def dhan_days(kings):
    prog = os.path.join(OUTD, 'exp466_dhan_progress.jsonl')
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(os.path.join(OUTD, 'exp466_dhan_trades.jsonl'), 'a')
    files = sorted(glob.glob(os.path.join(ROLL, 'NIFTY_*.json.gz')))
    nday = 0
    for f in files:
        base = os.path.basename(f)
        d0 = base[6:16]
        try:
            day = json.load(gzip.open(f))
        except Exception:
            continue
        # collect per-date minute maps (files hold 2 trading days)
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
        dates = sorted({r[0] for r in rows_ce} | {r[0] for r in rows_pe} | {r[0] for r in spotv})
        for date in dates:
            key = f'DHAN|{date}'
            if date in kings or key in done:
                continue
            if not (rows_ce or rows_pe) or not spotv:
                with open(prog, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            ce = {}
            for d_, h, st, c in rows_ce:
                if d_ == date:
                    ce.setdefault(h, {})[st] = c
            pe = {}
            for d_, h, st, c in rows_pe:
                if d_ == date:
                    pe.setdefault(h, {})[st] = c
            spot = {h: v for d_, h, v in spotv if d_ == date}
            hms = sorted(spot)
            if len(hms) < 100 or not ce:
                with open(prog, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nodata'}) + '\n')
                continue
            ce_st = sorted(ce.get('09:20', ce[hms[0]]))
            if not ce_st:
                with open(prog, 'a') as pf:
                    pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
                continue
            lot = V.lot_size('NIFTY', date)
            before = lambda t: next((h for h in reversed(hms) if h <= t), None)

            def prem_get(side, K, t, _ce=ce, _pe=pe):
                mp = _ce if side == 'CE' else _pe
                v = mp.get(t, {}).get(K)
                if v is not None:
                    return v
                tm = minutes(t)
                for back in range(1, 6):
                    hh, mm = divmod(tm - back, 60)
                    v = mp.get(f'{hh:02d}:{mm:02d}', {}).get(K)
                    if v is not None:
                        return v
                return None

            trades = breakout(spot, hms, ce, pe, lot, ce_st, before, prem_get)
            mv = day_move(spot)
            for t_ in trades:
                t_['date'] = date
                t_['inst'] = 'NIFTY'
                t_['src'] = 'DHAN'
                t_['day_move'] = round(mv, 5) if mv is not None else None
                tf.write(json.dumps(t_, ensure_ascii=False) + '\n')
            with open(prog, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'ok', 'n': len(trades)}) + '\n')
            nday += 1
    tf.close()
    print(f'DHAN done, +{nday} non-king days', flush=True)


# ---------------- ZENODO ----------------

def zen_prem_at(bars, t):
    lo, hi, ans = 0, len(bars) - 1, None
    while lo <= hi:
        mid = (lo + hi) // 2
        if bars[mid][0] <= t:
            ans = bars[mid][1]
            lo = mid + 1
        else:
            hi = mid - 1
    return ans


SYM_FULL_RE = re.compile(r'^(?:NIFTY)?(\d{1,2})([A-Z]{3})(\d{2})(\d+)(CE|PE)$')


def scan_base(sym):
    m = re.match(r'^(?:NIFTY)?(\d+)(CE|PE)$', sym)
    if m:
        return f'{m.group(1)}{m.group(2)}'
    m = SYM_FULL_RE.match(sym)
    if m:
        return f'{m.group(4)}{m.group(5)}'
    m = re.search(r'(\d+)(CE|PE)$', sym)
    return f'{m.group(1)}{m.group(2)}' if m else sym


def zen_scan(kings):
    cache = os.path.join(OUTD, 'exp466_zen_scan.json.gz')
    if os.path.exists(cache):
        prem = json.load(gzip.open(cache))
        print(f'ZENODO cache hit: {len(prem)} non-king days', flush=True)
        return prem
    prem = {}
    files = glob.glob(os.path.join(ZEN, '**', '*.txt'), recursive=True) + \
            glob.glob(os.path.join(ZEN, '**', '*.csv'), recursive=True)
    n = 0
    for f in files:
        try:
            base = None
            with open(f, errors='ignore') as fh:
                for line in fh:
                    parts = line.strip().split(',')
                    if len(parts) < 7:
                        continue
                    sym = parts[0]
                    d = parts[1].replace('/', '-')
                    if not re.match(r'^\d{4}-\d{2}-\d{2}$', d) or d in kings or not ('2017' <= d[:4] <= '2020'):
                        continue
                    if base is None:
                        base = scan_base(sym)
                    hm = parts[2][:5]
                    try:
                        c = float(parts[6])
                    except Exception:
                        continue
                    if c <= 0:
                        continue
                    prem.setdefault(d, {}).setdefault(base, []).append((minutes(hm), c))
        except Exception:
            continue
        n += 1
    for d in prem:
        for s in prem[d]:
            prem[d][s].sort()
    with gzip.open(cache, 'wt') as fh:
        json.dump(prem, fh)
    print(f'ZENODO scanned {n} files, non-king days with data: {len(prem)} (cached)', flush=True)
    return prem


def zen_spot(date):
    d = pd.Timestamp(date)
    f = os.path.join(SPOTD, f'NIFTY50_1min_{d.year}.csv')
    if not os.path.exists(f):
        f = os.path.join(SPOTD, 'nifty_1min_2015-01_2024-03_sandeepkapri.csv')
        if not os.path.exists(f):
            return None
    df = pd.read_csv(f)
    col = 'Timestamp' if 'Timestamp' in df.columns else 'Date'
    ts = df[col].astype(str)
    sub = df[ts.str[:10] == date]
    if sub.empty:
        return None
    hm = sub[col].astype(str).str[11:16]
    return dict(zip(hm, sub['Close'].astype(float)))


def zen_run(prem, kings):
    prog = os.path.join(OUTD, 'exp466_zen_progress.jsonl')
    done = set()
    if os.path.exists(prog):
        for line in open(prog):
            try:
                done.add(json.loads(line)['key'])
            except Exception:
                pass
    tf = open(os.path.join(OUTD, 'exp466_zen_trades.jsonl'), 'a')
    dates = sorted(prem)
    nday = 0
    for date in dates:
        key = f'ZEN|{date}'
        if key in done:
            continue
        pday = prem[date]
        spot = zen_spot(date)
        if spot is None:
            with open(prog, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'nospot'}) + '\n')
            continue
        spot = {k: v for k, v in spot.items() if '09:15' <= k <= '15:30'}
        hms = sorted(spot)
        if len(hms) < 100:
            with open(prog, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'nospot'}) + '\n')
            continue
        strikes = sorted({float(m.group(1)) for s in pday
                          for m in [re.search(r'(\d+)(CE|PE)$', s)] if m})
        if not strikes:
            with open(prog, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'nostrikes'}) + '\n')
            continue
        openp = spot.get('09:15', spot[hms[0]])
        K = min(strikes, key=lambda s: abs(s - float(openp)))
        Ki = int(K)
        ce_b, pe_b = pday.get(f'{Ki}CE', []), pday.get(f'{Ki}PE', [])
        if len(ce_b) < 8 or len(pe_b) < 8:
            with open(prog, 'a') as pf:
                pf.write(json.dumps({'key': key, 'status': 'thin'}) + '\n')
            continue
        before = lambda t: next((h for h in reversed(hms) if h <= t), None)

        def prem_get(side, K_, t, _p=pday):
            bars = _p.get(f'{int(K_)}{side}')
            if not bars:
                return None
            return zen_prem_at(bars, minutes(t))

        ce_st = [float(K)]
        trades = breakout(spot, hms, None, None, V.lot_size('NIFTY', date), ce_st, before, prem_get)
        mv = day_move(spot)
        for t_ in trades:
            t_['date'] = date
            t_['inst'] = 'NIFTY'
            t_['src'] = 'ZEN'
            t_['day_move'] = round(mv, 5) if mv is not None else None
            tf.write(json.dumps(t_, ensure_ascii=False) + '\n')
        with open(prog, 'a') as pf:
            pf.write(json.dumps({'key': key, 'status': 'ok', 'n': len(trades)}) + '\n')
        nday += 1
    tf.close()
    print(f'ZEN done, +{nday} non-king days', flush=True)


# ---------------- ANALYZE ----------------

def t_bucket(et):
    m = minutes(et)
    return 'A1_0950-1030' if m < 630 else ('A2_1030-1130' if m < 690 else ('A3_1130-1300' if m < 780 else 'A4_1300-1430'))


def analyze(trades, tag, days_n):
    if not trades:
        return {'tag': tag, 'n': 0}
    df = pd.DataFrame(trades)
    df['t_b'] = df['et'].map(t_bucket)
    df['n_b'] = df['n'].map(lambda x: '1' if x == 1 else ('2' if x == 2 else ('3' if x == 3 else '4+')))
    df['day_type'] = df['day_move'].map(lambda m: '?' if m is None else ('trend' if abs(m) > 0.005 else 'chop'))
    df['prem_b'] = df['ep'].map(lambda p: 'cheap' if p <= 50 else ('mid' if p <= 150 else 'rich'))
    base_pd = df['rs'].sum() / days_n if days_n else 0

    def per_day(sub, dn):
        return round(sub['rs'].sum() / dn, 0) if dn else 0

    ndays = df['date'].nunique()
    res = {'tag': tag, 'days': ndays, 'trades': int(len(df)),
           'total': round(df['rs'].sum(), 0), 'per_day': round(base_pd, 0),
           'mean': round(df['rs'].mean(), 1), 'worst_day': round(df.groupby('date')['rs'].sum().min(), 0)}
    parts = {}
    for part, side in (('A', 'CE'), ('B', 'PE')):
        sub = df[df['side'] == side]
        wins, losses = sub[sub['rs'] > 0], sub[sub['rs'] < 0]
        p = {'n': int(len(sub)), 'total': round(sub['rs'].sum(), 0), 'mean': round(sub['rs'].mean(), 1),
             'win_trades': int(len(wins)), 'win_total': round(wins['rs'].sum(), 0),
             'loss_trades': int(len(losses)), 'loss_total': round(losses['rs'].sum(), 0)}
        for field in ('t_b', 'n_b', 'day_type', 'prem_b'):
            p['c_' + field] = {str(v): {'n': int(len(g)), 'total': round(g['rs'].sum(), 0),
                                        'mean': round(g['rs'].mean(), 1)}
                               for v, g in sub.groupby(field)}
        parts['PART-' + part] = p
    res['parts'] = parts

    dn = days_n if days_n else ndays
    tests = {
        'BASE_unlimited': df['rs'].sum(),
        'cap-1': df[df['n'] == 1]['rs'].sum(),
        'cap-2': df[df['n'] <= 2]['rs'].sum(),
        'subah-only': df[df['t_b'].isin(['A1_0950-1030', 'A2_1030-1130'])]['rs'].sum(),
        'veto-trend': df[df['day_type'] != 'chop']['rs'].sum(),
        'veto-prem': df[df['ep'] > 50]['rs'].sum(),
    }
    res['secret_tests_per_day'] = {k: round(v / dn, 0) for k, v in tests.items()}
    return res


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    kings = king_set()
    if mode in ('dhan', 'all'):
        dhan_days(kings)
    if mode in ('zen', 'all'):
        prem = zen_scan(kings)
        zen_run(prem, kings)
    if mode in ('analyze', 'all'):
        outs = {}
        for tag, fn in (('DHAN_2021-26', 'exp466_dhan_trades.jsonl'), ('ZEN_2017-20', 'exp466_zen_trades.jsonl')):
            p = os.path.join(OUTD, fn)
            trades = [json.loads(l) for l in open(p)] if os.path.exists(p) else []
            prog = p.replace('_trades.jsonl', '_progress.jsonl')
            days_all = 0
            if os.path.exists(prog):
                days_all = sum(1 for line in open(prog) if json.loads(line).get('status') == 'ok')
            outs[tag] = analyze(trades, tag, days_all)
            print(json.dumps(outs[tag], indent=1, default=float)[:2000], flush=True)
        # kaggle 2020-24 non-king (exp462 subset) for the 10y table
        kag = os.path.join(OUTD, 'exp462_trades.jsonl')
        if os.path.exists(kag):
            rows = [json.loads(l) for l in open(kag)]
            b = [r for r in rows if r['sys'] == 'BRK-ALL' and not V.king_day(r['inst'], r['date'])]
            insts = sorted({r['inst'] for r in b})
            moves = {}
            for inst in insts:
                dates = sorted({r['date'] for r in b if r['inst'] == inst})
                mv = {}
                for date in dates:
                    sp = V.spot_file(inst, date)
                    if not sp:
                        continue
                    try:
                        sdf = pd.read_csv(sp, usecols=['close'])
                        mv[date] = float(sdf['close'].iloc[-1]) / float(sdf['close'].iloc[0]) - 1
                    except Exception:
                        pass
                moves[inst] = mv
            for r in b:
                r['day_move'] = moves.get(r['inst'], {}).get(r['date'])
            outs['KAGGLE_2020-24'] = analyze(b, 'KAGGLE_2020-24', len({r['date'] for r in b}))
        with open(os.path.join(OUTD, 'exp466_results.json'), 'w') as f:
            json.dump(outs, f, indent=1, default=float)


if __name__ == '__main__':
    main()

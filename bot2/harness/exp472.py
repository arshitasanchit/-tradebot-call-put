#!/usr/bin/env python3
"""exp472 — DIP-BOUNCE WEAPON (user order: "bhed khula, lanka jalao").
exp471 raaz: after k>=5 consecutive down 1-min bars, spot bounces (+0.037%, 63% win)
but spot edge < costs. Weapon test: does GAMMA on real option premiums beat costs?
Trade: after k-th down bar, BUY ATM CE at next bar close; exit +15/+30 min close.
Full V.cost. Dedupe 30-min gap. Variants: K_MIN 5/8 x HOLD 15/30 x {ALL, first-3/day}.
Split king vs non-king. Success bar: net > 0 after full costs, BOTH instruments.
Pre-registered honest prior: spot edge 0.03-0.04% — bar high.
"""
import os, sys, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp442_variants as V
import pandas as pd
import numpy as np

OUTD = V.OUTD
PROG = os.path.join(OUTD, 'exp472_progress.jsonl')
KS = (5, 8)
HOLDS = (15, 30)
LAST_T = '15:05'  # entry cutoff so 15/30-min exit exists by 15:25-ish


def tmin(h):
    return int(h[:2]) * 60 + int(h[3:5])


def scan(inst):
    sub = 'nifty' if inst == 'NIFTY' else 'banknifty'
    done = set()
    if os.path.exists(PROG):
        for l in open(PROG):
            try:
                r = json.loads(l)
                if r.get('inst') == inst:
                    done.add(r['date'])
            except Exception:
                pass
    files = sorted(glob.glob(os.path.join(V.KAG, f'{sub}_data', f'{sub}_options', '*', '*',
                                          f'{sub}_options_*.csv')))
    out_f = open(PROG, 'a')
    for f in files:
        m = re.search(r'_(\d{2})_(\d{2})_(\d{4})\.csv$', f)
        if not m:
            continue
        date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
        if date in done:
            continue
        rec = {'inst': inst, 'date': date}
        try:
            spot_f = os.path.join(V.KAG, f'{sub}_data', f'{sub}_spot', m.group(3), m.group(2).lstrip('0'),
                                  f'{sub}_spot{m.group(1)}_{m.group(2)}_{m.group(3)}.csv')
            sp = pd.read_csv(spot_f, usecols=['time', 'close'])
            sp['t'] = sp['time'].astype(str).str[:5]
            closes = sp.drop_duplicates('t', keep='last').set_index('t')['close'].astype(float)
            opt = pd.read_csv(f, usecols=['time', 'symbol', 'close'])
        except Exception as e:
            rec['err'] = str(e)[:80]
            out_f.write(json.dumps(rec) + '\n')
            continue
        opt['t'] = opt['time'].astype(str).str[:5]
        syms = opt['symbol'].astype(str)
        parsed = syms.str.extract(V.SYM_RE.pattern.strip('^$') if False else
                                  r'^(?:NIFTY|BANKNIFTY)(\d{2})([A-Z]{3})(\d{2})(\d+)(CE|PE)$')
        parsed.columns = ['dd', 'mon', 'yy', 'strike', 'cp']
        ok = parsed['cp'].notna()
        exp = parsed['dd'] + parsed['mon'] + parsed['yy']
        ce = ok & (parsed['cp'] == 'CE')
        if not ce.any():
            rec['err'] = 'no CE'
            out_f.write(json.dumps(rec) + '\n')
            continue
        min_exp = exp[ce].min()
        pick = ce & (exp == min_exp)
        ch = opt[pick].copy()
        ch['strike'] = parsed['strike'][pick].astype(float)
        last_spot = closes.iloc[-1]
        # daily type via spot first/last
        rec['dayret'] = round(last_spot / closes.iloc[0] - 1, 5)
        times = sorted(closes.index)
        r = closes.diff().dropna()
        i = 0
        n = len(r)
        sign = np.sign(r.values)
        cvals = closes.values
        tvals = list(closes.index)
        entries = []
        last_e = -999
        while i < n:
            s = sign[i]
            if s != -1:
                i += 1
                continue
            j = i
            while j + 1 < n and sign[j + 1] == -1:
                j += 1
            k = j - i + 1
            if k >= min(KS) and tmin(tvals[j + 1]) <= tmin(LAST_T) and tmin(tvals[j + 1]) - last_e >= 30:
                e_idx = j + 1
                s0 = cvals[e_idx]
                K = float(ch['strike'].iloc[(ch['strike'] - s0).abs().argmin()])
                sub2 = ch[ch['strike'] == K]
                pmap = sub2.groupby('t')['close'].apply(lambda x: float(x.iloc[-1])).to_dict()
                t0 = tvals[e_idx]
                ep = pmap.get(t0)
                if ep and ep > 0:
                    entries.append((t0, ep, K, s0, k))
                    last_e = tmin(t0)
            i = j + 1
        rec['n_trig'] = len(entries)
        trades = []
        for (t0, ep, K, s0, k) in entries:
            if k < min(KS):
                continue
            pmap_full = None
            for hold in HOLDS:
                tgt = tmin(t0) + hold
                ht = next((t for t in times if tmin(t) >= tgt and t <= '15:29'), None)
                if ht is None:
                    continue
                # need premium at ht for same K
                rows = ch[(ch['strike'] == K) & (ch['t'] == ht)]
                if rows.empty:
                    continue
                xp = float(rows['close'].iloc[-1])
                if xp <= 0:
                    continue
                lot = V.lot_size(inst, date)
                pnl = (xp - ep) * lot - V.cost(ep, xp, lot)
                trades.append({'k': k, 'hold': hold, 'ep': ep, 'xp': xp, 'pnl': round(pnl, 1),
                               't0': t0})
        rec['trades'] = trades
        out_f.write(json.dumps(rec) + '\n')
    out_f.close()


def main():
    for inst in ('NIFTY', 'BANKNIFTY'):
        scan(inst)
        print(inst, 'scan done', flush=True)
    # aggregate
    rows = []
    for l in open(PROG):
        r = json.loads(l)
        for t in r.get('trades', []):
            rows.append({'inst': r['inst'], 'date': r['date'], **t})
    df = pd.DataFrame(rows)
    res = {}
    if not df.empty:
        df['king'] = [V.king_day(i, d) for i, d in zip(df['inst'], df['date'])]
        for inst in ('NIFTY', 'BANKNIFTY'):
            d2 = df[df['inst'] == inst]
            for k in KS:
                for hold in HOLDS:
                    g = d2[(d2['k'] >= k) & (d2['hold'] == hold)]
                    g3 = d2[(d2['k'] >= k) & (d2['hold'] == hold) & (d2['t0'] <= '11:30')]
                    res[f'{inst}|k{k}|h{hold}'] = {
                        'n': int(len(g)), 'net': round(float(g['pnl'].sum()), 0),
                        'mean': round(float(g['pnl'].mean()), 1),
                        'win%': round(float((g['pnl'] > 0).mean() * 100), 1),
                        'firsthalf_n': int(len(g3)), 'firsthalf_net': round(float(g3['pnl'].sum()), 0),
                        'king_net': round(float(g[g['king']]['pnl'].sum()), 0),
                        'nonking_net': round(float(g[~g['king']]['pnl'].sum()), 0),
                    }
    with open(os.path.join(OUTD, 'exp472_results.json'), 'w') as fo:
        json.dump(res, fo, indent=1)
    for k2, v in res.items():
        print(k2, v, flush=True)


if __name__ == '__main__':
    main()

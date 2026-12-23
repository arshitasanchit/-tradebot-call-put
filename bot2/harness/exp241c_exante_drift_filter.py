import json, glob
from collections import defaultdict

# bar-level close lookup + day-open, from era163 chunks
bar_close = {}
day_open = {}
for f in sorted(glob.glob('/tmp/era163_*.csv')):
    first = {}
    with open(f) as fh:
        import csv
        rd = csv.DictReader(fh)
        cols = rd.fieldnames
        tcol = 'timestamp' if 'timestamp' in cols else cols[0]
        ccol = 'close' if 'close' in cols else cols[-1]
        for row in rd:
            ts = row[tcol]; cl = float(row[ccol]); d = ts[:10]
            bar_close[ts[:16]] = cl
            if d not in first: first[d] = cl
    day_open.update(first)
print('bars:', len(bar_close), '| days:', len(day_open))

eng_cells = set()
for f in sorted(glob.glob('/tmp/exp189/e239b_base_meta_*.json')):
    for t in json.load(open(f))['trade_log']:
        eng_cells.add((t['ts'], t['side']))

andha = []
for f in sorted(glob.glob('/tmp/exp228/andha_*.json')):
    andha += json.load(open(f))['trades']

missed_W, missed_L = [], []
nobar = 0
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    if (d, s) in eng_cells: continue
    key = t['entry_ts'][:16]
    op = day_open.get(d)
    cl = bar_close.get(key)
    if op is None or cl is None: nobar += 1; continue
    t['_drift'] = (cl/op - 1) * 100.0   # EX-ANTE: intraday move up to entry bar
    (missed_W if t['pnl'] > 0 else missed_L).append(t)
print('matched:', len(missed_W)+len(missed_L), '| no-bar:', nobar)

def prof(trs, name):
    n = len(trs)
    ad = sum(t['_drift'] for t in trs)/n
    # side-aligned-with-drift-so-far: PUT when drift<0, CALL when drift>0
    al = sum(1 for t in trs if (t['side']=='put' and t['_drift']<0) or (t['side']=='call' and t['_drift']>0))
    strg = sum(1 for t in trs if abs(t['_drift']) >= 0.5)
    print(f'{name}: n={n} | avg drift-at-entry {ad:+.3f}% | side-aligned {al/n*100:.1f}% | |drift|>=0.5% {strg/n*100:.1f}%')

prof(missed_W, 'MISSED-WINNERS')
prof(missed_L, 'MISSED-LOSERS ')

# the decisive question: kya "drift ke saath entry" filter missed-wins ko bina-loss pakadta?
# simulate: sirf wo missed trades jahan side == drift-direction, drift magnitude >= 0.3%
FILT = 0.3
fw = [t for t in missed_W if ((t['side']=='put' and t['_drift']<=-FILT) or (t['side']=='call' and t['_drift']>=FILT))]
fl = [t for t in missed_L if ((t['side']=='put' and t['_drift']<=-FILT) or (t['side']=='call' and t['_drift']>=FILT))]
gw = sum(t['pnl'] for t in fw); gl = sum(t['pnl'] for t in fl)
print()
print(f'=== EX-ANTE FILTER TEST: drift ke saath entry, |drift|>={FILT}% ===')
print(f'winners: {len(fw)} gross {gw:.2f} | losers: {len(fl)} gross {gl:.2f} | NET {gw+gl:.2f} | win% {len(fw)/(len(fw)+len(fl))*100:.1f}%')
for F in (0.5, 0.8, 1.0):
    fw2 = [t for t in missed_W if ((t['side']=='put' and t['_drift']<=-F) or (t['side']=='call' and t['_drift']>=F))]
    fl2 = [t for t in missed_L if ((t['side']=='put' and t['_drift']<=-F) or (t['side']=='call' and t['_drift']>=F))]
    print(f'  |drift|>={F}%: nW={len(fw2)} nL={len(fl2)} net {sum(t["pnl"] for t in fw2)+sum(t["pnl"] for t in fl2):.2f}')

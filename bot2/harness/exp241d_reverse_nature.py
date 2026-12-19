import json, glob, csv
from collections import defaultdict

# bar OHLC + day running stats
bars = {}
day_hl = defaultdict(lambda: [1e9, -1e9, None])  # low, high, open
for f in sorted(glob.glob('/tmp/era163_*.csv')):
    with open(f) as fh:
        for row in csv.DictReader(fh):
            ts = row['timestamp']; d = ts[:10]
            o, h, l, c = float(row['open']), float(row['high']), float(row['low']), float(row['close'])
            bars[ts[:16]] = (o, h, l, c)
            dh = day_hl[d]
            dh[0] = min(dh[0], l); dh[1] = max(dh[1], h)
            if dh[2] is None: dh[2] = o
print('bars:', len(bars), 'days:', len(day_hl))

eng_cells = set()
for f in sorted(glob.glob('/tmp/exp189/e239b_base_meta_*.json')):
    for t in json.load(open(f))['trade_log']:
        eng_cells.add((t['ts'], t['side']))

andha = []
for f in sorted(glob.glob('/tmp/exp228/andha_*.json')):
    andha += json.load(open(f))['trades']

missed_W, missed_L = [], []
for t in andha:
    d = t['entry_ts'][:10]; s = t['side']
    if (d, s) in eng_cells: continue
    k = t['entry_ts'][:16]
    if k not in bars: continue
    o, h, l, c = bars[k]
    dlo, dhi, dop = day_hl[d]
    t['_pos'] = (c - dlo) / (dhi - dlo) if dhi > dlo else 0.5   # entry kahan day-range me
    t['_ret3'] = (c / bars_list_prev(k, 3) - 1) * 100 if False else None
    t['_bar'] = (o, h, l, c)
    (missed_W if t['pnl'] > 0 else missed_L).append(t)

# prev-3-bar momentum: entry bar close vs 3 bars pehle ka close (timestamp order me)
import datetime as dt
def prev_close(k, n):
    t0 = dt.datetime.fromisoformat(k)
    # asa hi bar list me se peeche jao (sequential 5m bars)
    best = None
    for i in range(1, 12):
        tk = (t0 - dt.timedelta(minutes=5*i)).strftime('%Y-%m-%dT%H:%M')
        if tk in bars:
            if i == n:
                return bars[tk][3]
            if best is None:
                best = bars[tk][3]
    return best

def prof(trs, name):
    n = len(trs); 
    pos = sum(t['_pos'] for t in trs)/n
    dip = sum(1 for t in trs if t['_pos'] <= 0.25)
    top = sum(1 for t in trs if t['_pos'] >= 0.75)
    # 3-bar momentum at entry
    m3 = []
    for t in trs[:4000]:
        c3 = prev_close(t['entry_ts'][:16], 3)
        if c3: m3.append((t['_bar'][3]/c3 - 1)*100)
    m3a = sum(m3)/len(m3) if m3 else 0
    print(f'{name}: n={n} | entry pos in day-range {pos:.3f} | dip-entry(<=25%) {dip/n*100:.1f}% | top-entry(>=75%) {top/n*100:.1f}% | 3-bar momentum {m3a:+.4f}%')

prof(missed_W, 'MISSED-WINNERS')
prof(missed_L, 'MISSED-LOSERS ')

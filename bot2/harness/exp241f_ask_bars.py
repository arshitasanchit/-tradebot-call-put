import glob, csv
from collections import defaultdict

seqs = []
for f in sorted(glob.glob('/tmp/era163_*.csv')):
    s = []
    with open(f) as fh:
        for row in csv.DictReader(fh):
            o, c, v, h, l = float(row['open']), float(row['close']), float(row['volume']), float(row['high']), float(row['low'])
            s.append((row['timestamp'], o, h, l, c, v))
    seqs.append(s)

total = nxt = match = 0
by_type = defaultdict(lambda: [0, 0])   # continuation count after big moves
by_hour = defaultdict(lambda: [0, 0])
by_vol = defaultdict(lambda: [0, 0])    # vol-tertile
big_moves = defaultdict(lambda: [0, 0]) # after big bar: same-dir next
rev_big = defaultdict(lambda: [0, 0])

for s in seqs:
    for i in range(len(s) - 1):
        ts, o, h, l, c, v = s[i]
        _, o2, h2, l2, c2, v2 = s[i+1]
        if ts[11:16] >= '20:55' or ts[11:16] < '13:05':
            continue
        d1 = c - o; d2 = c2 - o2
        if d1 == 0 or d2 == 0: continue
        total += 1
        m = 1 if (d1 > 0) == (d2 > 0) else 0
        match += m
        hh = ts[11:13]
        by_hour[hh][0] += m; by_hour[hh][1] += 1
        body = abs(d1) / o * 100
        rng = (h - l) / o * 100
        if body >= 0.06:
            k = 'big_' + ('green' if d1 > 0 else 'red')
            by_type[k][0] += m; by_type[k][1] += 1
        elif body <= 0.02:
            by_type['small'][0] += m; by_type['small'][1] += 1
        # high-volume bar (vs rolling approx: vs prev 20 bars avg)
        if i >= 20:
            pv = sum(x[5] for x in s[i-20:i]) / 20
            t3 = 'vhi' if v >= 1.5*pv else ('vlo' if v <= 0.6*pv else 'vmid')
            by_vol[t3][0] += m; by_vol[t3][1] += 1
        # BIG move bar (>0.1% body): next bar direction relative to the big bar
        if body >= 0.10:
            k = ('up' if d1 > 0 else 'dn')
            big_moves[k][0] += (1 if (d2 > 0) == (d1 > 0) else 0); big_moves[k][1] += 1

print(f'== BAR SE SAWAL: "tumhare baad kya hota hai?" ==')
print(f'total bar-pairs: {total:,} | NEXT bar SAME direction: {match/total*100:.2f}% (coin = 50%)')
print()
print('-- bar-type ke hisaab se continuation --')
for k in sorted(by_type):
    a, b = by_type[k]
    print(f'{k:12s}: {a/b*100:.2f}%  (n={b:,})')
print()
print('-- volume ke hisaab se continuation --')
for k in ('vlo', 'vmid', 'vhi'):
    a, b = by_vol.get(k, [0, 1])
    print(f'{k:6s}: {a/b*100:.2f}%  (n={b:,})')
print()
print('-- BADE bar (>=0.10% body) ke baad: "tum aage aur jaoge?" --')
for k in ('up', 'dn'):
    a, b = big_moves[k]
    print(f'big-{k} ke baad SAME-dir: {a/b*100:.2f}%  (n={b:,})')
print()
print('-- hour-wise continuation (top/bottom 2) --')
hh = sorted(((a/b, k, b) for k, (a, b) in by_hour.items() if b > 5000))
for pct, k, b in hh[:2]: print(f'{k}h: {pct*100:.2f}% (n={b:,})')
for pct, k, b in hh[-2:]: print(f'{k}h: {pct*100:.2f}% (n={b:,})')

import csv, datetime as dt, math, re
from pathlib import Path
from collections import defaultdict

ROOT=Path('/tmp/strangle/kaggle_futures/kaggle_2020_2024/nifty_data/nifty_fut')
daily={}
for p in ROOT.rglob('*.csv'):
    m=re.search(r'nifty_fut_(\d{2})_(\d{2})_(\d{4})\.csv$',p.name)
    if not m: continue
    d=dt.date(int(m.group(3)),int(m.group(2)),int(m.group(1)))
    rows=[]
    with p.open(newline='') as f:
        for r in csv.DictReader(f):
            if r['date']==d.isoformat() and '09:15:00' <= r['time'] < '15:30:00':
                try: rows.append(tuple(float(r[k]) for k in ('open','high','low','close')))
                except: pass
    if rows:
        daily[d]={'Open':rows[0][0],'High':max(x[1] for x in rows),'Low':min(x[2] for x in rows),'Close':rows[-1][3]}
print('daily',len(daily),min(daily),max(daily))
# VIX
vix={}
with open('/tmp/strangle/IndiaVIX_Cleaned_Dataset.csv',encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f):
        d=dt.datetime.fromisoformat(r['Date']).date()
        try: vix[d]=float(r['Sum of Close'])
        except: pass
print('vix',len(vix),min(vix),max(vix))
# weekly bars ending Friday
weeks=defaultdict(list)
for d,x in daily.items():
    friday=d+dt.timedelta(days=(4-d.weekday())%7)
    weeks[friday].append((d,x))
w={}
for friday,items in weeks.items():
    items.sort()
    w[friday]={'Open':items[0][1]['Open'],'High':max(x['High'] for _,x in items),'Low':min(x['Low'] for _,x in items),'Close':items[-1][1]['Close']}
atr={}
prev_close=None
prev_atr=None
for friday in sorted(w):
    x=w[friday]
    if prev_close is None: continue
    tr=max(x['High']-x['Low'],abs(x['High']-prev_close),abs(x['Low']-prev_close))
    prev_atr=tr if prev_atr is None else prev_atr+(tr-prev_atr)/5
    atr[friday]=prev_atr
    prev_close=x['Close']
# Oops prev_close update must happen every week including first; rebuild correctly
atr={}; prev_close=None; prev_atr=None
for friday in sorted(w):
    x=w[friday]
    if prev_close is not None:
        tr=max(x['High']-x['Low'],abs(x['High']-prev_close),abs(x['Low']-prev_close))
        prev_atr=tr if prev_atr is None else prev_atr+(tr-prev_atr)/5
        atr[friday]=prev_atr
    prev_close=x['Close']

orig={}
with open('/tmp/strangle/trade_log.csv',newline='') as f:
    for r in csv.DictReader(f): orig[dt.date.fromisoformat(r['date'])]=r
matches=[]; mismatches=[]
for d,r in sorted(orig.items()):
    if d>dt.date(2024,10,31): continue
    monday=d-dt.timedelta(days=d.weekday())
    candidates=[x for x in atr if x<monday]
    a=atr[max(candidates)] if candidates else None
    pdays=[x for x in vix if x<d]
    v=vix[max(pdays)] if pdays else None
    rec={'date':d.isoformat(),'orig_atr':r['atr_week'],'calc_atr':round(a,1) if a is not None else None,'orig_vix':r['vix_prev'],'calc_vix':round(v,2) if v is not None else None}
    if a is not None and abs(a-float(r['atr_week']))<0.11 and v is not None and abs(v-float(r['vix_prev']))<0.011: matches.append(rec)
    else: mismatches.append(rec)
print('matches',len(matches),'mismatches',len(mismatches))
print('first matches',matches[:8])
print('first mismatches',mismatches[:20])

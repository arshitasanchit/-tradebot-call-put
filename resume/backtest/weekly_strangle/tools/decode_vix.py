import gzip,json,datetime as dt,csv
from pathlib import Path

def decode(path):
 x=json.load(gzip.open(path,'rt'))
 stamps=x[0]; vals=[[v] for v in [a[0] for a in x[1:5]]]
 # arrays are reverse-chronological, delta encoded in paise; current = previous - delta
 out=[]; stamp=stamps[0]
 for i in range(len(stamps)):
  if i:
   stamp-=stamps[i]
   for j in range(4): vals[j].append(vals[j][-1]-x[j+1][i])
  # timestamp is UTC; Indian date is UTC+5:30
  day=(dt.datetime.fromtimestamp(stamp/1000,dt.timezone.utc)+dt.timedelta(hours=5,minutes=30)).date()
  out.append((day,[v[i]/100 for v in vals]))
 return out
allrows=[]
for p in sorted(Path('/tmp/strangle/hf_vix').glob('*.json.gzip')):
 rows=decode(p); allrows.extend(rows)
 print(p.name,len(rows),rows[0],rows[-1])
# duplicates / coverage
by={}
for d,v in allrows: by[d]=v
print('total',len(by),min(by),max(by))
# compare alan rounded to paise
alan={}
with open('/tmp/strangle/vix_sources/alan/India VIX Historical Data 101.csv',encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  d=dt.datetime.strptime(r['Date'],'%d-%m-%Y').date()
  alan[d]=[float(r[k]) for k in ['Open','High','Low','Price']]
common=set(by)&set(alan)
diffs=[]
for d in common:
 for j in range(4): diffs.append((abs(by[d][j]-alan[d][j]),d,j,by[d][j],alan[d][j]))
print('alan common',len(common),'diffs >.011',sum(x[0]>.011 for x in diffs),'max',max(diffs) if diffs else None)
print('worst',sorted(diffs,reverse=True)[:10])
# compare original previous vix close
orig={}
with open('/tmp/strangle/trade_log.csv',newline='') as f:
 for r in csv.DictReader(f): orig[dt.date.fromisoformat(r['date'])]=float(r['vix_prev'])
diffs=[]
for d,o in orig.items():
 prev=[x for x in by if x<d]
 if prev:
  v=by[max(prev)][3]
  diffs.append((abs(v-o),d,v,o))
print('original comparisons',len(diffs),'exact rounded',sum(round(v,2)==o for _,_,v,o in diffs),'within .011',sum(x<=.011 for x,*_ in diffs),'max',max(diffs))
print('worst',sorted(diffs,reverse=True)[:20])
# save decoded csv
with open('/tmp/strangle/IndiaVIX_HF_decoded.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['date','open','high','low','close'])
 for d,v in sorted(by.items()):w.writerow([d,*v])

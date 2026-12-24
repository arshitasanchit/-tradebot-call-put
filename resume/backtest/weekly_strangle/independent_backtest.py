import csv, json, math, datetime as dt, statistics, contextlib, io, sys, gc, os
from pathlib import Path
from collections import defaultdict
import pyarrow.parquet as pq

ROOT=Path(os.environ.get('STRANGLE_ROOT','/tmp/strangle'))
OPT=Path(os.environ.get('STRANGLE_OPTIONS_DIR',str(ROOT/'hf_options')))
START=dt.date.fromisoformat(os.environ.get('STRANGLE_START','2021-10-01'))
END=dt.date.fromisoformat(os.environ.get('STRANGLE_END','2024-10-31'))
ENTRY_HM=(11,15)
ATR_WEEKS=5
ATR_MULT=1.25
FLOOR_DELTA=.05
SL_MULT=2.5
SL_MULT_HIGH_VIX=3.0
VIX_SL_SWITCH=18
MAX_VIX=30
OTM_EXPIRY_PX=.05
QTY=65
ORDERS=4

# Load the restored genuine Kaggle near-month futures and calculate the source ATR.
ns={}
exec(open(Path(__file__).resolve().parent/'tools/futures_atr.py').read(),ns)
fut_daily=ns['daily']
atr=ns['atr']

vix={}
vix_path=ROOT/'IndiaVIX_HF_decoded.csv'
if not vix_path.exists():vix_path=Path(__file__).resolve().parent/'data/IndiaVIX_HF_decoded.csv'
with open(vix_path,newline='') as f:
    for r in csv.DictReader(f):vix[dt.date.fromisoformat(r['date'])]=float(r['close'])

# Spot opens at the entry minute, used only to choose the three nearest strikes.
spot={}
f=pq.ParquetFile(str(ROOT/'NIFTY_index.parquet'))
for b in f.iter_batches(batch_size=8192,columns=['timestamp','open','trading_day']):
    for r in b.to_pylist():
        t=r['timestamp']
        if (t.hour,t.minute,t.second)==(11,15,0):
            spot.setdefault(dt.date.fromisoformat(r['trading_day']),r['open'])
print('spot entry minutes',len(spot),flush=True)

files=sorted(OPT.glob('*.parquet'))
contracts={}
lx=defaultdict(list)
print('contracts',len(files),flush=True)
import pyarrow.compute as pc
for ci,path in enumerate(files,1):
    expiry=dt.date.fromisoformat(path.stem)
    table=pq.read_table(str(path),columns=['trading_day'])
    days={dt.date.fromisoformat(x) for x in pc.unique(table['trading_day']).to_pylist()}
    contracts[expiry]={'path':path,'days':days,'last_listed':max((d for d in days if d<=expiry),default=None)}
    for day in days:lx[day].append(expiry)
    if ci%25==0:print(' scanned',ci,'/',len(files),flush=True)
    gc.collect()
for day in lx:lx[day].sort()

def get_entry_rows(expiry,day):
    path=contracts[expiry]['path']
    table=pq.read_table(str(path),columns=['timestamp','open','strike','option_type'],filters=[('trading_day','==',day.isoformat())])
    rows=[]
    for r in table.to_pylist():
        t=r['timestamp']
        if (t.hour,t.minute,t.second)==(11,15,0):
            rows.append({'strike':int(r['strike']),'type':r['option_type'],'open':float(r['open'])})
    return rows

def get_listed_strikes(expiry,day):
    path=contracts[expiry]['path']
    table=pq.read_table(str(path),columns=['strike'],filters=[('trading_day','==',day.isoformat())])
    return {int(x) for x in table['strike'].to_pylist()}

# Exact weekly_schedule port using contract labels actually present in the files.
days=sorted(lx)
last_listed={e:c['last_listed'] for e,c in contracts.items() if c['last_listed'] is not None}
expiry_days=sorted(set(last_listed.values()))
schedule=[]
for prev in expiry_days:
    nxt=[d for d in days if d>prev]
    if not nxt:break
    d=nxt[0]
    if not START<=d<=END:continue
    labs=[lab for lab in lx[d] if lab>=d]
    if not labs:continue
    lab=labs[0]
    schedule.append((d,lab,last_listed[lab]))
print('schedule',len(schedule),schedule[0] if schedule else None,schedule[-1] if schedule else None,flush=True)

# Black-76 and a deterministic bisection equivalent of brentq for the delta floor.
def norm_cdf(x):return .5*(1+math.erf(x/math.sqrt(2)))
def b76_price(F,K,T,v,typ):
    d1=(math.log(F/K)+v*v*T/2)/(v*math.sqrt(T));d2=d1-v*math.sqrt(T)
    if typ=='CE':return F*norm_cdf(d1)-K*norm_cdf(d2)
    return K*norm_cdf(-d2)-F*norm_cdf(-d1)
def b76_delta(F,K,T,price,typ):
    intrinsic=max(0.,F-K) if typ=='CE' else max(0.,K-F)
    if price<=intrinsic+1e-6 or T<=0:return float('nan')
    lo,hi=1e-4,5.
    flo=b76_price(F,K,T,lo,typ)-price
    fhi=b76_price(F,K,T,hi,typ)-price
    if flo*fhi>0:return float('nan')
    for _ in range(100):
        mid=(lo+hi)/2
        fm=b76_price(F,K,T,mid,typ)-price
        if flo*fm<=0:hi=mid;fhi=fm
        else:lo=mid;flo=fm
    v=(lo+hi)/2
    d1=(math.log(F/K)+v*v*T/2)/(v*math.sqrt(T))
    return norm_cdf(d1) if typ=='CE' else norm_cdf(d1)-1

# Cost model ported from the source costs.py.
STT_SELL=[(.0005,dt.date(2023,4,1)),(.000625,dt.date(2024,10,1)),(.001,dt.date(2026,4,1)),(.0015,None)]
EXCHANGE=[(.000535,dt.date(2024,10,1)),(.0003553,None)]
STAMP_BUY=.00003
SEBI=1e-6
GST=.18
def rate(table,d):return next(r for r,until in table if until is None or d<until)
def trade_costs(d,sell,buy):
    brk=round(ORDERS*20.*(1+GST),2)
    turnover=sell+buy
    fees=(rate(EXCHANGE,d)+SEBI)*turnover
    tax=round(rate(STT_SELL,d)*sell+STAMP_BUY*buy+fees*(1+GST),2)
    slip=round(ORDERS*3.1*QTY/67.1569,2)
    return brk,tax,slip

def get_atr(d):
    monday=d-dt.timedelta(days=d.weekday())
    candidates=[x for x in atr if x<monday]
    return atr[max(candidates)] if candidates else None

def get_vix(d):
    candidates=[x for x in vix if x<d]
    return vix[max(candidates)] if candidates else None

def read_legs(expiry,legs):
    path=contracts[expiry]['path']
    wanted=set(legs.values())
    filters=[]
    for strike,typ in wanted:filters.append([('strike','==',strike),('option_type','==',typ)])
    table=pq.read_table(str(path),columns=['timestamp','open','high','low','close','trading_day','strike','option_type'],filters=filters)
    out=defaultdict(lambda:defaultdict(list))
    for r in table.to_pylist():
        leg=(int(r['strike']),r['option_type'])
        day=dt.date.fromisoformat(r['trading_day'])
        out[day][leg].append({'ts':r['timestamp'],'Open':float(r['open']),'High':float(r['high']),'Low':float(r['low']),'Close':float(r['close'])})
    for day in out:
        for leg in out[day]:out[day][leg].sort(key=lambda x:x['ts'])
    return out

def session_columns(raw,day,legs,entry_day,entry):
    lo=dt.datetime.combine(day,dt.time(11,15)) if day==entry_day else dt.datetime.combine(day,dt.time(9,15))
    idx=set()
    selected={}
    for name,(strike,typ) in legs.items():
        leg=(strike,typ)
        rows=[]
        for r in raw.get(day,{}).get(leg,[]):
            t=r['ts']
            naive=dt.datetime(t.year,t.month,t.day,t.hour,t.minute,t.second)
            if naive<lo:continue
            if naive>dt.datetime.combine(day,dt.time(15,30)):continue
            rows.append(r);idx.add(naive)
        selected[name]=rows
    idx=sorted(idx)
    if not idx:return None
    cols={}
    for name in legs:
        byts={r['ts'].replace(tzinfo=None):r for r in selected[name]}
        cols[name]={}
        for field in ['Open','High','Low','Close']:
            vals=[];last=None;any_valid=False
            for ts in idx:
                r=byts.get(ts)
                value=r[field] if r else None
                if value is not None and value>0:
                    last=value;any_valid=True
                vals.append(last if last is not None else entry[name][field])
            if field=='Close' and not any_valid:return None
            cols[name][field]=vals
    return idx,cols

def run_week(d,lab,xday):
    vix_prev=get_vix(d)
    if vix_prev is None:return None,'no India VIX close for previous day'
    if vix_prev>MAX_VIX:return None,f'skipped: previous VIX close {vix_prev:.2f} > MAX_VIX {MAX_VIX}'
    atrw=get_atr(d)
    if atrw is None:return None,'no completed weeks for ATR'
    rows=get_entry_rows(lab,d)
    if not rows:return None,'no option data for weekly on entry day'
    px={}
    for r in rows:px[(r['strike'],r['type'])]=r['open']
    ks=sorted({k for k,t in px})
    if d not in spot:return None,'no spot at entry'
    near=sorted(ks,key=lambda k:abs(k-spot[d]))[:3]
    fwds=[k+px[(k,'CE')]-px[(k,'PE')] for k in near if (k,'CE') in px and (k,'PE') in px]
    if not fwds:return None,'no CE/PE pair near spot'
    F=float(statistics.median(fwds));atm=int(round(F/50)*50)
    cs=[k for k in ks if k>=atm+ATR_MULT*atrw]
    ps=[k for k in ks if k<=atm-ATR_MULT*atrw]
    if not cs or not ps:return None,'strike beyond stored chain'
    kc,kp=min(cs),max(ps)
    T=(dt.datetime.combine(xday,dt.time(15,30))-dt.datetime.combine(d,dt.time(11,15))).total_seconds()/86400/365
    floor_used={'CE':False,'PE':False}
    for typ in ['CE','PE']:
        side=[k for k in ks if (k,typ) in px and (k>F if typ=='CE' else k<F)]
        ok=[k for k in side if abs(b76_delta(F,k,T,px[(k,typ)],typ))<=FLOOR_DELTA]
        if not ok:continue
        fk=min(ok) if typ=='CE' else max(ok)
        if typ=='CE' and kc<fk:kc,floor_used['CE']=fk,True
        if typ=='PE' and kp>fk:kp,floor_used['PE']=fk,True
    legs={'CE':(kc,'CE'),'PE':(kp,'PE')}
    entry={}
    for leg,(k,typ) in legs.items():
        if (k,typ) not in px or px[(k,typ)]<=0:return None,'an option has no traded price at entry'
        # Entry field values are filled from the entry bar for missing later fields.
        entry[leg]={'Open':px[(k,typ)],'High':px[(k,typ)],'Low':px[(k,typ)],'Close':px[(k,typ)]}
    credit=sum(entry[leg]['Open'] for leg in legs)
    if credit<=0:return None,'non-positive credit'
    mult=SL_MULT_HIGH_VIX if vix_prev>VIX_SL_SWITCH else SL_MULT
    level=mult*credit
    reason_stop=f'stop {mult:g}x credit'
    raw=read_legs(lab,legs)
    sessions=[x for x in days if d<=x<=xday]
    exit_px=None;exit_ts=None;reason='expiry';worst=0.
    for day in sessions:
        if any(not raw.get(day,{}).get((strike,typ)) for strike,typ in legs.values()):
            if day==xday:break
            continue
        made=session_columns(raw,day,legs,d,entry)
        if made is None:continue
        idx,cols=made
        def val(field,i):return sum(cols[leg][field][i] for leg in legs)
        for i,ts in enumerate(idx):
            if i==0 and val('Open',i)>=level:
                exit_px={leg:cols[leg]['Open'][i] for leg in legs};exit_ts=ts;reason=reason_stop;break
            v=val('Close',i) # stop_check=high uses high below; close is not used
            v_high=val('High',i)
            worst=max(worst,v_high)
            if v_high>=level:
                target=max(level,val('Open',i))
                exit_px={leg:cols[leg]['Close'][i] for leg in legs}
                big=max(legs,key=lambda leg:exit_px[leg])
                rest=sum(exit_px[leg] for leg in legs if leg!=big)
                exit_px[big]=max(cols[big]['Low'][i],min(cols[big]['High'][i],target-rest))
                exit_ts=ts;reason=reason_stop;break
        if exit_px is not None:break
    est={leg:False for leg in legs}
    if exit_px is None:
        # Expiry fallback: last positive close through 15:30, or a disclosed out-of-band OTM estimate.
        listed=get_listed_strikes(lab,xday)
        exit_px={}
        for leg,(k,typ) in legs.items():
            rows=[]
            for r in raw.get(xday,{}).get((k,typ),[]):
                t=r['ts'];naive=dt.datetime(t.year,t.month,t.day,t.hour,t.minute,t.second)
                if naive<=dt.datetime.combine(xday,dt.time(15,30)) and r['Close']>0:rows.append(r)
            if rows:exit_px[leg]=rows[-1]['Close']
            elif listed and ((typ=='CE' and k>max(listed)) or (typ=='PE' and k<min(listed))):
                exit_px[leg]=OTM_EXPIRY_PX;est[leg]=True
            else:return None,f'{leg} has no price on expiry day {xday}'
        exit_ts=dt.datetime.combine(xday,dt.time(15,30))
    gross=sum((entry[leg]['Open']-exit_px[leg]) for leg in legs)*QTY
    sell=sum(entry[leg]['Open'] for leg in legs)*QTY
    buy=sum(exit_px[leg] for leg in legs)*QTY
    brk,tax,slip=trade_costs(d,sell,buy)
    return {
        'date':d.isoformat(),'weekday':d.strftime('%a'),'expiry':xday.isoformat(),'contract':f"NIFTY{lab.day:02d}{lab.strftime('%b').upper()}{lab.strftime('%y')}",
        'sessions':len([x for x in sessions if x<=exit_ts.date()]),'entry_time':f'{d} 11:15:00','exit_time':exit_ts.isoformat(sep=' '),
        'exit_reason':reason,'vix_prev':round(vix_prev,4),'atr_week':round(atrw,1),'forward':round(F,1),'atm':atm,'sl_mult':mult,
        'ce_strike':kc,'pe_strike':kp,'ce_floor':floor_used['CE'],'pe_floor':floor_used['PE'],
        'ce_otm':round(kc-F,1),'pe_otm':round(F-kp,1),'lot_size':QTY,'qty':QTY,
        'ce_entry':entry['CE']['Open'],'pe_entry':entry['PE']['Open'],'ce_exit':round(exit_px['CE'],2),'pe_exit':round(exit_px['PE'],2),
        'ce_exit_est':est['CE'],'pe_exit_est':est['PE'],
        'ce_delta':round(b76_delta(F,kc,T,entry['CE']['Open'],'CE'),4),'pe_delta':round(b76_delta(F,kp,T,entry['PE']['Open'],'PE'),4),
        'credit':round(credit*QTY,2),'stop_level':round(level*QTY,2),'mae':round(-(worst-credit)*QTY,2),
        'gross_pnl':round(gross,2),'slippage':slip,'brokerage':brk,'taxes':tax,'net_pnl':round(gross-slip-brk-tax,2),'source':'independent_hf_options_kaggle_futures_hf_vix'
    },None

trades=[];skips=[]
for i,(d,lab,xday) in enumerate(schedule,1):
    try:t,why=run_week(d,lab,xday)
    except Exception as e:
        import traceback
        traceback.print_exc()
        t,why=None,f'error: {type(e).__name__}: {e}'
    if t:trades.append(t)
    else:skips.append({'date':d.isoformat(),'expiry':lab.isoformat(),'reason':why})
    if i%10==0:
        print('processed',i,'/',len(schedule),'trades',len(trades),'skips',len(skips),flush=True)
        with open(ROOT/'independent_partial.json','w') as f:json.dump({'trades':trades,'skips':skips},f)
with open(ROOT/'independent_results.json','w') as f:json.dump({'trades':trades,'skips':skips},f,indent=2)
fields=list(trades[0].keys()) if trades else []
if fields:
    with open(ROOT/'independent_trades.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(trades)
print('DONE trades',len(trades),'skips',len(skips),flush=True)

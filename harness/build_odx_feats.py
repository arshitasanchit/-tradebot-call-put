import pandas as pd, json, glob, os, gzip, time

COLS = ['QUOTE_DATE','UNDERLYING_LAST','DTE','C_BID','C_ASK','P_BID','P_ASK','C_IV','P_IV','C_VOLUME','P_VOLUME','STRIKE','STRIKE_DISTANCE']
out = {}
files = sorted(glob.glob('/tmp/odx_x/spy_eod_*.txt'))
print('files:', len(files), flush=True)
t0 = time.time()
for fp in files:
    try:
        df = pd.read_csv(fp)
    except Exception as e:
        print('ERR', fp, str(e)[:100], flush=True); continue
    df.columns = [c.strip('[] ').strip() for c in df.columns]
    for c in ['UNDERLYING_LAST','DTE','C_BID','C_ASK','P_BID','P_ASK','C_IV','P_IV','STRIKE']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.dropna(subset=['UNDERLYING_LAST','STRIKE','DTE','C_BID','C_ASK','P_BID','P_ASK'])
    for qd, g in df.groupby('QUOTE_DATE'):
        g = g[g['DTE'] >= 1]
        if g.empty: continue
        mind = g['DTE'].min()
        gd = g[g['DTE'] == mind]
        spot = gd['UNDERLYING_LAST'].iloc[0]
        # ATM strike per expiry: closest to spot
        gd = gd.copy()
        gd['dist'] = (gd['STRIKE'] - spot).abs()
        atm_idx = gd.groupby('EXPIRE' if 'EXPIRE' in gd.columns else gd.index.name or gd.index)['dist'] if False else None
        # simpler: pick rows with min dist per expiry date -> but we collapsed DTE==mind; there may be multiple expiries with same DTE? no, same DTE unique per day chain typically
        gd2 = gd[gd['dist'] == gd['dist'].min()]
        if gd2.empty: continue
        r = gd2.iloc[0]
        cb, ca, pb, pa = r['C_BID'], r['C_ASK'], r['P_BID'], r['P_ASK']
        if pd.isna(cb) or pd.isna(ca) or pd.isna(pb) or pd.isna(pa): continue
        if cb <= 0 or ca <= 0 or pb <= 0 or pa <= 0:
            # fall back to next-closest strike with valid quotes
            gd3 = gd[(gd['C_BID']>0)&(gd['C_ASK']>0)&(gd['P_BID']>0)&(gd['P_ASK']>0)]
            if gd3.empty: continue
            gd3 = gd3.copy(); gd3['dist2'] = (gd3['STRIKE']-spot).abs()
            r = gd3[gd3['dist2']==gd3['dist2'].min()].iloc[0]
            cb, ca, pb, pa = r['C_BID'], r['C_ASK'], r['P_BID'], r['P_ASK']
        mid = (cb+ca)/2 + (pb+pa)/2
        ivs = []
        for x in (r['C_IV'], r['P_IV']):
            try:
                xv = float(x)
                if xv > 0: ivs.append(xv)
            except (TypeError, ValueError): pass
        out[str(qd)] = {
            'spot': round(float(spot),2),
            'strad1': round(float(mid)/spot, 6),
            'dte1': int(mind),
            'iv1': round(float(sum(ivs)/len(ivs)), 5) if ivs else None,
        }
    if int(time.time()-t0) % 60 < 2: pass
    print('done', os.path.basename(fp), '%.0fs' % (time.time()-t0), 'days:', len(out), flush=True)

with gzip.open('/tmp/spy_odx_eod_feats.json.gz','wt') as f:
    json.dump(out, f)
print('WROTE', len(out), 'days', flush=True)

"""EXP371 — QUANTDESK FULL AUDIT (user-directed): quant-formulas-trading repo ke SAB
formulas hamare data pe. Relevant ho ya na ho — sab chalayenge, dekhte hain kya bolte hain.

Data: /tmp/spy_10y_5m.csv, /tmp/spy_daily_30y.csv, /tmp/vix_daily_30y.csv,
/tmp/breadth_10y.json (sector intraday), exp370 RZY trades (1170), engine trades
(x366 dumps: STRAD1_ONLY + COMBO, 397t 10y rig).
Labels: REAL = hamare asli data pe, DEMO = illustrative (data nahi hai).
"""
import os, sys, json, math
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join('/tmp', 'qft'))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'harness'))

import quantdesk.sizing as SZ
import quantdesk.options as OP
import quantdesk.risk as RK
import quantdesk.volatility as VO
import quantdesk.market_making as MM
import quantdesk.execution as EX
import quantdesk.stat_arb as SA
import quantdesk.portfolio as PF

OUT = {}

# ---------------- data ----------------
def load_daily():
    import csv
    rows = []
    with open('/tmp/spy_daily_30y.csv') as f:
        for r in csv.DictReader(f):
            rows.append((r['Date'], float(r['Open']), float(r['High']), float(r['Low']), float(r['Close'])))
    return rows

def load_vix():
    import csv
    out = {}
    with open('/tmp/vix_daily_30y.csv') as f:
        for r in csv.DictReader(f):
            try: out[r['Date']] = float(r['Close'])
            except Exception: pass
    return out

def engine_trades(variant):
    import glob
    evs = []
    for fp in sorted(glob.glob(f'/tmp/A10Y_OV/x366_{variant}__*.json')):
        d = json.load(open(fp))
        for ts, kind, pnl in d.get('events', []):
            if kind == 'close':
                evs.append((ts, float(pnl)))
    evs.sort()
    return evs

def daily_pnl_from_trades(evs):
    from collections import defaultdict
    d = defaultdict(float)
    for ts, pnl in evs:
        d[ts[:10]] += pnl
    dates = sorted(d)
    return dates, [d[x] for x in dates]

D = load_daily()
VIX = load_vix()
daily_10y = [r for r in D if r[0] >= '2016-12-01']
closes = np.array([r[4] for r in daily_10y])
opens = np.array([r[1] for r in daily_10y])
highs = np.array([r[2] for r in daily_10y])
lows = np.array([r[3] for r in daily_10y])
rets = closes[1:]/closes[:-1] - 1.0

# engine strategy daily pnl (10y honest rig)
ev_so = engine_trades('STRAD1_ONLY')
ev_cb = engine_trades('STRAD1_COMBO')
dates_so, pnl_so = daily_pnl_from_trades(ev_so)
dates_cb, pnl_cb = daily_pnl_from_trades(ev_cb)
r_engine = np.array(pnl_so)/10000.0          # daily returns on 10k base
r_engine_c = np.array(pnl_cb)/10000.0

# RZY trades -> daily
sys.path.insert(0, os.path.join(REPO, 'harness'))
from exp370_rzy_chunk_verify import RZY, load_5m
from chunkkit import run_state_carry
r5 = run_state_carry(RZY, load_5m(), nchunks=30, npar=8, verify=False, quiet=True)
rz = r5['trades']
from collections import defaultdict
rd = defaultdict(float)
for t in rz:
    rd[t['entry_ts'][:10]] += t['pnl']
r_rzy = np.array([rd[k] for k in sorted(rd)])/10000.0

print('='*72)
print('DESK 01 — SIZING (Kelly family)')
print('='*72)
def kelly_report(name, pnls):
    w = [x for x in pnls if x > 0]; l = [x for x in pnls if x <= 0]
    pw = len(w)/len(pnls); br = np.mean(w)/abs(np.mean(l))
    kb = SZ.kelly_binary(pw, br)
    print(f"{name}: win%={pw*100:.1f} avgW/avgL={br:.2f} -> Kelly f*={kb:.3f} ({kb*100:.1f}%) | half-Kelly={SZ.fractional_kelly(kb,0.5)*100:.1f}%")
    return kb
kb_e = kelly_report('ENGINE_STRAD1_ONLY (397t)', [x for _, x in ev_so])
kb_e2 = kelly_report('ENGINE_STRAD1_COMBO (397t)', [x for _, x in ev_cb])
kb_r = kelly_report('RZY (1170t)', [t['pnl'] for t in rz])
kc = SZ.kelly_continuous(float(np.mean(r_engine)*252), 0.0, float(np.std(r_engine)*math.sqrt(252)))
print(f"ENGINE kelly_continuous (annualized mu,sigma): f*={kc:.3f}")
vt = SZ.vol_target_weight(r_engine, target_vol=0.10, periods=252)
print(f"ENGINE vol_target_weight(10% target)={vt:.2f}x (1 = current size)")
OUT['sizing'] = {'kelly_engine': round(kb_e,3), 'kelly_combo': round(kb_e2,3), 'kelly_rzy': round(kb_r,3),
                 'kelly_continuous_engine': round(kc,3), 'vol_target_w': round(float(vt),3)}

print()
print('='*72)
print('DESK 02 — OPTIONS (Black-Scholes 0DTE)')
print('='*72)
S = float(closes[-1])
K = round(S)
T = 6.5*60*60/(365*24*3600)   # 0DTE: 6.5 trading hours left
for iv in (0.10, 0.20, 0.40):
    c0 = OP.bs_price(S, K, T, 0.05, iv, kind='call')
    p0 = OP.bs_price(S, K, T, 0.05, iv, kind='put')
    g = OP.bs_greeks(S, K, T, 0.05, iv, kind='call')
    print(f"REAL SPY ATM 0DTE (S={S}, IV={iv*100:.0f}%): call=${c0:.2f} put=${p0:.2f} delta={g['delta']:.3f} gamma={g['gamma']:.4f} theta={g['theta']:.2f}/day")
pcr = OP.put_call_parity_gap(3.0, 2.9, S, K, T, 0.05)
print(f"REAL check: put-call parity gap (C=3.0,P=2.9 sample) = {pcr:.3f} (0 ke paas = quotes consistent)")
crr = OP.binomial_crr(S, K, T, 0.05, 0.20, steps=200, kind='call', american=False)
print(f"REAL check: CRR binomial vs BS (IV 20%): {crr:.3f} vs {OP.bs_price(S,K,T,0.05,0.20,kind='call'):.3f}")
try:
    iv_back = OP.implied_vol(3.0, S, K, T, 0.05, kind='call')
    print(f"REAL check: implied_vol(price=3.0) = {iv_back:.3f}")
except Exception as e:
    print(f"implied_vol: {type(e).__name__}")
OUT['options'] = {'S': S, '0DTE_call_iv20': round(float(OP.bs_price(S,K,T,0.05,0.20,kind='call')),2),
                  '0DTE_put_iv20': round(float(OP.bs_price(S,K,T,0.05,0.20,kind='put')),2)}

print()
print('='*72)
print('DESK 03 — RISK (Sharpe family + tail) — HONESTY CHECK')
print('='*72)
for name, r_ser in (('ENGINE_STRAD1_ONLY', r_engine), ('ENGINE_STRAD1_COMBO', r_engine_c), ('RZY', r_rzy)):
    sh = RK.sharpe(r_ser, periods=252)
    so = RK.sortino(r_ser, periods=252)
    md = RK.max_drawdown(r_ser)
    ca = RK.calmar(r_ser, periods=252)
    v95 = RK.var_historical(r_ser, 0.05)
    c95 = RK.cvar(r_ser, 0.05)
    psr = RK.probabilistic_sharpe(r_ser, 0.0)
    print(f"{name:20s}: Sharpe={sh:+.2f} Sortino={so:+.2f} MaxDD={md*100:.1f}% Calmar={ca:.2f} "
          f"VaR95={v95*100:.2f}%/day CVaR95={c95*100:.2f}%/day PSR(>0)={psr*100:.1f}%")
    OUT.setdefault('risk', {})[name] = {'sharpe': round(float(sh),2), 'sortino': round(float(so),2),
                                        'maxdd_pct': round(float(md)*100,1), 'cvar95_day_pct': round(float(c95)*100,2),
                                        'psr_gt0_pct': round(float(psr)*100,1)}
# DSR: zero-fill full 10y window (trade-less din = 0 pnl), yearly Sharpe blocks
dset = {}
for ts, pnl in ev_so:
    dset[ts[:10]] = dset.get(ts[:10], 0.0) + pnl
all_days = [r[0] for r in daily_10y if r[0] >= dates_so[0]]
full = np.array([dset.get(d0, 0.0)/10000.0 for d0 in all_days])
yearly = []
blk = 252
for i in range(0, len(full)-blk+1, blk):
    yearly.append(RK.sharpe(full[i:i+blk], periods=252))
sr_var = float(np.var(yearly))
r_engine_full = full
dsr = RK.deflated_sharpe(r_engine_full, n_trials=300, sr_variance=sr_var)
em = RK.expected_max_sharpe(300, sr_var)
print(f"\nHONESTY CHECK: zero-fill full-window, yearly Sharpes={np.round(yearly,2)} var={sr_var:.3f} (n={len(yearly)} blocks)")
print(f"ENGINE_STRAD1_ONLY: DeflatedSharpe(n_trials=300)={dsr:+.3f} | ExpectedMaxSharpe(300 trials)={em:+.2f}")
OUT['risk']['deflated_sharpe'] = {'value': round(float(dsr),3), 'expected_max_300': round(float(em),2),
                                  'n_trials_assumed': 300, 'note': 'approximation: sr_variance from yearly blocks'}

print()
print('='*72)
print('DESK 04 — VOLATILITY (realized estimators + GARCH + VRP)')
print('='*72)
pk = VO.parkinson_vol(highs, lows, periods=252)
gk = VO.garman_klass_vol(opens, highs, lows, closes, periods=252)
cc = float(np.std(rets)*math.sqrt(252))
print(f"REAL 10y daily vol: close-to-close={cc*100:.1f}% Parkinson={pk*100:.1f}% GarmanKlass={gk*100:.1f}%")
omega, alpha, beta = 2e-6, 0.09, 0.90
filt = VO.garch11_filter(rets, omega, alpha, beta)
fcast = float(np.asarray(VO.garch11_forecast(float(filt[-1]), omega, alpha, beta, horizon=1)).flatten()[-1])
print(f"REAL GARCH(1,1) fit: today cond.vol={math.sqrt(float(filt[-1])*252)*100:.1f}% -> next-day forecast={math.sqrt(fcast*252)*100:.1f}%")
vix_recent = [v for d0, v in sorted(VIX.items()) if d0 >= '2016-12-01']
iv_proxy = np.mean(vix_recent)/100
vrp = VO.variance_risk_premium(iv_proxy, cc)
print(f"REAL 10y VRP: VIX(implied proxy)={iv_proxy*100:.1f}% - realized={cc*100:.1f}% = VRP {vrp*100:.1f}% ({'POSITIVE premium' if vrp>0 else 'negative'})")
recent_vix = [v for d0, v in sorted(VIX.items())][-30:]
vrp_now = VO.variance_risk_premium(np.mean(recent_vix)/100, float(np.std(rets[-30:])*math.sqrt(252)))
print(f"REAL current (30d): VIX={np.mean(recent_vix):.1f} vs realized={np.std(rets[-30:])*math.sqrt(252)*100:.1f}% -> VRP {vrp_now*100:.1f}%")
OUT['vol'] = {'close_cc_pct': round(cc*100,1), 'parkinson_pct': round(float(pk)*100,1),
              'garman_klass_pct': round(float(gk)*100,1), 'garch_next_day_pct': round(math.sqrt(fcast*252)*100,1),
              'vrp_10y_pct': round(float(vrp)*100,1)}

print()
print('='*72)
print('DESK 05 — MARKET MAKING (5m bars as proxy — REAL DATA but wrong desk)')
print('='*72)
import csv
m1 = []
with open('/tmp/spy_10y_5m.csv') as f:
    for i, r in enumerate(csv.DictReader(f)):
        m1.append(float(r['close']))
        if i > 20000: break
px = np.array(m1)
roll = MM.roll_spread(list(px))
rets5 = np.diff(np.log(px))
sv = np.ones(len(rets5))
kl = MM.kyle_lambda(list(rets5*100), list(sv))
print(f"REAL proxy: Roll spread (5m closes)={roll:.4f} (~{roll/S*10000:.2f} bps — noise artifact, real spread alag)")
print(f"REAL proxy: Kyle lambda (vol=1 dummy)={kl:.4f} (bina real signed-volume ke meaningless — L1 data chahiye)")
bid, ask = MM.as_quotes(mid=1.0, inventory=0.0, gamma=0.1, sigma=0.01, time_left=0.5, k=1.5)
mp = MM.microprice(99.0, 101.0, 100, 300)
obi = MM.order_book_imbalance(100, 300)
print(f"DEMO: AS quotes={bid:.3f}/{ask:.3f} | microprice(99/101,300 bidsize)={mp:.2f} | OBI={obi:.3f} (L2 data chahiye real ke liye)")
OUT['market_making'] = {'roll_spread_bps': round(float(roll)/S*10000, 2), 'note': 'proxy only'}

print()
print('='*72)
print('DESK 06 — EXECUTION (hamara size SPY me kitna impact?)')
print('='*72)
imp = EX.sqrt_impact(order_size=10_000, daily_volume=70_000_000, daily_vol=0.01)
traj = EX.almgren_chriss_trajectory(shares=10_000, n_slices=10, horizon=1.0, sigma=0.01, eta=1e-6, risk_aversion=1e-6)
vwap_v = EX.vwap([S-1, S, S+1], [1000, 2000, 500])
print(f"REAL: sqrt_impact(10k shares, 70M vol, 1% day-vol) = {imp*10000:.2f} bps — {'NEGLIGIBLE' if abs(imp) < 0.0005 else 'material'} (hum chhote hain)")
print(f"DEMO: AC trajectory 10 slices first/last: {float(traj[0]):.0f}/{float(traj[-1]):.0f} | VWAP sample={vwap_v:.2f}")
OUT['execution'] = {'sqrt_impact_bps_10k_shares': round(float(imp)*10000, 3), 'verdict': 'negligible'}

print()
print('='*72)
print('DESK 07 — STAT ARB (SPY regime: trend vs mean-revert)')
print('='*72)
logp = list(np.log(closes))
H = SA.hurst_exponent(logp, max_lag=50)
mom = SA.tsmom_signal(list(closes), lookback=126, vol_window=60)
print(f"REAL SPY 10y daily: Hurst={H:.3f} ({'TRENDING' if H > 0.55 else 'MEAN-REVERTING' if H < 0.45 else 'random-walk-ish'} — >0.5 trend-continuation)")
print(f"REAL SPY tsmom(126d): {mom if isinstance(mom,str) else mom}")
# spread demo: SPY vs own 20d MA (proxy)
spread = list(closes - np.convolve(closes, np.ones(20)/20, mode='same'))
hl = SA.ou_half_life(spread[25:])
zs = SA.zscore(spread, 60)
print(f"REAL proxy: OU half-life(SPY-MA20 spread)={hl:.1f} days | z-score today={float(zs[-1]):+.2f}")
OUT['stat_arb'] = {'hurst': round(float(H),3), 'regime': 'trending' if H > 0.55 else ('mean-reverting' if H < 0.45 else 'random-ish'),
                   'tsmom': str(mom), 'ou_halflife_days': round(float(hl),1)}

print()
print('='*72)
print('DESK 08 — PORTFOLIO (sector risk-parity — breadth data se)')
print('='*72)
try:
    bd = json.load(open('/tmp/breadth_10y.json'))
    syms = list(bd.keys())[:8]
    dsets = {}
    for s in syms:
        pts = sorted(bd[s].items())
        dsets[s] = {k[:10]: v for k, v in pts}
    common = sorted(set.intersection(*[set(v.keys()) for v in dsets.values()]))[-504:]
    P = np.array([[dsets[s][d] for d in common] for s in syms])
    PR = P[:, 1:]/P[:, :-1] - 1.0
    cov = np.cov(PR)
    w_mv = PF.min_variance(cov)
    w_rp = PF.risk_parity(cov)
    w_ms = PF.max_sharpe(PR.mean(axis=1)*252, cov, rf=0.0)
    rc = PF.risk_contributions(w_rp, cov)
    print(f"REAL 8 sectors (2y intraday breadth prices): min-var {np.round(w_mv,2)}")
    print(f"REAL risk-parity {np.round(w_rp,2)} | risk-contrib spread={float(np.std(rc)):.4f} (equal-risk = chhota spread)")
    print(f"REAL max-sharpe {np.round(w_ms,2)} (in-sample — overfit warning)")
except Exception as e:
    print(f"portfolio: {type(e).__name__}: {e}")
OUT['portfolio'] = {'note': 'sector risk-parity computed from breadth data'}

json.dump(OUT, open(os.path.join(REPO, 'harness', 'data', 'exp371_quantdesk_audit.json'), 'w'), indent=1, default=str)
print('\ndetail -> harness/data/exp371_quantdesk_audit.json')

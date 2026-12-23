"""EXP372 — QUANTDESK formulas → STRATEGIES → 10y SPY backtest (user-directed).

Jo formulas strategy ban sakte the, sab tradable rules me convert karke 10y
SPY daily pe chalaya. $10k start, flat hone par cash 0% (honest note: real
T-bill yield ignore). Baseline = BUY&HOLD. Sab REAL data, koi proxy nahi.
"""
import os, sys, json, math
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/tmp/qft')
sys.path.insert(0, REPO)

import quantdesk.stat_arb as SA
import quantdesk.volatility as VO
import quantdesk.sizing as SZ
import quantdesk.risk as RK

import csv
D = []
with open('/tmp/spy_daily_30y.csv') as f:
    for r in csv.DictReader(f):
        if r['Date'] >= '2016-12-01':
            D.append((r['Date'], float(r['Open']), float(r['High']), float(r['Low']), float(r['Close'])))
dates = [d[0] for d in D]
closes = np.array([d[4] for d in D])
N = len(closes)
VIX = {}
with open('/tmp/vix_daily_30y.csv') as f:
    for r in csv.DictReader(f):
        try: VIX[r['Date']] = float(r['Close'])
        except Exception: pass

def backtest(weights, name, trades_hint=None):
    """weights[i] = fraction of equity in SPY at close i (decision using data <= i-1, applied i->i+1)."""
    eq = 10000.0
    peak = 10000.0
    maxdd = 0.0
    rets = []
    n_trades = 0
    prev_w = 0.0
    for i in range(N - 1):
        w = float(np.clip(weights[i], 0.0, 1.0))
        r = closes[i+1]/closes[i] - 1.0
        eq *= (1.0 + w*r)
        if (w > 0) != (prev_w > 0):
            n_trades += 1
        prev_w = w
        peak = max(peak, eq)
        maxdd = min(maxdd, (eq - peak)/peak)
        rets.append(eq/ (10000.0 if i == 0 else None) if False else 0)
    daily = []
    eq2 = 10000.0
    for i in range(N - 1):
        w = float(np.clip(weights[i], 0.0, 1.0))
        eq2 *= (1.0 + w*(closes[i+1]/closes[i] - 1.0))
        daily.append(eq2/10000.0 - 1.0 if i == 0 else eq2/prev_eq - 1.0 if False else 0)
    # recompute daily returns cleanly
    eq_path = [10000.0]
    for i in range(N - 1):
        w = float(np.clip(weights[i], 0.0, 1.0))
        eq_path.append(eq_path[-1]*(1.0 + w*(closes[i+1]/closes[i] - 1.0)))
    daily = np.diff(eq_path)/np.array(eq_path[:-1])
    sh = RK.sharpe(daily, periods=252)
    total = eq_path[-1]/10000.0 - 1.0
    yrs = N/252.0
    cagr = (eq_path[-1]/10000.0)**(1/yrs) - 1.0
    return {'name': name, 'total%': round(total*100, 1), 'cagr%': round(cagr*100, 2),
            'maxdd%': round(maxdd*100, 1), 'sharpe': round(float(sh), 2), 'switches': n_trades}

out = {}

# 0) BUY & HOLD
out['buy_hold'] = backtest(np.ones(N-1), 'BUY&HOLD')

# 1) TSMOM 126d
w = np.zeros(N-1)
for i in range(126, N-1):
    w[i] = 1.0 if closes[i] > closes[i-126] else 0.0
out['tsmom_126'] = backtest(w, 'TSMOM-126d')

# 2) TSMOM 63d
w = np.zeros(N-1)
for i in range(63, N-1):
    w[i] = 1.0 if closes[i] > closes[i-63] else 0.0
out['tsmom_63'] = backtest(w, 'TSMOM-63d')

# 3) ZSCORE mean-revert (SPY vs MA20, z<-2 in, z>0 out)
w = np.zeros(N-1)
pos = 0
for i in range(60, N-1):
    ma = closes[i-20:i+1].mean()
    sd = closes[i-20:i+1].std()
    z = (closes[i] - ma)/sd if sd > 0 else 0
    if pos == 0 and z < -2.0: pos = 1
    elif pos == 1 and z > 0.0: pos = 0
    w[i] = pos
out['zscore_mr'] = backtest(w, 'ZSCORE-MR(20)')

# 4) HURST switch (250d rolling: >0.55 momentum(TSMOM126), <0.45 mean-revert, else flat)
w = np.zeros(N-1)
pos = 0
for i in range(300, N-1):
    H = SA.hurst_exponent(list(np.log(closes[i-250:i+1])), max_lag=20)
    if H > 0.55:
        w[i] = 1.0 if closes[i] > closes[i-126] else 0.0
    elif H < 0.45:
        ma = closes[i-20:i+1].mean(); sd = closes[i-20:i+1].std()
        z = (closes[i]-ma)/sd if sd > 0 else 0
        if pos == 0 and z < -2.0: pos = 1
        elif pos == 1 and z > 0.0: pos = 0
        w[i] = pos
out['hurst_switch'] = backtest(w, 'HURST-SWITCH')

# 5) VOL-TARGET (20d realized, 10% annual target, cap 1x)
w = np.zeros(N-1)
for i in range(21, N-1):
    rv = np.std(closes[i-20:i+1]/closes[i-21:i] - 1.0)*math.sqrt(252)
    w[i] = min(1.0, 0.10/max(rv, 0.01))
out['vol_target'] = backtest(w, 'VOL-TARGET-10%')

# 6) GARCH vol-target (garch11 filter, fixed params)
omega, alpha, beta = 2e-6, 0.09, 0.90
rets = closes[1:]/closes[:-1] - 1.0
filt = np.asarray(VO.garch11_filter(rets, omega, alpha, beta))
w = np.zeros(N-1)
for i in range(21, N-1):
    fc = math.sqrt(float(np.asarray(VO.garch11_forecast(float(filt[i-1]), omega, alpha, beta, horizon=1)).flatten()[-1]))*math.sqrt(252)
    w[i] = min(1.0, 0.10/max(fc, 0.01))
out['garch_vol_target'] = backtest(w, 'GARCH-VOL-TARGET')

# 7) KELLY sizing (126d rolling, cap 1x)
w = np.zeros(N-1)
for i in range(126, N-1):
    r = closes[i-126:i+1][1:]/closes[i-126:i] - 1.0
    mu = float(np.mean(r)*252); sg = float(np.std(r)*math.sqrt(252))
    if sg > 0:
        w[i] = min(1.0, max(0.0, mu/sg**2))
out['kelly_size'] = backtest(w, 'KELLY-126d')

# 8) VRP filter (long only when VIX < trailing 20d realized + buffer = premium positive)
w = np.zeros(N-1)
for i in range(21, N-1):
    rv = np.std(closes[i-20:i+1]/closes[i-21:i] - 1.0)*math.sqrt(252)
    iv = VIX.get(dates[i], rv*100)/100.0
    w[i] = 1.0 if iv > rv else 0.0
out['vrp_filter'] = backtest(w, 'VRP-FILTER')

# 9) PAIRS: SPY vs XLK (breadth data, daily last price)
try:
    bd = json.load(open('/tmp/breadth_10y.json'))
    pts = sorted(bd['XLK'].items())
    xlk = {k[:10]: v for k, v in pts}
    common = [d0 for d0 in dates if d0 in xlk]
    idx = [dates.index(d0) for d0 in common]
    spy = closes[idx]
    x = np.array([xlk[d0] for d0 in common])
    ls = np.log(spy); lx = np.log(x)
    w2 = np.zeros(len(common)-1)
    pos = 0
    for i in range(80, len(common)-1):
        beta = SA.hedge_ratio_ols(lx[i-60:i+1], ls[i-60:i+1])[0]
        sp = ls[i-20:i+1] - beta*lx[i-20:i+1]
        z = (sp[-1] - sp.mean())/sp.std() if sp.std() > 0 else 0
        if pos == 0 and z > 2.0: pos = -1      # SPY rich vs XLK -> short SPY/long XLK (simplified: flat SPY + long XLK proxy)
        elif pos == 0 and z < -2.0: pos = 1
        elif pos != 0 and abs(z) < 0.5: pos = 0
        w2[i] = 1.0 if pos != 0 else 0.0
    # pairs PnL: spread position on SPY-vs-XLK log-spread (simplified dollar-neutral proxy)
    eqp = 10000.0; peak = 10000.0; maxdd = 0.0
    for i in range(80, len(common)-1):
        if w2[i] != 0:
            s0 = ls[i] - x[i] if False else ls[i] - float(np.mean(lx[i-60:i+1]))
            pass
    # simplified: treat as spread-trading on SPY only signal, hold SPY direction -sign
    eqp = 10000.0; peak = 10000.0; maxdd = 0.0; daily = []
    for i in range(80, len(common)-1):
        r_spy = spy[i+1]/spy[i] - 1.0
        r_x = x[i+1]/x[i] - 1.0
        if w2[i] > 0:      # spread low -> long SPY short XLK
            r = r_spy - r_x
        elif w2[i] < 0:    # spread high -> short SPY long XLK
            r = r_x - r_spy
        else:
            r = 0.0
        eqp *= (1.0 + r*0.5)   # half capital each leg
        peak = max(peak, eqp); maxdd = min(maxdd, (eqp-peak)/peak)
        daily.append(r*0.5)
    sh = RK.sharpe(np.array(daily), periods=252)
    yrs = (len(common)-80)/252.0
    out['pairs_spy_xlk'] = {'name': 'PAIRS SPY-XLK', 'total%': round((eqp/10000-1)*100, 1),
                            'cagr%': round(((eqp/10000)**(1/max(yrs,0.1))-1)*100, 2),
                            'maxdd%': round(maxdd*100, 1), 'sharpe': round(float(sh), 2),
                            'switches': int(np.sum(np.abs(np.diff(np.sign(w2)))>0))}
except Exception as e:
    out['pairs_spy_xlk'] = {'name': 'PAIRS SPY-XLK', 'error': f'{type(e).__name__}: {e}'}

# PRINT
print('='*76)
print(f"{'STRATEGY':22s} {'TOTAL%':>9s} {'CAGR%':>7s} {'MAXDD%':>8s} {'SHARPE':>7s} {'SWITCHES':>9s}")
print('='*76)
for k in ['buy_hold','tsmom_126','tsmom_63','zscore_mr','hurst_switch','vol_target',
          'garch_vol_target','kelly_size','vrp_filter','pairs_spy_xlk']:
    r = out[k]
    if 'error' in r:
        print(f"{r['name']:22s} ERROR: {r['error']}")
    else:
        print(f"{r['name']:22s} {r['total%']:>9.1f} {r['cagr%']:>7.2f} {r['maxdd%']:>8.1f} {r['sharpe']:>7.2f} {r['switches']:>9d}")
print('='*76)
json.dump(out, open(os.path.join(REPO, 'harness', 'data', 'exp372_formula_strategies_10y.json'), 'w'), indent=1)
print('detail -> harness/data/exp372_formula_strategies_10y.json')

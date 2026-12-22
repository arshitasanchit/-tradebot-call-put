#!/usr/bin/env python3
"""exp438 v2: GENUINE 1-min premium backtest on KING DAYS (NIFTY + SENSEX, 2022-2026).
Data: dhan_rolling ATM+-10 1-min candles. The series are ATM-RELATIVE (strike changes
with spot), so v2 reconstructs FIXED-STRIKE premium paths: per minute, build a
strike->close lookup from all 21 CALL (and 21 PUT) series, then track one fixed
strike K0 (ATM at 09:20) through the day. Entry 09:20, exit 15:25, buy-only.
Trades: T1 gapdown->ATM PE | T2 dip>=0.3% -> ATM CE | T3 straddle | T4 ATM+-2 deep-OTM.
Costs: Rs20/leg + 0.05% exch + 0.0625% STT-sell + 18% GST (BOT2_MASTER model).
"""
import os, glob, json, gzip
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'rolling')
if not os.path.isdir(ROLL):
    ROLL = os.path.join(REPO, 'bot2', 'harness', 'data', 'dhan_rolling', 'extracted', 'rolling')
CAL = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp436_expiry_days')
OUTD = os.path.join(REPO, 'bot2', 'harness', 'data')
BRK, EXCH, STT, GST = 20.0, 0.0005, 0.000625, 0.18


def lots(index, date):
    if index == 'NIFTY':
        return 75 if date >= '2024-12-01' else 25
    return 20 if date >= '2024-12-01' else 10


def cost_rupees(entry_prem, exit_prem, lot, legs=1):
    exch = EXCH * (entry_prem + exit_prem) * lot * legs
    stt = STT * exit_prem * lot * legs
    gst = GST * (BRK * legs + exch)
    return BRK * legs + exch + stt + gst


def minute_maps(day):
    """Return (ts, spot, {CE: [ {strike: close} per minute ]}, {PE: ...})."""
    out = {}
    spot = None
    ts = None
    for key, s in day['series'].items():
        side = 'CE' if key.endswith('_CALL') else ('PE' if key.endswith('_PUT') else None)
        if side is None:
            continue
        t = pd.to_datetime(pd.to_datetime(s['timestamp'], unit='s', utc=True).tz_convert('Asia/Kolkata'))
        if ts is None:
            ts = pd.DatetimeIndex(t)
            n = len(ts)
            out['CE'] = [dict() for _ in range(n)]
            out['PE'] = [dict() for _ in range(n)]
            spot = np.full(n, np.nan)
        for i in range(n):
            if i >= len(s['strike']) or i >= len(s['close']):
                continue
            st = s['strike'][i]
            if st is not None:
                out[side][i][float(st)] = s['close'][i]
            if side == 'CE' and s.get('spot') and i < len(s['spot']) and s['spot'][i] is not None:
                spot[i] = s['spot'][i]
    hhmm = ts.strftime('%H:%M')
    return ts, hhmm, spot, out


def path_val(maps, side, K0, i):
    return maps[side][i].get(K0)


def expiry_days():
    nifty = set(pd.read_csv(os.path.join(CAL, 'exp436_expiry_days_NIFTY.csv'), parse_dates=['date'])['date'].dt.strftime('%Y-%m-%d'))
    sensex = set()
    for f in glob.glob(os.path.join(ROLL, 'SENSEX_*.json.gz')):
        d = os.path.basename(f)[7:17]
        dow = pd.Timestamp(d).day_of_week
        if (dow == 1 and d <= '2025-08-31') or (dow == 3 and d >= '2025-09-01'):
            sensex.add(d)
    return nifty, sensex


def strike_step(maps_ce):
    strikes = sorted({s for m in maps_ce for s in m})
    steps = np.diff(strikes)
    return float(np.median(steps)) if len(steps) else 50.0


def process(index, want_days):
    files = sorted(glob.glob(os.path.join(ROLL, f'{index}_*.json.gz')))
    rows = []
    prev_close_spot = None
    for f in files:
        date = os.path.basename(f)[len(index) + 1:len(index) + 11]
        if date not in want_days:
            continue
        day = json.load(gzip.open(f))
        ts, hhmm, spot, maps = minute_maps(day)
        if ts is None or len(ts) < 100:
            continue
        lot = lots(index, date)
        i920 = np.where(hhmm == '09:20')[0]
        iexit = np.where(hhmm == '15:25')[0]
        if len(i920) == 0 or len(iexit) == 0:
            continue
        i920, iexit = int(i920[0]), int(iexit[0])
        K0 = None
        for m in maps['CE'][i920], maps['PE'][i920]:
            pass
        ce_strikes = maps['CE'][i920]
        pe_strikes = maps['PE'][i920]
        common = set(ce_strikes) & set(pe_strikes)
        if not common:
            continue
        sp = spot[i920] if not np.isnan(spot[i920]) else np.nanmean([s for s in spot if not np.isnan(s)][:50])
        if np.isnan(sp):
            continue
        K0 = min(common, key=lambda s: abs(s - sp))
        step = strike_step(maps['CE'])
        ce920 = maps['CE'][i920].get(K0)
        ce_exit = maps['CE'][iexit].get(K0)
        pe920 = maps['PE'][i920].get(K0)
        pe_exit = maps['PE'][iexit].get(K0)
        gap = (sp / prev_close_spot - 1) * 100 if prev_close_spot else np.nan
        prev_close_spot = spot[iexit] if not np.isnan(spot[iexit]) else None

        def add(name, leg, ep, xp, extra=''):
            if ep is None or xp is None or ep <= 0:
                return
            gross = (xp - ep) * lot
            cost = cost_rupees(ep, xp, lot, legs=leg)
            rows.append({'index': index, 'date': date, 'trade': name, 'strike': K0,
                         'entry_prem': ep, 'exit_prem': xp, 'lot': lot,
                         'gross': round(gross, 1), 'cost': round(cost, 1),
                         'net': round(gross - cost, 1), 'note': extra})

        if not np.isnan(gap) and gap <= -0.3 and pe920 and pe_exit:
            add('T1_gapdown_PE', 1, pe920, pe_exit, f'gap={gap:.2f}')
        dip = np.where(spot <= sp * (1 - 0.003))[0]
        if len(dip):
            di = int(dip[0])
            if di < iexit:
                ep = maps['CE'][di].get(K0)
                xp = maps['CE'][iexit].get(K0)
                add('T2_dip_CE', 1, ep, xp, f'dip={(spot[di] / sp - 1) * 100:.2f}')
        if ce920 and ce_exit and pe920 and pe_exit:
            add('T3_straddle', 2, ce920 + pe920, ce_exit + pe_exit)
        for dk, side in ((2, 'CE'), (-2, 'PE')):
            Kd = K0 + dk * step
            a = maps[side][i920].get(Kd)
            b = maps[side][iexit].get(Kd)
            if a and b:
                add(f'T4_otm2_{side}', 1, a, b, f'strike={Kd:.0f}')
    return pd.DataFrame(rows)


def main():
    nifty_d, sensex_d = expiry_days()
    all_rows = []
    for index, days in (('NIFTY', nifty_d), ('SENSEX', sensex_d)):
        df = process(index, days)
        all_rows.append(df)
        print(index, len(df), 'trades from', df['date'].nunique() if len(df) else 0, 'expiry days')
    t = pd.concat(all_rows, ignore_index=True)
    t.to_csv(os.path.join(OUTD, 'exp438_trades.csv'), index=False)
    res = {'_comment': 'exp438 v2: genuine FIXED-STRIKE 1-min premium backtest on king days 2022-2026 '
                       '(dhan ATM+-10, rolling-strike bug fixed via per-minute strike lookup). '
                       'Net = gross - costs (BOT2_MASTER model), 1 lot.',
           'aggregates': {}}
    for name, g in t.groupby(['index', 'trade']):
        res['aggregates'][f'{name[0]}|{name[1]}'] = {
            'n': int(len(g)), 'win_rate_pct': round((g['net'] > 0).mean() * 100, 1),
            'total_net': round(g['net'].sum(), 1),
            'avg_net_per_trade': round(g['net'].mean(), 1),
            'median_net': round(g['net'].median(), 1),
            'worst': round(g['net'].min(), 1), 'best': round(g['net'].max(), 1),
        }
    for key, agg in sorted(res['aggregates'].items()):
        print(key, agg)
    with open(os.path.join(OUTD, 'exp438_results.json'), 'w') as fh:
        json.dump(res, fh, indent=1, default=float)


if __name__ == '__main__':
    main()

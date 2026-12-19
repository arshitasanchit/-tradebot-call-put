#!/usr/bin/env python3
"""exp437: 10-year KING DAY day-level backtest (2015-2026).
GENUINE + SACH: this is a DIRECTION/STATS test on real expiry-day data.
It is NOT a premium entry-exit P&L simulation (that needs 1-min premiums).
Outputs: bot2/harness/data/exp437_kingday_10y_results.json
"""
import os, json
import pandas as pd
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IN = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp436_expiry_days')
OUT = os.path.join(REPO, 'bot2', 'harness', 'data', 'exp437_kingday_10y_results.json')

GAP_T = -0.3
DIP_T = -0.3


def load(sym):
    df = pd.read_csv(os.path.join(IN, f'exp436_expiry_days_{sym}.csv'), parse_dates=['date'])
    df = df.dropna(subset=['open', 'close', 'low', 'high', 'gap_pct']).copy()
    df['era'] = np.where(df['date'] < '2025-09-01', 'thursday-era(2015-2025)', 'tuesday-era(2025-2026)')
    return df


def stats(sub, label):
    if sub.empty:
        return {'n': 0, 'label': label}
    n = len(sub)
    fall = (sub['close_chg_pct'] < 0).mean() * 100
    return {
        'label': label, 'n': int(n),
        'fall_rate_pct': round(fall, 1),
        'rise_rate_pct': round(100 - fall, 1),
        'avg_move_open_to_close_pct': round(sub['close_chg_pct'].mean(), 3),
        'median_move_pct': round(sub['close_chg_pct'].median(), 3),
        'avg_move_pts': round((sub['close'] - sub['open']).mean(), 1),
    }


def dip_stats(df, label):
    df = df.copy()
    df['dip_pct'] = (df['low'] / df['open'] - 1) * 100
    sub = df[df['dip_pct'] <= DIP_T]
    if sub.empty:
        return {'n': 0, 'label': label}
    rec = ((sub['close'] / sub['low'] - 1) * 100 >= 0.3)
    above_open = (sub['close'] > sub['open'])
    return {
        'label': label, 'n': int(len(sub)),
        'recovered_from_dip_03pct_rate_pct': round(rec.mean() * 100, 1),
        'closed_above_open_rate_pct': round(above_open.mean() * 100, 1),
        'avg_dip_depth_pct': round(sub['dip_pct'].mean(), 2),
        'avg_close_from_low_pct': round(((sub['close'] / sub['low'] - 1) * 100).mean(), 2),
    }


def otm_stats(df, label):
    df = df.copy()
    sub = df.dropna(subset=['otm05_ce', 'otm05_pe'])
    if sub.empty:
        return {'n': 0, 'label': label}
    return {
        'label': label, 'n': int(len(sub)),
        'otm05_ce_close_median': round(sub['otm05_ce'].median(), 2),
        'otm05_pe_close_median': round(sub['otm05_pe'].median(), 2),
        'otm05_ce_paid_gt5_pct': round((sub['otm05_ce'] > 5).mean() * 100, 1),
        'otm05_pe_paid_gt5_pct': round((sub['otm05_pe'] > 5).mean() * 100, 1),
        'otm05_both_under1_pct': round(((sub['otm05_ce'] < 1) & (sub['otm05_pe'] < 1)).mean() * 100, 1),
    }


def main():
    res = {'_comment': ('exp437: 10y KING DAY day-level backtest (2015-2026). DIRECTION/STATS test on real '
                        'expiry-day data — NOT premium entry-exit P&L (needs 1-min premiums). '
                        'Rule 3A columns: Tue/Thu only. "fall_rate" = close<open after signal (PE side); '
                        'dip = intraday low <= open-0.3%; recovery = close >= low+0.3%.'),
           'symbols': {}}
    for sym in ('NIFTY', 'BANKNIFTY'):
        df = load(sym)
        tue_thu = df[df['weekday'].isin(['Tuesday', 'Thursday'])]
        r = {
            'total_expiry_days_with_full_data': int(len(df)),
            'A_gapdown_arm1': {
                'all_days': stats(df[df['gap_pct'] <= GAP_T], 'gapdown all expiry days'),
                'rule3A_only': stats(tue_thu[tue_thu['gap_pct'] <= GAP_T], 'gapdown Tue/Thu only (RULE 3A)'),
                'by_weekday': {wd: stats(g[g['gap_pct'] <= GAP_T], wd) for wd, g in df[df['gap_pct'] <= GAP_T].groupby('weekday')},
                'baseline_all_expiry_days': stats(df, 'no-signal baseline: every expiry day'),
            },
            'B_dip_arm2': {
                'all_days': dip_stats(df, 'dip all expiry days'),
                'rule3A_only': dip_stats(tue_thu, 'dip Tue/Thu only (RULE 3A)'),
            },
            'C_deep_otm_expiry_day': {
                'all_days': otm_stats(df, '0.5% OTM close premiums, all expiry days'),
                'rule3A_only': otm_stats(tue_thu, '0.5% OTM, Tue/Thu only'),
            },
            'D_era_check': {
                'nifty_tuesday_era': stats(df[(df['era'] == 'tuesday-era(2025-2026)')], 'NIFTY Tue-era 2025-26 (all expiry days)'),
                'nifty_thursday_era': stats(df[(df['era'] != 'tuesday-era(2025-2026)')], 'NIFTY Thu-era 2015-2025'),
            },
        }
        res['symbols'][sym] = r
        print(sym, 'done')
    with open(OUT, 'w') as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res['symbols']['NIFTY']['A_gapdown_arm1'], indent=1))


if __name__ == '__main__':
    main()

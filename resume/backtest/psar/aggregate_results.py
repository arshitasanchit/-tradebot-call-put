#!/usr/bin/env python3
import csv
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def max_dd(rows):
    cumulative = 0.0
    peak = 0.0
    drawdown = 0.0
    for row in rows:
        cumulative += float(row['net_pnl'])
        peak = max(peak, cumulative, 0.0)
        drawdown = min(drawdown, cumulative - peak)
    return -drawdown


def metrics(rows):
    values = [float(row['net_pnl']) for row in rows]
    if not values:
        return {'trades': 0}
    wins = sum(value > 0 for value in values)
    losses = sum(value < 0 for value in values)
    gross_profit = sum(value for value in values if value > 0)
    gross_loss = -sum(value for value in values if value < 0)
    margins = [float(row['margin']) for row in rows]
    return {
        'trades': len(rows),
        'wins': wins,
        'losses': losses,
        'zero': sum(value == 0 for value in values),
        'wr_pct': round(100 * wins / len(rows), 4),
        'net_pnl': round(sum(values), 2),
        'mean_net': round(statistics.mean(values), 4),
        'median_net': round(statistics.median(values), 2),
        'worst_net': round(min(values), 2),
        'best_net': round(max(values), 2),
        'max_dd': round(max_dd(rows), 2),
        'gross_pnl': round(sum(float(row['gross_pnl']) for row in rows), 2),
        'slippage': round(sum(float(row['slippage']) for row in rows), 2),
        'brokerage': round(sum(float(row['brokerage']) for row in rows), 2),
        'taxes': round(sum(float(row['taxes']) for row in rows), 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'exit_reasons': dict(Counter(row['exit_reason'] for row in rows)),
        'margin_min': round(min(margins), 2),
        'margin_max': round(max(margins), 2),
        'margin_mean': round(statistics.mean(margins), 2),
    }


def year_wise(rows):
    years = sorted({row['entry_time'][:4] for row in rows})
    return {year: metrics([row for row in rows if row['entry_time'].startswith(year)]) for year in years}


def key(row, fields):
    values = []
    for field in fields:
        value = row[field]
        if field in ('entry_px', 'exit_px'):
            value = str(float(value))
        values.append(value)
    return tuple(values)


def key_set(rows, fields):
    return {key(row, fields) for row in rows}


def daily(rows):
    out = {}
    for row in rows:
        day = row['entry_time'][:10]
        out[day] = out.get(day, 0.0) + float(row['net_pnl'])
    return out


def main():
    original = read_csv(ROOT / 'data/original_trade_log.csv')
    original_bounded = [row for row in original if row['entry_time'] <= '2024-10-31 23:59:59']
    primary = read_csv(ROOT / 'results/aligned_trades.csv')
    raw = read_csv(ROOT / 'results/raw_trades.csv')
    keys = ['entry_time', 'exit_time', 'side', 'entry_px', 'exit_px', 'exit_reason']
    time_side = ['entry_time', 'exit_time', 'side']
    original_keys = key_set(original_bounded, keys)
    original_ts = key_set(original_bounded, time_side)
    primary_keys = key_set(primary, keys)
    primary_ts = key_set(primary, time_side)
    raw_keys = key_set(raw, keys)
    raw_ts = key_set(raw, time_side)
    original_daily = daily(original_bounded)
    primary_daily = daily(primary)
    common = sorted(set(original_daily) & set(primary_daily))
    coverage = json.loads((ROOT / 'data/data_coverage.json').read_text())
    partial_dates = [row['date'] for row in coverage['f1']['partial_or_nonstandard_sessions']]
    qualified = [row for row in primary if any(row['entry_time'][:10] <= day <= row['exit_time'][:10] for day in partial_dates)]
    calculated = {
        'original_full': metrics(original),
        'original_bounded': metrics(original_bounded),
        'primary': metrics(primary),
        'raw_sensitivity': metrics(raw),
        'primary_minus_original_bounded_net': round(sum(float(row['net_pnl']) for row in primary) - sum(float(row['net_pnl']) for row in original_bounded), 2),
        'primary_wr_minus_original_bounded_pp': round(100 * sum(float(row['net_pnl']) > 0 for row in primary) / len(primary) - 100 * sum(float(row['net_pnl']) > 0 for row in original_bounded) / len(original_bounded), 4),
        'primary_max_dd_minus_original_bounded': round(metrics(primary)['max_dd'] - metrics(original_bounded)['max_dd'], 2),
        'match': {
            'primary_exact_trade_keys': len(original_keys & primary_keys),
            'primary_exact_trade_keys_denominator': len(primary),
            'primary_timestamp_side_matches': len(original_ts & primary_ts),
            'primary_timestamp_side_denominator': len(primary),
            'raw_exact_trade_keys': len(original_keys & raw_keys),
            'raw_timestamp_side_matches': len(original_ts & raw_ts),
            'common_entry_dates': len(common),
            'common_date_original_net': round(sum(original_daily[day] for day in common), 2),
            'common_date_primary_net': round(sum(primary_daily[day] for day in common), 2),
            'common_date_difference': round(sum(primary_daily[day] - original_daily[day] for day in common), 2),
            'primary_only_entry_dates': sorted(set(primary_daily) - set(original_daily)),
            'original_only_entry_dates': sorted(set(original_daily) - set(primary_daily)),
        },
        'primary_year_wise': year_wise(primary),
        'original_bounded_year_wise': year_wise(original_bounded),
        'raw_year_wise': year_wise(raw),
        'coverage_qualified_count': len(qualified),
        'risk_based_2x_max_dd': round(2 * metrics(primary)['max_dd'], 2),
    }
    stored = json.loads((ROOT / 'results/comparison.json').read_text())
    for field in ('original_full', 'original_bounded', 'primary', 'raw_sensitivity', 'primary_minus_original_bounded_net', 'primary_wr_minus_original_bounded_pp', 'primary_max_dd_minus_original_bounded', 'match', 'primary_year_wise', 'original_bounded_year_wise', 'raw_year_wise'):
        assert calculated[field] == stored[field], (field, calculated[field], stored[field])
    assert calculated['coverage_qualified_count'] == stored['coverage_qualified']['trades_touching_partial_f1_sessions']
    assert calculated['risk_based_2x_max_dd'] == stored['capital']['risk_based_2x_max_dd']
    verification = dict(calculated)
    verification['status'] = 'VERIFIED: stored aggregates, year-wise metrics, match counts, coverage-qualified count, and capital calculation match'
    (ROOT / 'results/verification.json').write_text(json.dumps(verification, indent=2) + '\n')
    print(json.dumps(verification, indent=2))
    print(verification['status'])


if __name__ == '__main__':
    main()

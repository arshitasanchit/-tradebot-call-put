import csv
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def max_drawdown(rows):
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
    gross_profit = sum(value for value in values if value > 0)
    gross_loss = -sum(value for value in values if value < 0)
    return {
        'trades': len(values),
        'wins': wins,
        'losses': sum(value <= 0 for value in values),
        'wr': 100 * wins / len(values),
        'net': round(sum(values), 2),
        'mean': round(statistics.mean(values), 2),
        'median': round(statistics.median(values), 2),
        'worst': round(min(values), 2),
        'max_dd': round(max_drawdown(rows), 2),
        'gross': round(sum(float(row['gross_pnl']) for row in rows), 2),
        'slippage': round(sum(float(row['slippage']) for row in rows), 2),
        'brokerage': round(sum(float(row['brokerage']) for row in rows), 2),
        'taxes': round(sum(float(row['taxes']) for row in rows), 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'exit_reasons': dict(Counter(row['exit_reason'] for row in rows)),
    }


def main():
    independent = json.loads((ROOT / 'results/independent_results.json').read_text())
    trades = independent['trades']
    with (ROOT / 'data/original_trade_log.csv').open(newline='') as handle:
        original = list(csv.DictReader(handle))
    original_period = [row for row in original if '2021-10-01' <= row['date'] <= '2024-10-31']
    independent_by_date = {row['date']: row for row in trades}
    original_by_date = {row['date']: row for row in original_period}
    common = sorted(set(independent_by_date) & set(original_by_date))
    calculated = {
        'independent': metrics(trades),
        'original_period': metrics(original_period),
        'original_full': metrics(original),
        'common': len(common),
        'common_independent': metrics([independent_by_date[d] for d in common]),
        'common_original': metrics([original_by_date[d] for d in common]),
        'independent_only_dates': sorted(set(independent_by_date) - set(original_by_date)),
        'original_only_dates': sorted(set(original_by_date) - set(independent_by_date)),
        'year_wise': {year: metrics([row for row in trades if row['date'].startswith(year)]) for year in sorted({row['date'][:4] for row in trades})},
        'skips': independent['skips'],
    }
    stored = json.loads((ROOT / 'results/comparison_summary.json').read_text())
    for key in ('independent', 'original_period', 'common_independent', 'common_original'):
        for field, value in stored[key].items():
            assert calculated[key][field] == value, (key, field, calculated[key][field], value)
    assert calculated['common'] == stored['common']
    assert calculated['skips'] == stored['skips']
    (ROOT / 'results/verification.json').write_text(json.dumps(calculated, indent=2) + '\n')
    print(json.dumps(calculated, indent=2))
    print('VERIFIED: stored summaries, skips, and common-date metrics match')


if __name__ == '__main__':
    main()

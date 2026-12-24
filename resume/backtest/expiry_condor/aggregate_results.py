import csv
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def metrics(rows):
    values = [float(row['net_pnl']) for row in rows]
    if not values:
        return {'trades': 0}
    cumulative = 0.0
    peak = 0.0
    drawdown = 0.0
    for value in values:
        cumulative += value
        peak = max(peak, cumulative)
        drawdown = max(drawdown, peak - cumulative)
    wins = sum(value > 0 for value in values)
    losses = sum(value < 0 for value in values)
    gross_profit = sum(value for value in values if value > 0)
    gross_loss = -sum(value for value in values if value < 0)
    return {
        'trades': len(values),
        'wins': wins,
        'losses': losses,
        'win_rate_pct': round(100 * wins / len(values), 2),
        'net_pnl': round(sum(values), 2),
        'mean_pnl': round(statistics.mean(values), 2),
        'median_pnl': round(statistics.median(values), 2),
        'worst_pnl': round(min(values), 2),
        'max_drawdown': round(drawdown, 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'exit_reasons': {reason: sum(row.get('exit_reason') == reason for row in rows) for reason in ('target', 'time')},
    }


def check_result(filename):
    data = json.loads((ROOT / 'results' / filename).read_text())
    calculated = metrics(data['trades'])
    summary = data['summary']
    assert calculated['trades'] == summary['trades'], filename
    assert calculated['wins'] == summary['wins'], filename
    assert calculated['losses'] == summary['losses'], filename
    assert abs(calculated['win_rate_pct'] - 100 * summary['win_rate']) < 0.011, filename
    assert abs(calculated['net_pnl'] - summary['net_pnl']) < 0.011, filename
    assert abs(calculated['mean_pnl'] - summary['mean_pnl']) < 0.011, filename
    assert abs(calculated['median_pnl'] - summary['median_pnl']) < 0.011, filename
    assert abs(calculated['worst_pnl'] - summary['worst_pnl']) < 0.011, filename
    assert abs(calculated['max_drawdown'] - summary['max_drawdown']) < 0.011, filename
    assert calculated['exit_reasons'] == summary['exit_reasons'], filename
    return calculated


def main():
    output = {
        'independent_raw_oi': check_result('independent_raw_oi.json'),
        'independent_oi_forward_filled': check_result('independent_oi_forward_filled.json'),
    }
    with (ROOT / 'results' / 'original_trade_log.csv').open(newline='') as handle:
        output['original_trade_log'] = metrics(list(csv.DictReader(handle)))
    comparison = json.loads((ROOT / 'results' / 'comparison.json').read_text())
    assert output['original_trade_log'] == comparison['original_trade_log']
    for key in ('independent_raw_oi', 'independent_oi_forward_filled'):
        assert output[key] == comparison[key]['full_covered_result'], key
    print(json.dumps(output, indent=2))
    print('VERIFIED: stored summaries and comparison metrics match')


if __name__ == '__main__':
    main()

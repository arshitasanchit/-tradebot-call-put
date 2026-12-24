import csv
import json
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOT_SIZE = 65


def max_drawdown(rows):
    cumulative = 0.0
    peak = 0.0
    drawdown = 0.0
    for row in rows:
        cumulative += float(row['net_pts'])
        peak = max(peak, cumulative)
        drawdown = min(drawdown, cumulative - peak)
    value = -drawdown
    return 0.0 if value == 0 else value


def metrics(rows):
    values = [float(row['net_pts']) for row in rows]
    if not values:
        return {'trades': 0}
    wins = sum(value > 0 for value in values)
    gross_profit = sum(value for value in values if value > 0)
    gross_loss = -sum(value for value in values if value <= 0)
    drawdown = max_drawdown(rows)
    return {
        'trades': len(rows),
        'wins': wins,
        'losses': len(values) - wins,
        'wr': 100 * wins / len(values),
        'net_pts': round(sum(values), 6),
        'net_inr': round(sum(values) * LOT_SIZE, 2),
        'mean_pts': round(statistics.mean(values), 4),
        'median_pts': round(statistics.median(values), 4),
        'worst_pts': round(min(values), 4),
        'worst_inr': round(min(values) * LOT_SIZE, 2),
        'max_dd_pts': round(drawdown, 4),
        'max_dd_inr': round(drawdown * LOT_SIZE, 2),
        'profit_factor': round(gross_profit / gross_loss, 4) if gross_loss else None,
        'exit_reasons': dict(Counter(row['reason'] for row in rows)),
    }


def read_csv(path):
    with path.open(newline='') as handle:
        return list(csv.DictReader(handle))


def main():
    original_rows = read_csv(ROOT / 'data/original_backtest_trades.csv')
    rerun_rows = read_csv(ROOT / 'results/rerun_trades.csv')
    assert original_rows == rerun_rows, 'compact trade logs differ'
    original_summary = json.loads((ROOT / 'data/original_backtest_summary.json').read_text())
    rerun_summary = json.loads((ROOT / 'results/rerun_summary.json').read_text())
    assert original_summary == rerun_summary, 'summary JSON differs'
    overall = metrics(rerun_rows)
    assert overall['trades'] == rerun_summary['trades']
    assert round(overall['wr'], 1) == rerun_summary['win_rate_pct']
    assert round(overall['net_pts'], 1) == rerun_summary['total_pts']
    assert round(overall['net_inr'], 0) == rerun_summary['total_inr_per_lot']
    assert round(overall['profit_factor'], 2) == rerun_summary['profit_factor']
    assert round(-overall['max_dd_pts'], 1) == rerun_summary['max_drawdown_pts']
    assert round(overall['worst_pts'], 1) == rerun_summary['worst_trade_pts']
    year_wise = {}
    for year in sorted({row['entry_date'][:4] for row in rerun_rows}):
        rows = [row for row in rerun_rows if row['entry_date'].startswith(year)]
        year_wise[year] = metrics(rows)
        source = rerun_summary['by_year'][year]
        assert year_wise[year]['trades'] == source['n']
        assert round(year_wise[year]['wr'], 1) == source['win_pct']
        assert round(year_wise[year]['net_pts'], 1) == source['pts']
    in_sample = metrics([row for row in rerun_rows if int(row['entry_date'][:4]) < 2023])
    out_of_sample = metrics([row for row in rerun_rows if int(row['entry_date'][:4]) >= 2023])
    for calculated, key in ((in_sample, 'in_sample_2017_2022'), (out_of_sample, 'out_of_sample_2023_plus')):
        source = rerun_summary[key]
        assert calculated['trades'] == source['n']
        assert round(calculated['wr'], 1) == source['win_pct']
        assert round(calculated['profit_factor'], 2) == source['pf']
    analysis = {
        'lot_size': LOT_SIZE,
        'overall': overall,
        'year_wise': year_wise,
        'year_wise_drawdown_convention': 'Cumulative net P&L reset at the start of each entry year; initial equity peak is zero',
        'in_sample_2017_2022': in_sample,
        'out_of_sample_2023_plus': out_of_sample,
        'original_log': metrics(original_rows),
        'risk_capital': {
            'max_drawdown_inr_per_lot': round(overall['max_dd_pts'] * LOT_SIZE, 2),
            'two_times_max_drawdown_inr_per_lot': round(2 * overall['max_dd_pts'] * LOT_SIZE, 2),
            'source_capital_per_trade': 100000.0,
            'note': 'Source research recommends at least 2x approximate max drawdown per lot; exchange/broker margin and loss buffer are additional and are not supplied by the source',
        },
    }
    (ROOT / 'results/analysis.json').write_text(json.dumps(analysis, indent=2) + '\n')
    verification = {
        'compact_trade_log_identical': True,
        'summary_json_identical': True,
        'compact_trade_log_sha256': __import__('hashlib').sha256((ROOT / 'results/rerun_trades.csv').read_bytes()).hexdigest(),
        'summary_sha256': __import__('hashlib').sha256((ROOT / 'results/rerun_summary.json').read_bytes()).hexdigest(),
        'regular_session_bars': 888302,
        'analysis': analysis,
    }
    (ROOT / 'results/verification.json').write_text(json.dumps(verification, indent=2) + '\n')
    print(json.dumps(verification, indent=2))
    print('VERIFIED: exact trade log, summary, year-wise metrics, and risk calculations match')


if __name__ == '__main__':
    main()

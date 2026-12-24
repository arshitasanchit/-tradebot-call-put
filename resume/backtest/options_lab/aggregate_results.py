import csv
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

RESULTS_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'results'
spec = importlib.util.spec_from_file_location('exact', Path(__file__).with_name('exact_backtest.py'))
exact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exact)

sources = []
for year in [2017, 2018, 2019]:
    sources.append(('zenodo', RESULTS_DIR / f'options_lab_zenodo_{year}.json'))
for year in range(2020, 2025):
    sources.append(('kaggle', RESULTS_DIR / f'options_lab_exact_{year}.json'))
sources.append(('recent', RESULTS_DIR / 'options_lab_recent_2025_2026.json'))

all_trades = []
yearly = {}
for source, path in sources:
    data = json.loads(path.read_text())
    trades = data['trades']
    if source == 'recent':
        skipped = data['skipped']
    else:
        skipped = {day: {'skipped': reason} for day, reason in data['skipped']}
    for trade in trades:
        trade = dict(trade)
        trade['source'] = source
        all_trades.append(trade)
    for year in sorted({trade['date'][:4] for trade in trades} | {day[:4] for day in skipped}):
        year_trades = [trade for trade in trades if trade['date'].startswith(year)]
        year_skipped = {day: value for day, value in skipped.items() if day.startswith(year)}
        usable_skipped = {
            day: value for day, value in year_skipped.items()
            if value['skipped'] != 'no_matching_expiry_contract'
        }
        bucket = yearly.setdefault(year, {
            'trades': [], 'skipped': {}, 'sources': Counter(), 'usable_sessions': 0,
        })
        bucket['trades'].extend(year_trades)
        bucket['skipped'].update(year_skipped)
        bucket['usable_sessions'] += len(year_trades) + len(usable_skipped)
        bucket['sources'][source] += len(year_trades) + len(usable_skipped)

calendar = Counter()
with (Path(__file__).resolve().parent / 'data' / 'exp436_expiry_days_NIFTY.csv').open(newline='') as handle:
    for row in csv.DictReader(handle):
        if row['date'] >= '2017-01-01':
            calendar[row['date'][:4]] += 1

output = {'all_trades': all_trades, 'yearly': {}}
for year in sorted(yearly):
    bucket = yearly[year]
    trades = bucket['trades']
    output['yearly'][year] = {
        'trades': trades,
        'skipped': bucket['skipped'],
        'index_points_metrics': exact.metrics(trades, 'gross_unit'),
        'rupee_metrics': exact.metrics([trade for trade in trades if trade['net_pnl'] is not None], 'net_pnl'),
        'calendar_expiry_days': calendar[year],
        'usable_sessions': bucket['usable_sessions'],
        'source_counts': dict(bucket['sources']),
    }

output['aggregate'] = {
    'index_points_2017_2026': exact.metrics(all_trades, 'gross_unit'),
    'rupee_2020_2026': exact.metrics([trade for trade in all_trades if trade['net_pnl'] is not None], 'net_pnl'),
    'total_trades': len(all_trades),
    'rupee_trades': len([trade for trade in all_trades if trade['net_pnl'] is not None]),
}
output['coverage_notes'] = {
    '2017-2019': 'Zenodo provides monthly expiry contracts only; weekly 2019 sessions are not present. Rupee metrics unavailable because Zenodo has no OI lot field.',
    '2020-2024': 'Kaggle full-chain 1-min data; OI lot inference and dated lot fallback.',
    '2025-2026': 'HF parquet + Dhan rolling/alt/live union; 93 usable sessions selected, 86 trades, 7 skipped for missing expiry-day rows; 10 calendar expiry days have no source.',
}
sorted_trades = sorted(all_trades, key=lambda trade: trade['date'])
holdout_trades = sorted_trades[-30:]
train_trades = sorted_trades[:-30]
rupee_trades = [trade for trade in sorted_trades if trade['net_pnl'] is not None]
rupee_holdout = rupee_trades[-30:]
rupee_train = rupee_trades[:-30]
output['holdout'] = {
    'index_points': {
        'train': exact.metrics(train_trades, 'gross_unit'),
        'holdout_last_30': exact.metrics(holdout_trades, 'gross_unit'),
        'holdout_start': holdout_trades[0]['date'],
        'holdout_end': holdout_trades[-1]['date'],
    },
    'rupee': {
        'train': exact.metrics(rupee_train, 'net_pnl'),
        'holdout_last_30': exact.metrics(rupee_holdout, 'net_pnl'),
        'holdout_start': rupee_holdout[0]['date'],
        'holdout_end': rupee_holdout[-1]['date'],
    },
}
(RESULTS_DIR / 'options_lab_full_results.json').write_text(json.dumps(output, indent=2))
print(json.dumps(output['aggregate'], indent=2))
for year, value in output['yearly'].items():
    print(year, 'calendar', value['calendar_expiry_days'], 'usable', value['usable_sessions'], 'trades', len(value['trades']), 'index', value['index_points_metrics'], 'rupee', value['rupee_metrics'])

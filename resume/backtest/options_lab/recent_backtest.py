import gzip
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow.dataset as ds
import pyarrow.parquet as pq

spec = importlib.util.spec_from_file_location('exact', '/tmp/options_lab_exact_backtest.py')
exact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exact)

IST = timezone(timedelta(hours=5, minutes=30))
HF_DIR = Path('/tmp/hf_nifty_2025_2026')
DHAN_DIR = Path('/tmp/dhan_expiry')
OUT_DIR = Path('/tmp')


def dedup(rows):
    result = {}
    for row in rows:
        result[(row['ts'], row['strike'], row['right'])] = row
    return list(result.values())


def read_hf(path, day):
    dataset = ds.dataset(path, format='parquet')
    scanner = dataset.scanner(
        columns=['timestamp', 'close', 'volume', 'open_interest', 'strike', 'option_type', 'trading_day'],
        filter=ds.field('trading_day') == day,
        batch_size=1024,
    )
    rows = []
    for batch in scanner.to_batches():
        for record in batch.to_pylist():
            timestamp = record['timestamp']
            rows.append({
                'ts': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'time': timestamp.strftime('%H:%M:%S'),
                'strike': float(record['strike']),
                'right': record['option_type'],
                'close': float(record['close']),
                'oi': float(record['open_interest']) if record['open_interest'] is not None else None,
                'volume': float(record['volume']) if record['volume'] is not None else None,
            })
    return dedup(rows)


def read_dhan_series(path, day):
    with gzip.GzipFile(path, 'rb') as handle:
        data = json.load(handle)
    rows = []
    for key, value in data.get('series', {}).items():
        right = 'CE' if key.endswith('_CALL') else 'PE'
        timestamps = value.get('timestamp', [])
        strikes = value.get('strike', [])
        closes = value.get('close', [])
        ois = value.get('oi', [])
        volumes = value.get('volume', [])
        for index, epoch in enumerate(timestamps):
            timestamp = datetime.fromtimestamp(epoch, IST)
            if timestamp.strftime('%Y-%m-%d') != day:
                continue
            if index >= len(strikes) or index >= len(closes):
                continue
            rows.append({
                'ts': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'time': timestamp.strftime('%H:%M:%S'),
                'strike': float(strikes[index]),
                'right': right,
                'close': float(closes[index]),
                'oi': float(ois[index]) if index < len(ois) and ois[index] is not None else None,
                'volume': float(volumes[index]) if index < len(volumes) and volumes[index] is not None else None,
            })
    return dedup(rows)


def read_live(path, day):
    with gzip.GzipFile(path, 'rb') as handle:
        data = json.load(handle)
    rows = []
    for contract in data.get('contracts', {}).values():
        right = contract.get('type')
        strike = contract.get('strike')
        values = contract.get('data', {})
        timestamps = values.get('timestamp', [])
        closes = values.get('close', [])
        ois = values.get('open_interest', [])
        volumes = values.get('volume', [])
        for index, epoch in enumerate(timestamps):
            timestamp = datetime.fromtimestamp(epoch, IST)
            if timestamp.strftime('%Y-%m-%d') != day:
                continue
            if index >= len(closes):
                continue
            rows.append({
                'ts': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'time': timestamp.strftime('%H:%M:%S'),
                'strike': float(strike),
                'right': right,
                'close': float(closes[index]),
                'oi': float(ois[index]) if index < len(ois) and ois[index] is not None else None,
                'volume': float(volumes[index]) if index < len(volumes) and volumes[index] is not None else None,
            })
    return dedup(rows)


def main():
    sources = {}
    for path in HF_DIR.glob('*.parquet'):
        sources[path.stem] = ('hf', path)
    for path in DHAN_DIR.glob('live_*.json.gz'):
        day = path.name.split('_', 1)[1].split('.')[0]
        if day not in sources or sources[day][0] == 'main':
            sources[day] = ('live', path)
        elif sources[day][0] not in ('hf', 'live'):
            sources[day] = ('live', path)
    for path in DHAN_DIR.glob('alt_*.json.gz'):
        day = path.name.split('_', 1)[1].split('.')[0]
        if day not in sources or sources[day][0] == 'main':
            sources[day] = ('alt', path)
    for path in DHAN_DIR.glob('main_*.json.gz'):
        day = path.name.split('_', 1)[1].split('.')[0]
        sources.setdefault(day, ('main', path))

    priority = {'hf': 0, 'live': 1, 'alt': 2, 'main': 3}
    chosen = {}
    for day, (source, path) in sources.items():
        if day not in chosen or priority[source] < priority[chosen[day][0]]:
            chosen[day] = (source, path)

    output = {'sessions': {}, 'source_counts': Counter(), 'lot_counts': Counter()}
    for day in sorted(chosen):
        source, path = chosen[day]
        if source == 'hf':
            rows = read_hf(path, day)
        elif source == 'live':
            rows = read_live(path, day)
        else:
            rows = read_dhan_series(path, day)
        result, reason = exact.run_session(rows, day)
        if result is None:
            output['sessions'][day] = {'source': source, 'skipped': reason, 'rows': len(rows)}
            continue
        result['source'] = source
        output['sessions'][day] = result
        output['source_counts'][source] += 1
        output['lot_counts'][result['lot']] += 1

    trades = [session for session in output['sessions'].values() if 'net_pnl' in session]
    skipped = {day: value for day, value in output['sessions'].items() if 'skipped' in value}
    output['trades'] = trades
    output['skipped'] = skipped
    output['index_points_metrics'] = exact.metrics(trades, 'gross_unit')
    output['rupee_metrics'] = exact.metrics([trade for trade in trades if trade['net_pnl'] is not None], 'net_pnl')
    output['source_counts'] = dict(output['source_counts'])
    output['lot_counts'] = dict(output['lot_counts'])
    for year in ['2025', '2026']:
        year_trades = [trade for trade in trades if trade['date'].startswith(year)]
        year_skipped = {day: value for day, value in skipped.items() if day.startswith(year)}
        output[f'year_{year}'] = {
            'trades': year_trades,
            'skipped': year_skipped,
            'index_points_metrics': exact.metrics(year_trades, 'gross_unit'),
            'rupee_metrics': exact.metrics([trade for trade in year_trades if trade['net_pnl'] is not None], 'net_pnl'),
        }
    path = OUT_DIR / 'options_lab_recent_2025_2026.json'
    path.write_text(json.dumps(output, indent=2))
    print('sessions', len(chosen), 'trades', len(trades), 'skipped', len(skipped))
    print('sources', output['source_counts'])
    print('lots', output['lot_counts'])
    print('index', output['index_points_metrics'])
    print('rupee', output['rupee_metrics'])
    for year in ['2025', '2026']:
        print(year, 'index', output[f'year_{year}']['index_points_metrics'])
        print(year, 'rupee', output[f'year_{year}']['rupee_metrics'])
    print('skipped detail', skipped)


if __name__ == '__main__':
    main()

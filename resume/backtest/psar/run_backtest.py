#!/usr/bin/env python3
"""Run the unchanged PSAR source with restored public F1/spot CSV inputs.

Raw files are not downloaded or committed by this script. The input manifest
contains the expected SHA256 for every restored file. The primary variant uses
an inferred legacy +1-minute timestamp alignment through 2022-11-30; pass
--shift-cutoff '' for the raw no-shift sensitivity.
"""
import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'source'


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def install_lake_stubs():
    package = types.ModuleType('nsefo_lake')
    package.__path__ = []
    config = types.ModuleType('nsefo_lake.config')
    config.fii_file = lambda: (_ for _ in ()).throw(FileNotFoundError('FII data is not used by PSAR'))
    bars = types.ModuleType('nsefo_lake.bars')
    bars.load_bars = lambda *args, **kwargs: (_ for _ in ()).throw(FileNotFoundError('local bars are supplied by the adapter'))
    options = types.ModuleType('nsefo_lake.options')
    options.load_day = lambda *args, **kwargs: (_ for _ in ()).throw(FileNotFoundError('options are not used by PSAR'))
    options.listed_expiries = lambda *args, **kwargs: (_ for _ in ()).throw(FileNotFoundError('roll manifest is supplied by the adapter'))
    package.config = config
    package.bars = bars
    package.options = options
    sys.modules.update({
        'nsefo_lake': package,
        'nsefo_lake.config': config,
        'nsefo_lake.bars': bars,
        'nsefo_lake.options': options,
    })


def read_f1(root, records, start, end):
    frames = []
    for record in records:
        path = root / record['path']
        if not path.is_file():
            raise FileNotFoundError(f'Missing restored F1 file: {path}')
        if path.stat().st_size != record['bytes'] or sha256(path) != record['sha256']:
            raise RuntimeError(f'F1 hash/size mismatch: {path}')
        frame = pd.read_csv(path, usecols=['date', 'time', 'open', 'high', 'low', 'close', 'volume'])
        frame['timestamp'] = pd.to_datetime(frame['date'] + ' ' + frame['time'])
        frames.append(frame[['timestamp', 'open', 'high', 'low', 'close', 'volume']])
    if not frames:
        raise RuntimeError('No F1 input files')
    frame = pd.concat(frames, ignore_index=True)
    frame = frame[(frame.timestamp >= start) & (frame.timestamp <= end)]
    frame = frame.rename(columns={'open': 'Open', 'high': 'High', 'low': 'Low', 'close': 'Close', 'volume': 'Volume'})
    frame = frame.set_index('timestamp').sort_index()
    frame = frame[~frame.index.duplicated(keep='last')]
    return frame


def read_spot(root, records, start, end):
    frames = []
    for record in records:
        path = root / record['file']
        if not path.is_file():
            raise FileNotFoundError(f'Missing spot file: {path}')
        if path.stat().st_size != record['bytes'] or sha256(path) != record['sha256']:
            raise RuntimeError(f'Spot hash/size mismatch: {path}')
        frame = pd.read_csv(path, usecols=['Timestamp', 'Open', 'High', 'Low', 'Close'])
        frame['timestamp'] = pd.to_datetime(frame['Timestamp'])
        frames.append(frame[['timestamp', 'Open', 'High', 'Low', 'Close']])
    frame = pd.concat(frames, ignore_index=True)
    frame = frame[(frame.timestamp >= start) & (frame.timestamp <= end)]
    frame = frame.set_index('timestamp').sort_index()
    return frame[~frame.index.duplicated(keep='last')]


def shift_frame(frame, cutoff):
    if cutoff is None:
        return frame.copy()
    result = frame.copy()
    mask = result.index.date <= cutoff
    result.index = result.index + pd.to_timedelta(mask.astype(int), unit='min')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', default='2021-10-01')
    parser.add_argument('--end', default='2024-10-31')
    parser.add_argument('--f1-root', type=Path, default=Path('/tmp/strangle/kaggle_futures'))
    parser.add_argument('--spot-root', type=Path, default=Path('/tmp/candidate4/data'))
    parser.add_argument('--manifest', type=Path, default=HERE / 'data/input_manifest.json')
    parser.add_argument('--roll-manifest', type=Path, default=HERE / 'data/roll_calendar_manifest.json')
    parser.add_argument('--shift-cutoff', default='2022-11-30', help='ISO date; empty string disables the legacy shift')
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    start_date = dt.date.fromisoformat(args.start)
    end_date = dt.date.fromisoformat(args.end)
    load_start = pd.Timestamp(start_date) - pd.Timedelta(days=30)
    load_end = pd.Timestamp(end_date) + pd.Timedelta(days=1)
    manifest = json.loads(args.manifest.read_text())
    f1 = read_f1(args.f1_root, manifest['f1_files'], load_start, load_end)
    spot = read_spot(args.spot_root, manifest['spot_files'], load_start, load_end)
    cutoff = dt.date.fromisoformat(args.shift_cutoff) if args.shift_cutoff else None
    f1 = shift_frame(f1, cutoff)
    spot = shift_frame(spot, cutoff)
    roll_records = json.loads(args.roll_manifest.read_text())
    monthly = [(dt.date.fromisoformat(x['selected_expiry']), dt.date.fromisoformat(x['trade_date'])) for x in roll_records]

    install_lake_stubs()
    sys.path.insert(0, str(SOURCE))
    import fut_common as fc

    def local_load(symbol, start='2021-06-01', end=None):
        frame = f1 if symbol == 'NIFTY_F1' else spot if symbol == 'NIFTY' else None
        if frame is None:
            raise FileNotFoundError(symbol)
        if start is not None:
            frame = frame[frame.index.date >= dt.date.fromisoformat(start)]
        if end is not None:
            frame = frame[frame.index.date <= dt.date.fromisoformat(end)]
        return frame.copy()

    fc.load_cached = local_load
    fc.monthly_expiries = lambda: monthly
    spec = importlib.util.spec_from_file_location('psar_source_backtest', SOURCE / 'backtest.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    trades = module.run_period(module.Config(), start_date, end_date)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / f'psar_{args.start}_{args.end}.csv'
    trades.to_csv(output, index=False)
    rolls = sorted(fc.f1_roll_days())
    (args.output_dir / 'roll_days.json').write_text(json.dumps([str(x) for x in rolls], indent=2) + '\n')
    metadata = {
        'start': args.start,
        'end': args.end,
        'shift_cutoff': args.shift_cutoff or None,
        'f1_rows_loaded': len(f1),
        'spot_rows_loaded': len(spot),
        'f1_files_verified': len(manifest['f1_files']),
        'spot_files_verified': len(manifest['spot_files']),
        'roll_days': [str(x) for x in rolls],
        'trades': len(trades),
        'output': output.name,
        'source': 'unchanged source/backtest.py with local data adapter',
    }
    (args.output_dir / 'run_metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(metadata, indent=2))
    if len(trades):
        print('net_pnl', round(float(trades.net_pnl.sum()), 2), 'wr_pct', round(100 * float((trades.net_pnl > 0).mean()), 4))


if __name__ == '__main__':
    main()

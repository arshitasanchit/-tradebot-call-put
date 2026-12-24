#!/usr/bin/env python3
import argparse
import datetime as dt
import json
from pathlib import Path

import pandas as pd

from run_backtest import read_f1, read_spot


def regular(frame, start, end):
    return frame[(frame.index >= start) & (frame.index <= end) & (frame.index.time >= dt.time(9, 15)) & (frame.index.time < dt.time(15, 30))].copy()


def day_info(frame, days):
    output = []
    for day in days:
        rows = frame[frame.index.date == day]
        output.append({
            'date': day.isoformat(),
            'regular_bars': len(rows),
            'first': rows.index.min().isoformat() if len(rows) else None,
            'last': rows.index.max().isoformat() if len(rows) else None,
        })
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', default='2021-10-01')
    parser.add_argument('--end', default='2024-10-31')
    parser.add_argument('--f1-root', type=Path, default=Path('/tmp/strangle/kaggle_futures'))
    parser.add_argument('--spot-root', type=Path, default=Path('/tmp/candidate4/data'))
    parser.add_argument('--manifest', type=Path, default=Path(__file__).resolve().parent / 'data/input_manifest.json')
    parser.add_argument('--original-log', type=Path, default=Path(__file__).resolve().parent / 'data/original_trade_log.csv')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    start = pd.Timestamp(args.start)
    end = pd.Timestamp(args.end) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
    manifest = json.loads(args.manifest.read_text())
    f1 = regular(read_f1(args.f1_root, manifest['f1_files'], start, end), start, end)
    spot = regular(read_spot(args.spot_root, manifest['spot_files'], start, end), start, end)
    fdays = set(f1.index.date)
    sdays = set(spot.index.date)
    all_days = sorted(fdays | sdays)
    original_days = set()
    import csv
    with args.original_log.open(newline='') as handle:
        for row in csv.DictReader(handle):
            day = row['entry_time'][:10]
            if args.start <= day <= args.end:
                original_days.add(dt.date.fromisoformat(day))
    weekdays = []
    day = start.date()
    while day <= end.date():
        if day.weekday() < 5 and day not in all_days:
            weekdays.append(day.isoformat())
        day += dt.timedelta(days=1)
    result = {
        'window': {'start': str(start), 'end': str(end)},
        'f1': {
            'rows_regular': len(f1),
            'unique_timestamps': f1.index.nunique(),
            'days_with_bars': len(fdays),
            'min_timestamp': f1.index.min().isoformat(),
            'max_timestamp': f1.index.max().isoformat(),
            'partial_or_nonstandard_sessions': [x for x in day_info(f1, all_days) if x['regular_bars'] != 375],
        },
        'spot': {
            'rows_regular': len(spot),
            'unique_timestamps': spot.index.nunique(),
            'days_with_bars': len(sdays),
            'min_timestamp': spot.index.min().isoformat(),
            'max_timestamp': spot.index.max().isoformat(),
            'partial_or_nonstandard_sessions': [x for x in day_info(spot, all_days) if x['regular_bars'] != 375],
        },
        'f1_only_dates': [x.isoformat() for x in sorted(fdays - sdays)],
        'spot_only_dates': [x.isoformat() for x in sorted(sdays - fdays)],
        'weekdays_absent_from_both_sources_not_classified_as_holidays': weekdays,
        'original_trade_dates_absent_from_f1': [x.isoformat() for x in sorted(original_days) if x not in fdays],
        'notes': [
            'A standard regular session has 375 one-minute bars from 09:15 through 15:29.',
            'Partial sessions are retained as observed; no bars or prices were fabricated.',
            'Weekdays absent from both sources are listed without assuming whether each was an exchange holiday.',
            'The original lake and this Kaggle/spot vendor pair are not byte-identical; timestamp alignment is an explicit variant assumption.',
        ],
    }
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'f1_rows': len(f1), 'spot_rows': len(spot), 'partial_f1': len(result['f1']['partial_or_nonstandard_sessions']), 'partial_spot': len(result['spot']['partial_or_nonstandard_sessions'])}, indent=2))


if __name__ == '__main__':
    main()

import argparse
import csv
import datetime as dt
import json
import os
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input-dir', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--end', default='2026-11-06T15:29:59')
    args = parser.parse_args()
    end = dt.datetime.fromisoformat(args.end)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for path in sorted(args.input_dir.glob('NIFTY50_1min_*.csv')):
        destination = args.output_dir / path.name
        if path.name != 'NIFTY50_1min_2026-11.csv':
            if destination.exists() or destination.is_symlink():
                destination.unlink()
            try:
                destination.symlink_to(path)
            except OSError:
                shutil.copyfile(path, destination)
            continue
        with path.open(newline='') as source, destination.open('w', newline='') as target:
            reader = csv.DictReader(source)
            writer = csv.DictWriter(target, fieldnames=reader.fieldnames, lineterminator='\n')
            writer.writeheader()
            for row in reader:
                if dt.datetime.fromisoformat(row['Timestamp']) <= end:
                    writer.writerow(row)
    seen = set()
    regular = 0
    minimum = None
    maximum = None
    duplicates = 0
    for path in sorted(args.output_dir.glob('NIFTY50_1min_*.csv')):
        with path.open(newline='') as handle:
            for row in csv.DictReader(handle):
                timestamp = dt.datetime.fromisoformat(row['Timestamp'])
                if not (dt.datetime(2017, 4, 3) <= timestamp <= end):
                    continue
                if timestamp in seen:
                    duplicates += 1
                    continue
                seen.add(timestamp)
                minute = timestamp.hour * 60 + timestamp.minute
                if 555 <= minute <= 929:
                    regular += 1
                    minimum = timestamp if minimum is None or timestamp < minimum else minimum
                    maximum = timestamp if maximum is None or timestamp > maximum else maximum
    validation = {
        'regular_session_bars': regular,
        'start': minimum.isoformat() if minimum else None,
        'end': maximum.isoformat() if maximum else None,
        'duplicates_in_research_window': duplicates,
        'cutoff': end.isoformat(),
    }
    (args.output_dir / 'validation.json').write_text(json.dumps(validation, indent=2) + '\n')
    print(json.dumps(validation, indent=2))
    assert regular == 888302, validation
    assert duplicates == 0, validation


if __name__ == '__main__':
    main()

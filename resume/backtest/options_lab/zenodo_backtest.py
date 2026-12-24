import csv
import importlib.util
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

spec = importlib.util.spec_from_file_location('exact', '/tmp/options_lab_exact_backtest.py')
exact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exact)

YEAR = sys.argv[1]
EXPIRY_PATH = Path('/tmp/exp436_nifty.csv')
OUT = Path(f'/tmp/options_lab_zenodo_{YEAR}.json')
YEAR_ZIP = Path(f'/tmp/zenodo_years/NiftyOptions {YEAR}.zip')

expiry_dates = set()
with EXPIRY_PATH.open(newline='') as handle:
    for row in csv.DictReader(handle):
        if row['date'].startswith(YEAR):
            expiry_dates.add(row['date'])

rows_by_date = defaultdict(dict)
files_seen = 0
files_used = 0
rows_seen = 0


def parse_symbol(symbol):
    compact = symbol.replace(' ', '')
    match = re.match(r'^NIFTY(\d+(?:\.\d+)?)(CE|PE)$', compact)
    if match:
        return float(match.group(1)), match.group(2)
    match = re.match(r'^(CE|PE)(\d+(?:\.\d+)?)$', compact)
    if match:
        return float(match.group(2)), match.group(1)
    return None


def process_text(handle):
    global files_seen, files_used, rows_seen
    files_seen += 1
    parsed_rows = []
    for line in handle:
        parts = line.rstrip('\r\n').split(',')
        if len(parts) < 8:
            continue
        day = parts[1].replace('/', '-')
        parsed = parse_symbol(parts[0])
        if not parsed:
            continue
        strike, right = parsed
        try:
            close = float(parts[6])
            volume = float(parts[7])
        except ValueError:
            continue
        parsed_rows.append((day, parts[2], strike, right, close, volume))
    if not parsed_rows:
        return
    expiry = max(row[0] for row in parsed_rows)
    if expiry not in expiry_dates:
        return
    files_used += 1
    for day, time_value, strike, right, close, volume in parsed_rows:
        if day != expiry:
            continue
        rows_by_date[day][(f'{day} {time_value}', strike, right)] = {
            'ts': f'{day} {time_value}',
            'time': time_value,
            'strike': strike,
            'right': right,
            'close': close,
            'oi': None,
            'volume': volume,
        }
        rows_seen += 1


def process_zip(archive):
    for info in archive.infolist():
        if info.is_dir():
            continue
        name = info.filename
        if name.lower().endswith('.zip'):
            payload = archive.read(info)
            with zipfile.ZipFile(io.BytesIO(payload)) as nested:
                process_zip(nested)
            continue
        with archive.open(info) as raw:
            with io.TextIOWrapper(raw, encoding='utf-8', errors='replace') as handle:
                process_text(handle)


with zipfile.ZipFile(YEAR_ZIP) as archive:
    process_zip(archive)

trades = []
skipped = []
for day in sorted(rows_by_date):
    rows = list(rows_by_date[day].values())
    result, reason = exact.run_session(rows, day)
    if result is None:
        skipped.append((day, reason))
    else:
        trades.append(result)
for day in sorted(expiry_dates - set(rows_by_date)):
    skipped.append((day, 'no_matching_expiry_contract'))

output = {
    'year': YEAR,
    'source': 'Zenodo record 10899828 NIFTY options 1-min via old repo hf_all_1min_package',
    'strategy': 'options-lab expiry-put 0.75% OTM, 11:00 parity forward, nearest strike, 15:00-15:30 parity settlement; index points because Zenodo has no OI lot field; file last date used as contract expiry',
    'files_seen': files_seen,
    'files_used': files_used,
    'rows_kept': rows_seen,
    'trades': trades,
    'skipped': skipped,
    'index_points_metrics': exact.metrics(trades, 'gross_unit'),
    'rupee_metrics': {},
}
OUT.write_text(json.dumps(output, indent=2))
print(json.dumps({k: v for k, v in output.items() if k not in ('trades', 'skipped')}, indent=2))
print('skipped', len(skipped), skipped[:20])

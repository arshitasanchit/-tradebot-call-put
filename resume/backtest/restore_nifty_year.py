import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
from collections import Counter
from pathlib import Path

YEAR = sys.argv[1]
SCRIPT_DIR = Path(__file__).resolve().parent
REPO = os.environ.get('TRADEBOT_REPO', '/workspace/github__arshitasanchit__-tradebot-call-put')
MANIFEST_PATH = Path(os.environ.get('BACKTEST_MANIFEST', str(SCRIPT_DIR / 'data' / 'backtest_bank_manifest.json')))
EXPIRY_DAYS_PATH = Path(os.environ.get('NIFTY_EXPIRY_DAYS', str(SCRIPT_DIR / 'data' / 'nifty_expiry_days.csv')))
TMP_DIR = Path(os.environ.get('BACKTEST_TMP_DIR', '/tmp'))
with MANIFEST_PATH.open() as handle:
    manifest = json.load(handle)
with EXPIRY_DAYS_PATH.open() as handle:
    import csv
    dates = {row['date'] for row in csv.DictReader(handle) if row['date'].startswith(YEAR)}
selected = {'options': [], 'spot': []}
for part in manifest['parts']:
    for record in part['files']:
        path = record['path']
        patterns = [
            ('options', rf'nifty_data/nifty_options/{YEAR}/.*/nifty_options_(\d{{2}})_(\d{{2}})_(\d{{4}})\.csv\.gz$'),
            ('spot', rf'nifty_data/nifty_spot/{YEAR}/.*/nifty_spot(\d{{2}})_(\d{{2}})_(\d{{4}})\.csv\.gz$'),
        ]
        for kind, pattern in patterns:
            match = re.search(pattern, path)
            if not match:
                continue
            day, month, year = match.groups()
            date = f'{year}-{month}-{day}'
            if date in dates:
                selected[kind].append((part['file'], path, record['original'], record['bytes'], record['source_bytes'], record['source_sha256']))
for kind, records in selected.items():
    print(kind, 'files', len(records), 'parts', dict(Counter(record[0] for record in records)), 'compressed', sum(record[3] for record in records), 'raw', sum(record[4] for record in records))
parts = {part['file']: part for part in manifest['parts']}
out_root = Path(os.environ.get('NIFTY_EXPIRY_DIR', f'/tmp/nifty_expiry_{YEAR}'))
out_root.mkdir(exist_ok=True)
part_names = sorted({record[0] for records in selected.values() for record in records})
count = 0
for part_name in part_names:
    part_path = TMP_DIR / part_name
    tree = subprocess.check_output(['git', '-C', REPO, 'ls-tree', 'HEAD', '--', f'bot2/harness/data/back test bank/{part_name}'], text=True)
    blob = tree.split()[2]
    with part_path.open('wb') as handle:
        subprocess.run(['git', '-C', REPO, 'cat-file', 'blob', blob], stdout=handle, check=True)
    expected = parts[part_name]
    assert hashlib.sha256(part_path.read_bytes()).hexdigest() == expected['sha256']
    assert part_path.stat().st_size == expected['size']
    records = [record for kind in selected.values() for record in kind if record[0] == part_name]
    by_path = {record[1]: record for record in records}
    with tarfile.open(part_path, 'r:') as archive:
        for member in archive.getmembers():
            if member.name not in by_path:
                continue
            record = by_path[member.name]
            source = archive.extractfile(member)
            with gzip.GzipFile(fileobj=source, mode='rb') as compressed:
                payload = compressed.read()
            assert len(payload) == record[4]
            assert hashlib.sha256(payload).hexdigest() == record[5]
            (out_root / record[2].split('/')[-1]).write_bytes(payload)
            count += 1
    part_path.unlink()
print('verified_and_extracted', count, 'files to', out_root)

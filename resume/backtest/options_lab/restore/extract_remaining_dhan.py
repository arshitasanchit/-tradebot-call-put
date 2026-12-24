import hashlib
import json
import subprocess
import tarfile
from pathlib import Path

OLD = '/workspace/github__arshitasanchit__-tradebot-call-put'
OUT = Path('/tmp/dhan_expiry')
OUT.mkdir(exist_ok=True)
MAIN_NEEDED = {
    'part_017.tar': ['2026-06-23', '2026-08-18', '2026-09-01'],
    'part_018.tar': ['2026-09-15', '2026-09-29', '2026-10-06', '2026-10-13', '2026-10-19', '2026-10-27'],
}
ALT_NEEDED = ['2025-10-20', '2026-10-19']
LIVE_NEEDED = ['2026-11-17', '2026-11-23', '2026-12-01']
PART_BLOBS = {'part_018.tar': 'e095e0380440eb4ff9ae4ae17771f1d5a8392ab6'}

manifest = json.loads(Path('/tmp/backtest_bank_manifest.json').read_text())
part_info = {part['file']: part for part in manifest['parts']}


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


for part_name, blob in PART_BLOBS.items():
    part_path = Path('/tmp') / part_name
    if not part_path.exists():
        print('downloading', part_name, flush=True)
        with part_path.open('wb') as handle:
            subprocess.run(['git', '-C', OLD, 'cat-file', 'blob', blob], stdout=handle, check=True)
    assert sha256(part_path) == part_info[part_name]['sha256']

for part_name, days in MAIN_NEEDED.items():
    wanted = {f'dhan_rolling/rolling/NIFTY_{day}.json.gz': day for day in days}
    with tarfile.open(Path('/tmp') / part_name, 'r:') as archive:
        for member in archive.getmembers():
            if member.name not in wanted:
                continue
            day = wanted[member.name]
            record = next(record for record in part_info[part_name]['files'] if record['path'] == member.name)
            payload = archive.extractfile(member).read()
            assert len(payload) == record['bytes']
            assert hashlib.sha256(payload).hexdigest() == record['source_sha256']
            (OUT / f'main_{day}.json.gz').write_bytes(payload)
            print('main', day, len(payload), flush=True)

with tarfile.open('/tmp/dhan_rolling_alt_M1.tar', 'r:') as archive:
    for day in ALT_NEEDED:
        name = f'rolling_alt/NIFTY_M1_{day}.json.gz'
        payload = archive.extractfile(name).read()
        (OUT / f'alt_{day}.json.gz').write_bytes(payload)
        print('alt', day, len(payload), flush=True)

with tarfile.open('/tmp/dhan_live_expiry_contracts.tar', 'r:') as archive:
    for day in LIVE_NEEDED:
        name = f'live/NIFTY_{day}_{day}.json.gz'
        payload = archive.extractfile(name).read()
        (OUT / f'live_{day}.json.gz').write_bytes(payload)
        print('live', day, len(payload), flush=True)

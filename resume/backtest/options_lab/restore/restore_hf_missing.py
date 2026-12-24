import hashlib
import json
import subprocess
import tarfile
from pathlib import Path

OLD = '/workspace/github__arshitasanchit__-tradebot-call-put'
PART_BLOBS = {
    'part_010.tar': '160e7253a28bb31a8b589359a85bf11074662ae3',
    'part_011.tar': '6b80d06c31dfbd8cf1a14a8ff1b010e66bf231ef',
    'part_012.tar': '5af90392fa00bcf548d89afc433f4a15380f8614',
    'part_013.tar': 'e6e37d6d01f8376353b87e079ac17d680fbcdbf4',
}
MISSING = {
    '2025-01-09', '2025-01-23', '2025-02-06', '2025-02-20', '2025-03-06',
    '2025-03-20', '2025-04-03', '2025-04-09', '2025-04-17', '2025-05-15',
    '2025-05-29', '2025-06-12', '2025-06-26', '2025-07-10', '2025-12-02',
    '2025-12-30', '2026-01-27', '2026-02-10', '2026-02-24', '2026-03-02',
    '2026-03-10', '2026-03-24', '2026-03-30', '2026-04-07', '2026-04-13',
    '2026-04-21', '2026-05-05', '2026-05-19', '2026-06-02', '2026-07-14',
    '2026-07-28',
}
OUT = Path('/tmp/hf_nifty_missing')
OUT.mkdir(exist_ok=True)
manifest = json.loads(Path('/tmp/hf_manifest.json').read_text())
part_info = {part['file']: part for part in manifest['parts']}
needed = {}
for part_name, part in part_info.items():
    if part_name not in PART_BLOBS:
        continue
    for record in part['files']:
        path = record['path']
        if not path.startswith('options/NIFTY/'):
            continue
        day = Path(path).stem
        if day in MISSING:
            needed[path] = (part_name, record)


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
    expected = part_info[part_name]['sha256']
    actual = sha256(part_path)
    assert actual == expected, (part_name, actual, expected)
    print('verified', part_name, part_path.stat().st_size, flush=True)

extracted = []
for part_name in PART_BLOBS:
    part_path = Path('/tmp') / part_name
    with tarfile.open(part_path, 'r:') as archive:
        for member in archive.getmembers():
            if member.name not in needed:
                continue
            _, record = needed[member.name]
            source = archive.extractfile(member)
            payload = source.read()
            assert len(payload) == record['bytes']
            assert hashlib.sha256(payload).hexdigest() == record['sha256']
            day = Path(member.name).stem
            (OUT / f'{day}.parquet').write_bytes(payload)
            extracted.append(day)
            print('extracted', day, len(payload), flush=True)
print('total extracted', len(extracted))
print('remaining missing', sorted(MISSING - set(extracted)))

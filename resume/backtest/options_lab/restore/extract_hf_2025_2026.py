import hashlib
import json
import tarfile
from pathlib import Path

OUT = Path('/tmp/hf_nifty_2025_2026')
OUT.mkdir(exist_ok=True)
manifest = json.loads(Path('/tmp/hf_manifest.json').read_text())
part_names = ['part_010.tar', 'part_011.tar', 'part_012.tar', 'part_013.tar']
part_info = {part['file']: part for part in manifest['parts']}
needed = {}
for part_name in part_names:
    for record in part_info[part_name]['files']:
        path = record['path']
        if not path.startswith('options/NIFTY/'):
            continue
        day = Path(path).stem
        if '2025-01-01' <= day <= '2026-12-31':
            needed[path] = (part_name, record)

extracted = []
for part_name in part_names:
    with tarfile.open(Path('/tmp') / part_name, 'r:') as archive:
        for member in archive.getmembers():
            if member.name not in needed:
                continue
            _, record = needed[member.name]
            payload = archive.extractfile(member).read()
            assert len(payload) == record['bytes']
            assert hashlib.sha256(payload).hexdigest() == record['sha256']
            day = Path(member.name).stem
            (OUT / f'{day}.parquet').write_bytes(payload)
            extracted.append(day)
print('extracted', len(extracted))
print('range', min(extracted), max(extracted))

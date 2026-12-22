#!/usr/bin/env python3
import argparse
import hashlib
import json
import shutil
import tarfile
from pathlib import Path

MAX_PART = 90 * 1024 * 1024
MARGIN = 2 * 1024 * 1024
DATA_TOPS = {'index', 'options', 'mcx', 'stocks_options'}
TOP_ORDER = {'index': 0, 'options': 1, 'mcx': 2, 'stocks_options': 3}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--metadata', type=Path, required=True)
    parser.add_argument('--source-dir', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    source_dir = args.source_dir.resolve()
    output_dir = args.output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise RuntimeError(f'Output directory is not empty: {output_dir}')
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(args.metadata) as handle:
        metadata = json.load(handle)
    entries = [
        entry for entry in metadata['entries']
        if entry.get('type') == 'file' and entry['path'].split('/')[0] in DATA_TOPS
    ]
    entries.sort(key=lambda entry: (TOP_ORDER[entry['path'].split('/')[0]], entry['path']))
    if args.limit:
        entries = entries[:args.limit]
    parts = []
    current = None
    part_number = 0

    def close_part():
        nonlocal current, part_number
        if current is None:
            return
        handle, path, records = current
        handle.close()
        size = path.stat().st_size
        if size > MAX_PART:
            raise RuntimeError(f'Part too large: {path} {size}')
        parts.append({'file': path.name, 'size': size, 'sha256': sha256(path), 'files': records})
        print(f'PART {part_number:03d} bytes={size} files={len(records)}', flush=True)
        part_number += 1
        current = None

    def start_part():
        nonlocal current
        path = output_dir / f'part_{part_number:03d}.tar'
        current = (tarfile.open(path, 'w'), path, [])

    for entry_index, entry in enumerate(entries, 1):
        source = source_dir / entry['path']
        if not source.is_file() or source.stat().st_size != int(entry['size']):
            raise RuntimeError(f'Missing or size-mismatched source: {source}')
        if sha256(source) != (entry.get('lfs') or {}).get('oid'):
            raise RuntimeError(f'Source hash mismatch: {source}')
        size = source.stat().st_size
        if size > MAX_PART - MARGIN:
            raise RuntimeError(f'Single file too large for part: {source}')
        if current is None:
            start_part()
        handle, path, records = current
        projected = handle.offset + size + 4096
        if records and projected > MAX_PART - MARGIN:
            close_part()
            start_part()
            handle, path, records = current
        info = handle.gettarinfo(str(source), arcname=entry['path'])
        info.mtime = 0
        with open(source, 'rb') as source_handle:
            handle.addfile(info, source_handle)
        records.append({
            'path': entry['path'],
            'original': 'hf_all_1min/' + entry['path'],
            'bytes': size,
            'sha256': (entry.get('lfs') or {}).get('oid'),
        })
        if len(records) % 250 == 0:
            print(f'PACKED {len(records)} files in current part; total entries={entry_index}', flush=True)
    close_part()
    manifest = {
        'format': 'hf-all-1min-v1',
        'dataset': 'thetrademarkk/india-index-options-1m',
        'source_url': 'https://huggingface.co/datasets/thetrademarkk/india-index-options-1m',
        'license': 'cc-by-nc-4.0',
        'max_part_bytes': MAX_PART,
        'part_count': len(parts),
        'total_part_bytes': sum(part['size'] for part in parts),
        'file_count': len(entries),
        'source_raw_bytes': sum(int(entry['size']) for entry in entries),
        'parts': parts,
    }
    with open(output_dir / 'manifest.json', 'w') as handle:
        json.dump(manifest, handle, indent=2)
    shutil.copyfile(args.metadata, output_dir / 'hf_metadata.json')
    print(f'PACK_DONE parts={len(parts)} files={len(entries)} total_bytes={manifest["total_part_bytes"]} raw_bytes={manifest["source_raw_bytes"]}', flush=True)


if __name__ == '__main__':
    main()

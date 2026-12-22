#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import shutil
import tarfile
from pathlib import Path

MAX_PART = 90 * 1024 * 1024
MARGIN = 2 * 1024 * 1024


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def compress_csv(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    raw_hash = hashlib.sha256()
    raw_bytes = 0
    with open(source, 'rb') as source_handle, open(destination, 'wb') as raw_handle:
        with gzip.GzipFile(filename='', mode='wb', fileobj=raw_handle, compresslevel=6, mtime=0) as gzip_handle:
            while True:
                block = source_handle.read(1024 * 1024)
                if not block:
                    break
                raw_hash.update(block)
                raw_bytes += len(block)
                gzip_handle.write(block)
    return destination.stat().st_size, raw_bytes, raw_hash.hexdigest()


def file_hash(path):
    return sha256(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo-root', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--work-dir', required=True)
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    repo_root = Path(args.repo_root).resolve()
    kaggle = repo_root / 'bot2/harness/data/kaggle_2020_2024'
    dhan = repo_root / 'bot2/harness/data/dhan_rolling/rolling'
    outdir = Path(args.output_dir)
    workdir = Path(args.work_dir)
    if outdir.exists() and any(outdir.iterdir()):
        raise RuntimeError(f'Output directory is not empty: {outdir}')
    outdir.mkdir(parents=True, exist_ok=True)
    workdir.mkdir(parents=True, exist_ok=True)
    kaggle_files = sorted(kaggle.rglob('*.csv'))
    dhan_files = sorted(dhan.glob('*.json.gz'))
    if args.limit:
        kaggle_files = kaggle_files[:args.limit]
        dhan_files = dhan_files[:args.limit]
    parts = []
    current = None
    current_dataset = None
    part_number = 0
    compressed_total = 0
    raw_total = 0

    def close_part():
        nonlocal current, current_dataset, part_number
        if current is None:
            return
        handle, path, records, dataset = current
        handle.close()
        size = path.stat().st_size
        if size > MAX_PART:
            raise RuntimeError(f'Part too large: {path} {size}')
        parts.append({
            'file': path.name,
            'size': size,
            'sha256': sha256(path),
            'dataset': dataset,
            'files': records,
        })
        print(f'PART {part_number:03d} bytes={size} files={len(records)} dataset={dataset}', flush=True)
        part_number += 1
        current = None
        current_dataset = None

    def start_part(dataset):
        nonlocal current, current_dataset
        path = outdir / f'part_{part_number:03d}.tar'
        current = (tarfile.open(path, 'w'), path, [], dataset)
        current_dataset = dataset

    def add_file(source, arcname, original, dataset, mode, source_bytes, source_sha):
        nonlocal current, current_dataset, compressed_total, raw_total
        size = source.stat().st_size
        if size > MAX_PART - MARGIN:
            raise RuntimeError(f'Single file too large for part: {source} {size}')
        if current is not None and current_dataset != dataset:
            close_part()
        if current is None:
            start_part(dataset)
        handle, path, records, _ = current
        projected = handle.offset + size + 4096
        if records and projected > MAX_PART - MARGIN:
            close_part()
            start_part(dataset)
            handle, path, records, _ = current
        info = handle.gettarinfo(str(source), arcname=arcname)
        info.mtime = 0
        with open(source, 'rb') as source_handle:
            handle.addfile(info, source_handle)
        records.append({
            'path': arcname,
            'original': original,
            'mode': mode,
            'bytes': size,
            'source_bytes': source_bytes,
            'source_sha256': source_sha,
        })
        compressed_total += size
        raw_total += source_bytes

    for index, source in enumerate(kaggle_files, 1):
        relative = source.relative_to(kaggle)
        temporary = workdir / 'current.csv.gz'
        archived_size, source_bytes, source_sha = compress_csv(source, temporary)
        arcname = str(Path('kaggle_2020_2024') / relative).replace('\\', '/') + '.gz'
        original = str(Path('kaggle_2020_2024') / relative).replace('\\', '/')
        add_file(temporary, arcname, original, 'kaggle_2020_2024', 'csv_decompress', source_bytes, source_sha)
        temporary.unlink()
        if index % 100 == 0 or index == len(kaggle_files):
            print(f'KAGGLE {index}/{len(kaggle_files)} compressed_total={compressed_total} raw_total={raw_total}', flush=True)
    for source in dhan_files:
        relative = source.relative_to(dhan)
        arcname = str(Path('dhan_rolling/rolling') / relative).replace('\\', '/')
        add_file(source, arcname, arcname, 'dhan_rolling', 'gzip_keep', source.stat().st_size, file_hash(source))
    close_part()
    manifest = {
        'format': 'backtest-bank-v1',
        'max_part_bytes': MAX_PART,
        'part_count': len(parts),
        'total_part_bytes': sum(part['size'] for part in parts),
        'kaggle_csv_files': len(kaggle_files),
        'dhan_gzip_files': len(dhan_files),
        'source_raw_bytes': raw_total,
        'archived_file_bytes': compressed_total,
        'parts': parts,
    }
    with open(outdir / 'manifest.json', 'w') as handle:
        json.dump(manifest, handle, indent=2)
    print(f'PACK_DONE parts={len(parts)} total_bytes={manifest["total_part_bytes"]} raw_bytes={raw_total}', flush=True)


if __name__ == '__main__':
    main()

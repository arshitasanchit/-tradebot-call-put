#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import os
import shutil
import sys
import tarfile
import zlib
from pathlib import Path
from zipfile import ZipFile

PREFIXES = ('nifty_data/nifty_fut/', 'banknifty_data/banknifty_fut/')
EXPECTED_FILES = 2406
DEFAULT_MAX_PART_BYTES = 94371840


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_json(path, value):
    temporary = path.with_name(path.name + '.tmp')
    with temporary.open('w', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def write_jsonl(path, records):
    temporary = path.with_name(path.name + '.tmp')
    with temporary.open('w', encoding='utf-8') as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def load_latest_records(path):
    latest = {}
    if not path.exists():
        return latest
    with path.open(encoding='utf-8') as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise RuntimeError(f'Invalid JSONL at {path}:{line_number}: {error}') from error
            latest[record['source']] = record
    return latest


def stage_name(source):
    return hashlib.sha256(source.encode('utf-8')).hexdigest() + '.csv.gz'


def process_entry(archive, info, staging, record_handle, existing):
    source = info.filename
    stage = staging / (existing.get('stage') if existing and existing.get('status') == 'ok' and existing.get('stage') else stage_name(source))
    temporary = stage.with_name(stage.name + '.tmp')
    for attempt in (1, 2):
        try:
            stage.unlink(missing_ok=True)
            temporary.unlink(missing_ok=True)
            raw_hash = hashlib.sha256()
            raw_bytes = 0
            crc = 0
            with archive.open(info, 'r') as source_handle, temporary.open('wb') as raw_handle:
                with gzip.GzipFile(filename='', mode='wb', fileobj=raw_handle, mtime=0) as gzip_handle:
                    while True:
                        block = source_handle.read(1024 * 1024)
                        if not block:
                            break
                        raw_bytes += len(block)
                        raw_hash.update(block)
                        crc = zlib.crc32(block, crc)
                        gzip_handle.write(block)
            if raw_bytes != info.file_size:
                raise RuntimeError(f'Raw size mismatch: expected {info.file_size}, got {raw_bytes}')
            if (crc & 0xffffffff) != info.CRC:
                raise RuntimeError(f'CRC mismatch: expected {info.CRC:08x}, got {crc & 0xffffffff:08x}')
            os.replace(temporary, stage)
            record = {
                'status': 'ok',
                'attempt': attempt,
                'source': source,
                'archive': 'kaggle_2020_2024/' + source + '.gz',
                'original': 'kaggle_2020_2024/' + source,
                'stage': stage.name,
                'raw_bytes': raw_bytes,
                'raw_sha256': raw_hash.hexdigest(),
                'raw_crc32': f'{crc & 0xffffffff:08x}',
                'compressed_bytes': stage.stat().st_size,
                'compressed_sha256': sha256_file(stage),
                'source_zip_compressed_bytes': info.compress_size,
            }
            record_handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n')
            record_handle.flush()
            os.fsync(record_handle.fileno())
            return record
        except Exception as error:
            temporary.unlink(missing_ok=True)
            record_handle.write(json.dumps({'status': 'error', 'source': source, 'attempt': attempt, 'error': str(error)}, ensure_ascii=False, sort_keys=True) + '\n')
            record_handle.flush()
            if attempt == 2:
                raise RuntimeError(f'{source}: {error}') from error
    raise RuntimeError(f'{source}: retry failed')


def parts_valid(output_dir, summary, record_count):
    if summary.get('format') != 'kaggle-futures-1min-v1' or summary.get('file_count') != record_count:
        return False
    if len(summary.get('parts', [])) != summary.get('part_count'):
        return False
    for part in summary['parts']:
        path = output_dir / part['file']
        if not path.is_file() or path.stat().st_size != part['size']:
            return False
        if sha256_file(path) != part['sha256']:
            return False
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source-zip', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--max-part-bytes', type=int, default=DEFAULT_MAX_PART_BYTES)
    args = parser.parse_args()
    source_zip = args.source_zip.resolve()
    output_dir = args.output_dir.resolve() if args.output_dir else Path(__file__).resolve().parent
    output_dir.mkdir(parents=True, exist_ok=True)
    if not source_zip.is_file():
        raise RuntimeError(f'Missing source ZIP: {source_zip}')
    if args.max_part_bytes < 1024 * 1024:
        raise RuntimeError('max-part-bytes must be at least 1 MiB')

    source_hash = sha256_file(source_zip)
    jsonl_path = output_dir / 'files.jsonl'
    summary_path = output_dir / 'manifest.json'
    latest = load_latest_records(jsonl_path)
    if summary_path.exists():
        try:
            summary = json.loads(summary_path.read_text(encoding='utf-8'))
            if summary.get('source_zip_sha256') == source_hash and parts_valid(output_dir, summary, len(latest)):
                print(f'PACKAGE_ALREADY_VERIFIED files={len(latest)} parts={summary["part_count"]}', flush=True)
                return
        except (OSError, ValueError, KeyError, TypeError):
            pass

    staging = output_dir / '.staging'
    staging.mkdir(exist_ok=True)
    with ZipFile(source_zip) as archive, jsonl_path.open('a', encoding='utf-8') as record_handle:
        infos = sorted(
            [info for info in archive.infolist() if not info.is_dir() and info.filename.startswith(PREFIXES) and info.filename.endswith('.csv')],
            key=lambda info: info.filename,
        )
        if len(infos) != EXPECTED_FILES:
            raise RuntimeError(f'Expected {EXPECTED_FILES} futures CSVs, found {len(infos)}')
        source_zip_entries = len(archive.infolist())
        for index, info in enumerate(infos, 1):
            existing = latest.get(info.filename)
            stage = staging / (existing.get('stage') if existing and existing.get('status') == 'ok' and existing.get('stage') else stage_name(info.filename))
            if existing and existing.get('status') == 'ok' and stage.is_file():
                if stage.stat().st_size == existing.get('compressed_bytes') and sha256_file(stage) == existing.get('compressed_sha256'):
                    latest[info.filename] = existing
                    continue
            latest[info.filename] = process_entry(archive, info, staging, record_handle, existing)
            if index % 100 == 0 or index == len(infos):
                print(f'PROCESSED {index}/{len(infos)}', flush=True)

    records = [latest[info.filename] for info in infos]
    if any(record.get('status') != 'ok' for record in records):
        raise RuntimeError('Not all futures records are ok')

    groups = []
    current = []
    current_size = 0
    for record in records:
        estimated_size = record['compressed_bytes'] + 1024
        if current and current_size + estimated_size > args.max_part_bytes:
            groups.append(current)
            current = []
            current_size = 0
        current.append(record)
        current_size += estimated_size
    if current:
        groups.append(current)

    part_summaries = []
    for part_index, group in enumerate(groups):
        part_name = f'part_{part_index:03d}.tar'
        for record in group:
            record['part'] = part_name
        temporary = output_dir / (part_name + '.tmp')
        final = output_dir / part_name
        temporary.unlink(missing_ok=True)
        with tarfile.open(temporary, 'w') as tar:
            for record in group:
                stage = staging / record['stage']
                info = tar.gettarinfo(str(stage), arcname=record['archive'])
                info.mtime = 0
                info.uid = 0
                info.gid = 0
                info.uname = ''
                info.gname = ''
                with stage.open('rb') as handle:
                    tar.addfile(info, handle)
        os.replace(temporary, final)
        part_summaries.append({'file': part_name, 'size': final.stat().st_size, 'sha256': sha256_file(final), 'file_count': len(group)})
        print(f'PART {part_name} files={len(group)} bytes={final.stat().st_size}', flush=True)

    write_jsonl(jsonl_path, records)
    summary = {
        'format': 'kaggle-futures-1min-v1',
        'source_zip': source_zip.name,
        'source_zip_bytes': source_zip.stat().st_size,
        'source_zip_sha256': source_hash,
        'source_zip_entries': source_zip_entries,
        'file_count': len(records),
        'source_raw_bytes': sum(record['raw_bytes'] for record in records),
        'archived_file_bytes': sum(record['compressed_bytes'] for record in records),
        'part_count': len(part_summaries),
        'total_part_bytes': sum(part['size'] for part in part_summaries),
        'max_part_bytes': args.max_part_bytes,
        'parts': part_summaries,
    }
    write_json(summary_path, summary)
    shutil.rmtree(staging)
    print(f'PACKAGE_OK files={len(records)} parts={len(part_summaries)} raw_bytes={summary["source_raw_bytes"]} archived_bytes={summary["archived_file_bytes"]} part_bytes={summary["total_part_bytes"]}', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'PACKAGE_ERROR: {error}', file=sys.stderr)
        raise SystemExit(1)

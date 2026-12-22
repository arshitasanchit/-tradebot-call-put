#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import os
import tempfile
import zlib
from pathlib import Path, PurePosixPath
from tarfile import open as tar_open


def sha256_bytes(value):
    return hashlib.sha256(value).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def relative_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise RuntimeError(f'Unsafe archive path: {value}')
    return Path(*path.parts)


def main():
    script_path = Path(__file__).resolve()
    default_repo = script_path.parents[4] if len(script_path.parents) > 4 else Path.cwd()
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo-root', type=Path, default=default_repo)
    parser.add_argument('--output-root', type=Path)
    parser.add_argument('--overwrite', action='store_true')
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    folder = script_path.parent
    repo_root = args.repo_root.resolve()
    output_root = args.output_root.resolve() if args.output_root else repo_root / 'bot2/harness/data'
    with (folder / 'manifest.json').open(encoding='utf-8') as handle:
        summary = json.load(handle)
    if summary.get('format') != 'kaggle-futures-1min-v1':
        raise RuntimeError('Unsupported manifest format')
    with (folder / 'files.jsonl').open(encoding='utf-8') as handle:
        records = [json.loads(line) for line in handle if line.strip()]
    if len(records) != summary['file_count']:
        raise RuntimeError('Manifest file count mismatch')
    if len({record['original'] for record in records}) != len(records):
        raise RuntimeError('Duplicate original path in manifest')
    if sum(record['raw_bytes'] for record in records) != summary['source_raw_bytes']:
        raise RuntimeError('Raw byte total mismatch')
    if sum(record['compressed_bytes'] for record in records) != summary['archived_file_bytes']:
        raise RuntimeError('Archived byte total mismatch')
    if len(summary['parts']) != summary['part_count']:
        raise RuntimeError('Manifest part count mismatch')
    if sum(part['size'] for part in summary['parts']) != summary['total_part_bytes']:
        raise RuntimeError('Part byte total mismatch')

    by_part = {}
    for record in records:
        by_part.setdefault(record['part'], []).append(record)
    if set(by_part) != {part['file'] for part in summary['parts']}:
        raise RuntimeError('Part assignment mismatch')

    if not args.verify_only and not args.overwrite:
        existing = [record['original'] for record in records if (output_root / relative_path(record['original'])).exists()]
        if existing:
            raise RuntimeError(f'{len(existing)} destination files already exist; use --overwrite explicitly')

    verified_files = 0
    for part in summary['parts']:
        part_path = folder / relative_path(part['file'])
        if not part_path.is_file():
            raise RuntimeError(f'Missing part: {part_path}')
        if part_path.stat().st_size != part['size']:
            raise RuntimeError(f'Part size mismatch: {part_path}')
        if sha256_file(part_path) != part['sha256']:
            raise RuntimeError(f'Part hash mismatch: {part_path}')
        expected = {record['archive']: record for record in by_part[part['file']]}
        if len(expected) != part['file_count']:
            raise RuntimeError(f'Part file count mismatch: {part_path}')
        with tar_open(part_path, 'r:') as archive:
            members = archive.getmembers()
            names = [member.name for member in members]
            if len(names) != len(set(names)):
                raise RuntimeError(f'Duplicate archive member in {part_path}')
            if set(names) != set(expected):
                raise RuntimeError(f'Archive member mismatch in {part_path}')
            members_by_name = {member.name: member for member in members}
            for name, record in expected.items():
                member = members_by_name[name]
                if not member.isfile():
                    raise RuntimeError(f'Non-regular archive member: {name}')
                extracted = archive.extractfile(member)
                if extracted is None:
                    raise RuntimeError(f'Cannot read archive member: {name}')
                compressed = extracted.read()
                if len(compressed) != record['compressed_bytes'] or sha256_bytes(compressed) != record['compressed_sha256']:
                    raise RuntimeError(f'Compressed file mismatch: {name}')
                raw = gzip.decompress(compressed)
                if len(raw) != record['raw_bytes'] or sha256_bytes(raw) != record['raw_sha256']:
                    raise RuntimeError(f'Raw file mismatch: {name}')
                if (zlib.crc32(raw) & 0xffffffff) != int(record['raw_crc32'], 16):
                    raise RuntimeError(f'Raw CRC mismatch: {name}')
                if not args.verify_only:
                    destination = output_root / relative_path(record['original'])
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    descriptor, temporary_name = tempfile.mkstemp(prefix='.kaggle-futures-', dir=destination.parent)
                    try:
                        with os.fdopen(descriptor, 'wb') as handle:
                            handle.write(raw)
                            handle.flush()
                            os.fsync(handle.fileno())
                        os.replace(temporary_name, destination)
                    except Exception:
                        try:
                            os.close(descriptor)
                        except OSError:
                            pass
                        Path(temporary_name).unlink(missing_ok=True)
                        raise
                verified_files += 1
        print(f'VERIFIED {part["file"]} files={len(expected)}', flush=True)
    print(f'{"VERIFIED" if args.verify_only else "RESTORED"} files={verified_files} parts={len(summary["parts"])}', flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import json
import os
import tempfile
import tarfile
from pathlib import Path, PurePosixPath


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def relative_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise RuntimeError(f'Unsafe archive path: {value}')
    return Path(*path.parts)


def copy_to_file(source, destination, decompress=False):
    digest = hashlib.sha256()
    count = 0
    if decompress:
        source = gzip.GzipFile(fileobj=source, mode='rb')
    with source, open(destination, 'wb') as output:
        while True:
            block = source.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
            count += len(block)
            output.write(block)
    return count, digest.hexdigest()


def hash_stream(source, decompress=False):
    digest = hashlib.sha256()
    count = 0
    if decompress:
        source = gzip.GzipFile(fileobj=source, mode='rb')
    with source:
        while True:
            block = source.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
            count += len(block)
    return count, digest.hexdigest()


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
    with open(folder / 'manifest.json') as handle:
        manifest = json.load(handle)
    if manifest.get('format') != 'backtest-bank-v1':
        raise RuntimeError('Unsupported manifest format')
    if len(manifest['parts']) != manifest['part_count']:
        raise RuntimeError('Manifest part count mismatch')
    output_root = args.output_root or args.repo_root.resolve() / 'bot2/harness/data'
    records = [record for part in manifest['parts'] for record in part['files']]
    if len(records) != manifest['kaggle_csv_files'] + manifest['dhan_gzip_files']:
        raise RuntimeError('Manifest file count mismatch')
    if len({record['original'] for record in records}) != len(records):
        raise RuntimeError('Duplicate original path in manifest')
    if not args.verify_only and not args.overwrite:
        existing = [record['original'] for record in records if (output_root / relative_path(record['original'])).exists()]
        if existing:
            raise RuntimeError(f'{len(existing)} destination files already exist; use --overwrite explicitly')
    verified_parts = 0
    verified_files = 0
    for part in manifest['parts']:
        part_path = folder / relative_path(part['file'])
        if not part_path.is_file():
            raise RuntimeError(f'Missing part: {part_path}')
        if part_path.stat().st_size != part['size']:
            raise RuntimeError(f'Part size mismatch: {part_path}')
        if sha256(part_path) != part['sha256']:
            raise RuntimeError(f'Part hash mismatch: {part_path}')
        expected = {record['path']: record for record in part['files']}
        with tarfile.open(part_path, 'r:') as archive:
            members = archive.getmembers()
            names = [member.name for member in members]
            if len(names) != len(set(names)):
                raise RuntimeError(f'Duplicate archive member in {part_path}')
            if set(names) != set(expected):
                raise RuntimeError(f'Archive member mismatch in {part_path}')
            members_by_name = {member.name: member for member in members}
            for member in members:
                relative_path(member.name)
                if not member.isfile():
                    raise RuntimeError(f'Non-regular archive member: {member.name}')
            for name, record in expected.items():
                if record['mode'] not in {'csv_decompress', 'gzip_keep'}:
                    raise RuntimeError(f'Unknown restore mode: {record["mode"]}')
                source = archive.extractfile(members_by_name[name])
                if source is None:
                    raise RuntimeError(f'Cannot read archive member: {name}')
                try:
                    if args.verify_only:
                        count, digest = hash_stream(source, decompress=record['mode'] == 'csv_decompress')
                    else:
                        destination = output_root / relative_path(record['original'])
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        descriptor, temporary_name = tempfile.mkstemp(prefix='.backtest-bank-', dir=destination.parent)
                        os.close(descriptor)
                        temporary = Path(temporary_name)
                        try:
                            count, digest = copy_to_file(source, temporary, decompress=record['mode'] == 'csv_decompress')
                            if count != record['source_bytes'] or digest != record['source_sha256']:
                                raise RuntimeError(f'Restored file verification failed: {name}')
                            os.replace(temporary, destination)
                        finally:
                            if temporary.exists():
                                temporary.unlink()
                    if args.verify_only and (count != record['source_bytes'] or digest != record['source_sha256']):
                        raise RuntimeError(f'Archive file verification failed: {name}')
                finally:
                    source.close()
                verified_files += 1
        verified_parts += 1
        print(f'VERIFIED PART {verified_parts}/{manifest["part_count"]}: {part["file"]}', flush=True)
    print(f'VERIFY_OK parts={verified_parts} files={verified_files} output_root={output_root} verify_only={args.verify_only}', flush=True)


if __name__ == '__main__':
    main()

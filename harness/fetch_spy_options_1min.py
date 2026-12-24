#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def verified(path, record):
    return path.is_file() and path.stat().st_size == record['bytes'] and sha256(path) == record['sha256']


def download_verified(url, temporary, record):
    for attempt in range(2):
        command = ['curl', '-fsSL', '--retry', '3', '--retry-delay', '2']
        if attempt == 0 and temporary.exists():
            command += ['-C', '-']
        command += ['-o', str(temporary), url]
        subprocess.run(command, check=False)
        if temporary.exists() and verified(temporary, record):
            return
        temporary.unlink(missing_ok=True)
    raise RuntimeError(f'Download verification failed: {url}')


def main():
    script_path = Path(__file__).resolve()
    default_repo = script_path.parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo-root', type=Path, default=default_repo)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--destination', type=Path)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    manifest_path = args.manifest or repo_root / 'harness/data/spy_options_1min_source.json'
    destination = args.destination or Path('/tmp/data_hunt/spy_opt_1m')
    with manifest_path.open(encoding='utf-8') as handle:
        manifest = json.load(handle)
    if manifest.get('format') != 'spy-options-1min-local-restore-v1':
        raise RuntimeError('Unsupported manifest format')
    records = manifest['files']
    if not args.verify_only:
        destination.mkdir(parents=True, exist_ok=True)

    for index, record in enumerate(records, 1):
        final = destination / Path(record['path']).name
        temporary = final.with_name(final.name + '.tmp')
        if args.verify_only:
            if not verified(final, record):
                raise RuntimeError(f'Missing or mismatched file: {final}')
        else:
            if final.exists() and not verified(final, record):
                if not args.overwrite:
                    raise RuntimeError(f'Existing destination conflict: {final}')
            if not final.exists() or args.overwrite:
                if temporary.exists() and verified(temporary, record):
                    os.replace(temporary, final)
                else:
                    download_verified(record['url'], temporary, record)
                    os.replace(temporary, final)
                if not verified(final, record):
                    raise RuntimeError(f'Restored file verification failed: {final}')
        print(f'[{index}/{len(records)}] VERIFIED {final}', flush=True)

    action = 'VERIFY_OK' if args.verify_only else 'RESTORE_OK'
    print(f'{action} files={len(records)} bytes={sum(record["bytes"] for record in records)} destination={destination}', flush=True)


if __name__ == '__main__':
    main()

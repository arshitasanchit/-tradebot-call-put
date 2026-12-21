#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = 'thetrademarkk/india-index-options-1m'
DATA_TOPS = {'index', 'options', 'mcx', 'stocks_options'}
TOP_ORDER = {'index': 0, 'options': 1, 'mcx': 2, 'stocks_options': 3}
UA = {'User-Agent': 'Mozilla/5.0'}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def expected_hash(entry):
    lfs = entry.get('lfs') or {}
    value = lfs.get('oid') or entry.get('oid')
    if not value or len(value) != 64:
        raise RuntimeError(f'Missing SHA-256 metadata: {entry["path"]}')
    return value


def valid_file(path, entry):
    path = Path(path)
    if not path.is_file() or path.stat().st_size != int(entry['size']):
        return False
    return sha256(path) == expected_hash(entry)


def record(handle, status, entry, destination, error=None):
    item = {
        'path': entry['path'],
        'status': status,
        'bytes': int(entry['size']),
        'sha256': expected_hash(entry),
        'destination': str(destination),
    }
    if error:
        item['error'] = str(error)
    handle.write(json.dumps(item, sort_keys=True) + '\n')
    handle.flush()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo-root', type=Path, required=True)
    parser.add_argument('--metadata', type=Path, required=True)
    parser.add_argument('--work-dir', type=Path, required=True)
    parser.add_argument('--delay', type=float, default=0.35)
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--retries', type=int, default=3)
    args = parser.parse_args()
    repo_root = args.repo_root.resolve()
    work_dir = args.work_dir.resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    with open(args.metadata) as handle:
        metadata = json.load(handle)
    entries = [
        entry for entry in metadata['entries']
        if entry.get('type') == 'file' and entry['path'].split('/')[0] in DATA_TOPS
    ]
    entries.sort(key=lambda entry: (TOP_ORDER[entry['path'].split('/')[0]], entry['path']))
    if args.limit:
        entries = entries[:args.limit]
    log_path = work_dir / 'fetch.jsonl'
    counts = {}
    with open(log_path, 'a') as log:
        for index, entry in enumerate(entries, 1):
            destination = work_dir / entry['path']
            if valid_file(destination, entry):
                status = 'already_verified'
                record(log, status, entry, destination)
                counts[status] = counts.get(status, 0) + 1
                continue
            local = None
            if entry['path'].startswith('stocks_options/'):
                relative = entry['path'].split('/', 1)[1]
                candidate = repo_root / 'bot2/harness/data/hf_stocks_1min' / relative
                if valid_file(candidate, entry):
                    local = candidate
            if local is not None:
                destination.parent.mkdir(parents=True, exist_ok=True)
                temporary = destination.with_name(destination.name + '.tmp')
                try:
                    shutil.copyfile(local, temporary)
                    if not valid_file(temporary, entry):
                        raise RuntimeError('local copy hash mismatch')
                    os.replace(temporary, destination)
                    status = 'local_verified_copy'
                finally:
                    if temporary.exists():
                        temporary.unlink()
                record(log, status, entry, destination)
                counts[status] = counts.get(status, 0) + 1
                continue
            url = f'https://huggingface.co/datasets/{REPO}/resolve/main/' + urllib.parse.quote(entry['path'])
            destination.parent.mkdir(parents=True, exist_ok=True)
            temporary = destination.with_name(destination.name + '.tmp')
            status = 'error'
            error = None
            for attempt in range(args.retries):
                try:
                    if temporary.exists():
                        temporary.unlink()
                    request = urllib.request.Request(url, headers=UA)
                    with urllib.request.urlopen(request, timeout=180) as response, open(temporary, 'wb') as output:
                        shutil.copyfileobj(response, output, length=1024 * 1024)
                    if not valid_file(temporary, entry):
                        raise RuntimeError('downloaded size/hash mismatch')
                    os.replace(temporary, destination)
                    status = 'downloaded'
                    error = None
                    break
                except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, RuntimeError, OSError) as exc:
                    error = exc
                    if temporary.exists():
                        temporary.unlink()
                    if isinstance(exc, urllib.error.HTTPError) and exc.code == 404:
                        break
                    if attempt + 1 < args.retries:
                        time.sleep(60 if isinstance(exc, urllib.error.HTTPError) and exc.code == 429 else 5 * (attempt + 1))
            record(log, status, entry, destination, error)
            counts[status] = counts.get(status, 0) + 1
            if status == 'error':
                print(f'ERROR {entry["path"]}: {error}', flush=True)
            if index % 25 == 0 or index == len(entries):
                print(f'PROGRESS {index}/{len(entries)} counts={counts}', flush=True)
            time.sleep(args.delay)
    print(f'FETCH_DONE counts={counts} log={log_path}', flush=True)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
import argparse
import csv
import gzip
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def collect(repo_root, folder, prefix, reconstructed_from):
    counts = Counter()
    sources = {}
    for path in sorted((repo_root / folder).glob("*.csv.gz")):
        source_hash = sha256_file(path)
        relative = path.relative_to(repo_root).as_posix()
        with gzip.open(path, "rt", newline="", errors="ignore") as handle:
            for row in csv.DictReader(handle):
                date = row.get("date")
                if not date:
                    continue
                counts[date] += 1
                sources.setdefault(date, (relative, source_hash))
    records = []
    for date, count in counts.items():
        source, source_hash = sources[date]
        records.append({
            "key": f"{prefix}|{date}",
            "status": "ok",
            "n": count,
            "source": source,
            "source_sha256": source_hash,
            "reconstructed_from": reconstructed_from,
            "reconstructed": True,
        })
    return records


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parents[2])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    output = args.output or repo_root / "bot2/harness/data/exp468_manifest.jsonl"
    records = collect(repo_root, "bot2/harness/data/stocks_eod", "FO", "bot2/harness/data/stocks_eod")
    records += collect(repo_root, "bot2/harness/data/currency_eod", "CD", "bot2/harness/data/currency_eod")
    records.sort(key=lambda record: record["key"])
    keys = [record["key"] for record in records]
    if len(keys) != len(set(keys)):
        raise RuntimeError("Duplicate exp468 keys")

    if args.verify_only:
        print(f"REBUILD_OK records={len(records)} verify_only=True", flush=True)
        return

    output.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=".exp468-", dir=output.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, sort_keys=True) + "\n")
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"REBUILD_OK records={len(records)} output={output}", flush=True)


if __name__ == "__main__":
    main()

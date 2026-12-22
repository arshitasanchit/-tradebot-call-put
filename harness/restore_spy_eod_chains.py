#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path, PurePosixPath


def git_blob_sha(path):
    digest = hashlib.sha1()
    digest.update(f"blob {path.stat().st_size}\0".encode())
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise RuntimeError(f"Unsafe path: {value}")
    return Path(*path.parts)


def verify(path, record):
    if not path.is_file() or path.stat().st_size != record["bytes"]:
        raise RuntimeError(f"Missing or size-mismatched file: {path}")
    if git_blob_sha(path) != record["git_blob_sha"]:
        raise RuntimeError(f"Git blob SHA mismatch: {path}")


def copy_verified(source, destination, record):
    destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=".spy-eod-", dir=destination.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as output, source.open("rb") as input_handle:
            for block in iter(lambda: input_handle.read(1024 * 1024), b""):
                output.write(block)
        verify(temporary, record)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parents[1])
    parser.add_argument("--package", type=Path)
    parser.add_argument("--target", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    package = args.package or args.repo_root.resolve() / "harness/data/spy_eod_chains"
    target = args.target or Path("/tmp/data_hunt/spy_eod_chains")
    with (package / "download_manifest.jsonl").open(encoding="utf-8") as handle:
        records = [json.loads(line) for line in handle if line.strip()]
    if len(records) != 59:
        raise RuntimeError(f"Expected 59 manifest records, found {len(records)}")
    if len({record["path"] for record in records}) != len(records):
        raise RuntimeError("Duplicate paths in download manifest")

    for record in records:
        verify(package / safe_path(record["path"]), record)
    print(f"PACKAGE_VERIFIED files={len(records)} bytes={sum(record['bytes'] for record in records)}", flush=True)

    if args.verify_only:
        print(f"VERIFY_OK files={len(records)} verify_only=True", flush=True)
        return

    restored = 0
    for record in records:
        relative = safe_path(record["path"])
        source = package / relative
        destination = target / relative
        if destination.exists() and not args.overwrite:
            verify(destination, record)
        else:
            copy_verified(source, destination, record)
        restored += 1
        print(f"RESTORED {record['path']}", flush=True)
    print(f"RESTORE_OK files={restored} target={target}", flush=True)


if __name__ == "__main__":
    main()

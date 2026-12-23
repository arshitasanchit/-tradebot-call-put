#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import tarfile
import tempfile
from pathlib import Path, PurePosixPath


def safe_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise RuntimeError(f"Unsafe archive path: {value}")
    return Path(*path.parts)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def concatenate_parts(package, chunks, work_dir):
    parts = sorted(chunks["parts"], key=lambda part: part["offset"])
    if len(parts) != chunks["part_count"]:
        raise RuntimeError("Chunk part count mismatch")
    destination = work_dir / chunks["source_file"]
    source_digest = hashlib.sha256()
    offset = 0
    with destination.open("wb") as output:
        for part in parts:
            if part["offset"] != offset:
                raise RuntimeError(f"Non-contiguous chunk offset for {part['file']}")
            source = package / safe_path(part["file"])
            if not source.is_file() or source.stat().st_size != part["bytes"]:
                raise RuntimeError(f"Missing or size-mismatched chunk: {source}")
            digest = hashlib.sha256()
            count = 0
            with source.open("rb") as input_handle:
                for block in iter(lambda: input_handle.read(1024 * 1024), b""):
                    output.write(block)
                    digest.update(block)
                    source_digest.update(block)
                    count += len(block)
            if count != part["bytes"] or digest.hexdigest() != part["sha256"]:
                raise RuntimeError(f"Chunk hash mismatch: {source}")
            offset += count
    if offset != chunks["source_bytes"]:
        raise RuntimeError("Concatenated source size mismatch")
    if source_digest.hexdigest() != chunks["source_sha256"]:
        raise RuntimeError("Concatenated source SHA256 mismatch")
    return destination


def copy_member(source, destination):
    digest = hashlib.sha256()
    size = 0
    with source, destination.open("wb") as output:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            output.write(block)
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def hash_member(source):
    digest = hashlib.sha256()
    size = 0
    with source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
            size += len(block)
    return size, digest.hexdigest()


def restore_archive(archive_path, output_root, verify_only, overwrite):
    files = 0
    total_bytes = 0
    with tarfile.open(archive_path, "r:") as archive:
        members = archive.getmembers()
        names = [member.name for member in members]
        if len(names) != len(set(names)):
            raise RuntimeError("Duplicate tar member names")
        for member in members:
            relative = safe_path(member.name)
            if member.isdir():
                continue
            if not member.isfile():
                raise RuntimeError(f"Non-regular tar member rejected: {member.name}")
            destination = output_root / relative
            if verify_only:
                source = archive.extractfile(member)
                if source is None:
                    raise RuntimeError(f"Cannot read tar member: {member.name}")
                size, _ = hash_member(source)
                if size != member.size:
                    raise RuntimeError(f"Tar member size mismatch: {member.name}")
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                descriptor, temporary_name = tempfile.mkstemp(prefix=".dhan-chunks-", dir=destination.parent)
                os.close(descriptor)
                temporary = Path(temporary_name)
                try:
                    source = archive.extractfile(member)
                    if source is None:
                        raise RuntimeError(f"Cannot read tar member: {member.name}")
                    size, digest = copy_member(source, temporary)
                    if size != member.size:
                        raise RuntimeError(f"Tar member size mismatch: {member.name}")
                    if destination.exists() and not overwrite:
                        if destination.stat().st_size != size or file_sha256(destination) != digest:
                            raise RuntimeError(f"Existing destination conflict: {destination}")
                    else:
                        os.replace(temporary, destination)
                finally:
                    temporary.unlink(missing_ok=True)
            files += 1
            total_bytes += member.size
    return files, total_bytes


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parents[1])
    parser.add_argument("--package", type=Path)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--manifest", type=Path, action="append")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    package = args.package or repo_root / "bot2/harness/data/hf_all_1min_package"
    output_root = args.output_root or repo_root / "bot2/harness/data"
    manifests = args.manifest or [
        package / "dhan_rolling_alt_M1_chunks.json",
        package / "dhan_live_expiry_contracts_chunks.json",
    ]

    total_files = 0
    total_bytes = 0
    with tempfile.TemporaryDirectory(prefix="dhan-chunks-restore-") as temporary_directory:
        work_dir = Path(temporary_directory)
        for manifest_path in manifests:
            with manifest_path.open(encoding="utf-8") as handle:
                chunks = json.load(handle)
            if chunks.get("format") != "raw-tar-chunks-v1":
                raise RuntimeError(f"Unsupported tar chunks format: {manifest_path}")
            archive = concatenate_parts(package, chunks, work_dir)
            files, byte_count = restore_archive(archive, output_root, args.verify_only, args.overwrite)
            total_files += files
            total_bytes += byte_count
            action = "VERIFY_OK" if args.verify_only else "RESTORE_OK"
            print(
                f"{action} source={chunks['source_file']} files={files} bytes={byte_count}",
                flush=True,
            )
            archive.unlink(missing_ok=True)
    print(f"TOTAL files={total_files} bytes={total_bytes} verify_only={args.verify_only}", flush=True)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import tempfile
import zipfile
import zlib
from collections import defaultdict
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


def crc32_file(path):
    digest = 0
    size = 0
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest = zlib.crc32(block, digest)
            size += len(block)
    return size, digest & 0xFFFFFFFF


def copy_checked(source, destination, member):
    digest = 0
    size = 0
    with source, destination.open("wb") as output:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            output.write(block)
            digest = zlib.crc32(block, digest)
            size += len(block)
    if size != member.file_size or (digest & 0xFFFFFFFF) != member.CRC:
        raise RuntimeError(f"CRC/size mismatch while extracting {member.filename}")
    return size


def hash_checked(source, member):
    digest = 0
    size = 0
    with source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest = zlib.crc32(block, digest)
            size += len(block)
    if size != member.file_size or (digest & 0xFFFFFFFF) != member.CRC:
        raise RuntimeError(f"CRC/size mismatch while verifying {member.filename}")
    return size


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


def year_from_name(value):
    match = re.search(r"(20\d{2})", PurePosixPath(value).name)
    return match.group(1) if match else None


def extract_recursive(archive_source, destination_root, context, stats, work_dir, verify_only, overwrite, depth=0):
    with zipfile.ZipFile(archive_source) as archive:
        names = [member.filename for member in archive.infolist()]
        if len(names) != len(set(names)):
            raise RuntimeError("Duplicate ZIP member names")
        for member in archive.infolist():
            if member.is_dir():
                continue
            mode = member.external_attr >> 16
            if mode & 0o170000 == 0o120000:
                raise RuntimeError(f"Symlink archive member rejected: {member.filename}")
            relative = safe_path(member.filename)
            full_destination = destination_root / relative
            if member.filename.lower().endswith(".zip"):
                year = context or year_from_name(member.filename)
                if year:
                    stats[year]["archives"] += 1
                descriptor, temporary_name = tempfile.mkstemp(prefix=".zenodo-nested-", suffix=".zip", dir=work_dir)
                os.close(descriptor)
                temporary = Path(temporary_name)
                try:
                    with archive.open(member) as source:
                        copy_checked(source, temporary, member)
                    nested_destination = full_destination.with_suffix("")
                    extract_recursive(
                        temporary,
                        nested_destination,
                        year,
                        stats,
                        work_dir,
                        verify_only,
                        overwrite,
                        depth + 1,
                    )
                finally:
                    temporary.unlink(missing_ok=True)
                continue

            year = context or "unknown"
            stats[year]["files"] += 1
            stats[year]["bytes"] += member.file_size
            if verify_only:
                with archive.open(member) as source:
                    hash_checked(source, member)
                continue

            if full_destination.exists() and not overwrite:
                size, crc = crc32_file(full_destination)
                if size != member.file_size or crc != member.CRC:
                    raise RuntimeError(f"Existing destination conflict: {full_destination}")
                continue

            full_destination.parent.mkdir(parents=True, exist_ok=True)
            descriptor, temporary_name = tempfile.mkstemp(prefix=".zenodo-file-", dir=full_destination.parent)
            os.close(descriptor)
            temporary = Path(temporary_name)
            try:
                with archive.open(member) as source:
                    copy_checked(source, temporary, member)
                os.replace(temporary, full_destination)
            finally:
                temporary.unlink(missing_ok=True)


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parents[1])
    parser.add_argument("--package", type=Path)
    parser.add_argument("--chunks", type=Path)
    parser.add_argument("--extraction-manifest", type=Path)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    package = args.package or repo_root / "bot2/harness/data/hf_all_1min_package"
    chunks_path = args.chunks or package / "zenodo_2017_2020_chunks.json"
    extraction_path = args.extraction_manifest or package / "zenodo_2017_2020_extraction_manifest.jsonl"
    output_root = args.output_root or repo_root / "bot2/harness/data/zenodo_2017_2020"

    with chunks_path.open(encoding="utf-8") as handle:
        chunks = json.load(handle)
    if chunks.get("format") != "raw-zip-chunks-v1":
        raise RuntimeError("Unsupported Zenodo chunks format")
    with extraction_path.open(encoding="utf-8") as handle:
        expected = [json.loads(line) for line in handle if line.strip()]

    stats = defaultdict(lambda: {"files": 0, "bytes": 0, "archives": 0})
    with tempfile.TemporaryDirectory(prefix="zenodo-restore-") as temporary_directory:
        work_dir = Path(temporary_directory)
        archive = concatenate_parts(package, chunks, work_dir)
        extract_recursive(
            archive,
            output_root,
            None,
            stats,
            work_dir,
            args.verify_only,
            args.overwrite,
        )

    expected_files = sum(record["files"] for record in expected)
    expected_bytes = sum(record["bytes"] for record in expected)
    total_files = 0
    total_bytes = 0
    for record in expected:
        year = str(record["year"])
        observed = stats[year]
        if observed["files"] != record["files"] or observed["bytes"] != record["bytes"]:
            raise RuntimeError(
                f"Zenodo year {year} mismatch: observed {observed}, expected {record}"
            )
        total_files += observed["files"]
        total_bytes += observed["bytes"]
        print(
            f"YEAR_OK year={year} files={observed['files']} bytes={observed['bytes']} archives={observed['archives']}",
            flush=True,
        )
    if total_files != expected_files or total_bytes != expected_bytes:
        raise RuntimeError(
            f"Zenodo total mismatch: files={total_files}/{expected_files} bytes={total_bytes}/{expected_bytes}"
        )
    action = "VERIFY_OK" if args.verify_only else "RESTORE_OK"
    print(f"{action} files={total_files} bytes={total_bytes} output_root={output_root}", flush=True)


if __name__ == "__main__":
    main()

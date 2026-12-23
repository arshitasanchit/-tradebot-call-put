#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path, PurePosixPath

SOURCE_REPO = "anahatsingh-ui/options-dataset-hist"
SOURCE_COMMIT = "37f6c456fe1a4775c875673fb8ef907d5cd2fd66"
EXCLUDED = {".gitignore", "dataset_description.tex"}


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
        raise RuntimeError(f"Unsafe source path: {value}")
    return Path(*path.parts)


def load_inventory(inventory):
    if inventory:
        records = []
        with inventory.open(encoding="utf-8") as handle:
            for line in handle:
                path, size, sha = line.rstrip("\n").split("\t")
                if path not in EXCLUDED:
                    records.append({"path": path, "size": int(size), "sha": sha})
        return sorted(records, key=lambda record: record["path"])

    url = f"https://api.github.com/repos/{SOURCE_REPO}/git/trees/{SOURCE_COMMIT}?recursive=1"
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "tradebot-restore"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        tree = json.load(response)
    records = [
        {"path": item["path"], "size": item["size"], "sha": item["sha"]}
        for item in tree["tree"]
        if item.get("type") == "blob" and item["path"] not in EXCLUDED
    ]
    return sorted(records, key=lambda record: record["path"])


def source_url(path):
    quoted = urllib.parse.quote(path)
    return f"https://raw.githubusercontent.com/{SOURCE_REPO}/{SOURCE_COMMIT}/{quoted}"


def run_curl(url, destination, resume):
    command = ["curl", "-fsSL", "--retry", "3", "--retry-delay", "2"]
    if resume:
        command += ["-C", "-"]
    command += ["-o", str(destination), url]
    return subprocess.run(command).returncode


def download(url, temporary):
    resumed = temporary.exists()
    result = run_curl(url, temporary, resumed)
    if result == 0:
        return
    if resumed:
        temporary.unlink(missing_ok=True)
        if run_curl(url, temporary, False) == 0:
            return
    raise RuntimeError(f"Download failed: {url}")


def verify(path, record):
    if not path.is_file():
        raise RuntimeError(f"Missing file: {path}")
    if path.stat().st_size != record["size"]:
        raise RuntimeError(f"Size mismatch: {path}")
    if git_blob_sha(path) != record["sha"]:
        raise RuntimeError(f"Git blob SHA mismatch: {path}")


def download_verified(url, temporary, record):
    download(url, temporary)
    try:
        verify(temporary, record)
    except RuntimeError:
        temporary.unlink(missing_ok=True)
        download(url, temporary)
        verify(temporary, record)


def write_provenance(destination, records):
    source = f"""# US EOD options chains source

- Repository: https://github.com/{SOURCE_REPO}
- Commit: {SOURCE_COMMIT}
- License: MIT, Copyright (c) 2025 Philipp D. Dubach
- Contents: SPY/QQQ/IWM end-of-day options chains, 2008-2025 preservation mirror.
- Downloaded files: {len(records)}; 54 Parquet data files plus license/readme/decompression notes and dataset description PDF.
- Verification: every downloaded file matches the source Git tree size and Git blob SHA.
- `.gitignore` and `dataset_description.tex` from the source tree are intentionally excluded.
"""
    (destination / "SOURCE").write_text(source, encoding="utf-8")
    with (destination / "download_manifest.jsonl").open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps({
                "path": record["path"],
                "bytes": record["size"],
                "git_blob_sha": record["sha"],
                "source_repo": SOURCE_REPO,
                "source_commit": SOURCE_COMMIT,
                "source_url": source_url(record["path"]),
                "license": "MIT",
            }, sort_keys=True) + "\n")


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parents[1])
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--inventory", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    destination = args.destination or args.repo_root.resolve() / "harness/data/spy_eod_chains"
    destination.mkdir(parents=True, exist_ok=True)
    records = load_inventory(args.inventory)
    if len(records) != 59:
        raise RuntimeError(f"Expected 59 source files, found {len(records)}")

    verified = 0
    for index, record in enumerate(records, 1):
        relative = safe_path(record["path"])
        final = destination / relative
        temporary = final.with_name(final.name + ".tmp")
        final.parent.mkdir(parents=True, exist_ok=True)

        if args.verify_only:
            verify(final, record)
        else:
            if final.exists():
                try:
                    verify(final, record)
                except RuntimeError:
                    if not args.overwrite:
                        raise
            if not final.exists() or args.overwrite:
                if temporary.exists():
                    try:
                        verify(temporary, record)
                        os.replace(temporary, final)
                    except RuntimeError:
                        pass
                if temporary.exists() or not final.exists() or args.overwrite:
                    download_verified(source_url(record["path"]), temporary, record)
                    os.replace(temporary, final)
                verify(final, record)

        verified += 1
        print(f"[{index}/{len(records)}] VERIFIED {record['path']}", flush=True)

    if not args.verify_only:
        write_provenance(destination, records)
    print(f"COMPLETE files={verified} destination={destination} verify_only={args.verify_only}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr, flush=True)
        raise

#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


def upsert(items, item, key="id"):
    items[:] = [existing for existing in items if existing.get(key) != item[key]]
    items.append(item)


def main():
    script_path = Path(__file__).resolve()
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=script_path.parent)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()

    repo_root = args.repo_root.resolve()
    manifest_path = args.manifest or repo_root / "bot2/harness/data/backtest_all/manifest.json"
    with manifest_path.open(encoding="utf-8") as handle:
        manifest = json.load(handle)

    datasets = {item["id"]: item for item in manifest["datasets"]}
    datasets["zenodo_2017_2020"].update({
        "status": "packaged",
        "files": 5682,
        "parts": 5,
        "part_bytes": 311874449,
        "source_raw_bytes": 1727483939,
        "restore": "harness/restore_zenodo.py",
        "note": "Raw ZIP chunks are packaged in hf_all_1min_package; recursive extraction is local-only and not committed.",
    })
    upsert(manifest["datasets"], {
        "id": "dhan_rolling_alt_M1",
        "category": "Dhan alternate rolling M1 options archive",
        "coverage": "Alternate Dhan archive; early SENSEX gap remains",
        "status": "packaged",
        "path": "bot2/harness/data/hf_all_1min_package",
        "parts": 2,
        "part_bytes": 118494208,
        "restore": "harness/restore_tar_chunks.py",
    })
    upsert(manifest["datasets"], {
        "id": "dhan_live_expiry_contracts",
        "category": "Dhan live expiry contracts archive",
        "coverage": "Live expiry contract reference data",
        "status": "packaged",
        "path": "bot2/harness/data/hf_all_1min_package",
        "parts": 2,
        "part_bytes": 92492288,
        "restore": "harness/restore_tar_chunks.py",
    })
    upsert(manifest["datasets"], {
        "id": "us_eod_chains",
        "category": "SPY/QQQ/IWM end-of-day options chains",
        "coverage": "2008-2025",
        "status": "packaged",
        "path": "harness/data/spy_eod_chains",
        "files": 54,
        "source_files": 59,
        "parquet_bytes": 1681389588,
        "source_bytes": 1682763036,
        "license": "MIT",
        "source_commit": "37f6c456fe1a4775c875673fb8ef907d5cd2fd66",
        "restore": "harness/restore_spy_eod_chains.py",
    })
    upsert(manifest["datasets"], {
        "id": "exp468_manifest",
        "category": "Data-derived exp468 resume ledger",
        "coverage": "FO 2015-2026 and CD 2024-07-2026 dates present in committed EOD CSVs",
        "status": "reconstructed",
        "path": "bot2/harness/data/exp468_manifest.jsonl",
        "records": 3518,
        "restore": "bot2/harness/rebuild_exp468_manifest.py",
        "note": "Reconstructed from committed EOD CSVs; not the original network-fetch ledger.",
    })

    upsert(manifest["restore_sources"], {
        "id": "zenodo_2017_2020_restore",
        "path": "bot2/harness/data/zenodo_2017_2020/Nifty Options Data",
        "status": "packaged_on_branch",
        "package": "bot2/harness/data/hf_all_1min_package",
        "package_parts": 5,
        "restore": "harness/restore_zenodo.py",
        "note": "Concatenate and SHA256-verify the ZIP, then recursively verify and extract nested ZIPs.",
    })
    upsert(manifest["restore_sources"], {
        "id": "dhan_alternate_live_restore",
        "path": "bot2/harness/data",
        "status": "packaged_on_branch",
        "package": "bot2/harness/data/hf_all_1min_package",
        "restore": "harness/restore_tar_chunks.py",
        "note": "Restores dhan_rolling_alt_M1 and dhan_live_expiry_contracts tar chunks sequentially.",
    })
    upsert(manifest["restore_sources"], {
        "id": "us_eod_chains_restore",
        "path": "/tmp/data_hunt/spy_eod_chains",
        "status": "packaged_on_branch",
        "package": "harness/data/spy_eod_chains",
        "restore": "harness/restore_spy_eod_chains.py",
        "note": "Verifies the MIT source package and copies it to the legacy /tmp layout used by older scripts.",
    })

    gap_updates = {
        "zenodo_2017_2020": {
            "status": "closed_packaged",
            "detail": "Five verified raw ZIP parts are packaged in hf_all_1min_package; use harness/restore_zenodo.py for recursive extraction.",
            "path": "bot2/harness/data/hf_all_1min_package",
        },
        "spy_qqq_iwm_eod_chains_2008_2025": {
            "status": "closed_packaged",
            "detail": "54 Parquet files plus provenance are packaged under harness/data/spy_eod_chains from the MIT-licensed source commit.",
            "path": "harness/data/spy_eod_chains",
        },
        "exp468_manifest": {
            "status": "closed_reconstructed",
            "detail": "3,518 data-derived records were rebuilt from committed stocks_eod and currency_eod CSVs; this is not the original network ledger.",
            "path": "bot2/harness/data/exp468_manifest.jsonl",
        },
        "spy_options_1min_2014_2025": {
            "status": "license_or_source_blocked",
            "detail": "SPY 1-minute option chains remain uncommitted because a verified redistribution license/source was not established.",
        },
    }
    for gap in manifest["known_gaps"]:
        if gap["id"] in gap_updates:
            gap.update(gap_updates[gap["id"]])

    upsert(manifest["worktree_only"], {
        "id": "zenodo_raw_extracted_local",
        "path": "bot2/harness/data/zenodo_2017_2020/Nifty Options Data",
        "status": "untracked_local_only",
        "note": "Raw extracted files are restored locally; the five ZIP parts are the committed durable copy.",
    })
    upsert(manifest["worktree_only"], {
        "id": "dhan_alternate_live_extracted_local",
        "path": "bot2/harness/data",
        "status": "untracked_local_only",
        "note": "Dhan alternate/live extracted folders are local-only; their tar chunks are packaged.",
    })
    upsert(manifest["worktree_only"], {
        "id": "us_eod_tmp_restore_local",
        "path": "/tmp/data_hunt/spy_eod_chains",
        "status": "untracked_local_only",
        "note": "Legacy /tmp restore target is local-only; harness/data/spy_eod_chains is the committed package.",
    })

    manifest["updates"] = [{
        "id": "fill-backtest-gaps",
        "summary": "Added packaged Zenodo/Dhan raw chunks, MIT US EOD chains, reconstructed exp468 ledger, restore helpers, and focused backtest path fixes.",
        "raw_extracted_files_committed": False,
        "verification_commands": [
            "python3 \"bot2/harness/data/backtest_all/restore_all.py\" --verify-only",
            "python3 harness/restore_zenodo.py --verify-only",
            "python3 harness/restore_tar_chunks.py --verify-only",
            "python3 harness/fetch_us_eod.py --verify-only",
            "python3 harness/restore_spy_eod_chains.py --verify-only",
            "python3 bot2/harness/rebuild_exp468_manifest.py --verify-only",
        ],
    }]

    with manifest_path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"UPDATED {manifest_path}", flush=True)


if __name__ == "__main__":
    main()

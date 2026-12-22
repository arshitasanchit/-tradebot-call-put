# Back test bank

Ye folder Bot2 ke already-downloaded King-Day backtest data ka durable, resume-safe package hai. Raw Kaggle/Dhan folders ko dobara download karne ki zaroorat nahi rahegi.

## Coverage

- `kaggle_2020_2024/`: 4,812 CSV files, NIFTY + BANKNIFTY options/spot data present in the restored source folder.
- `dhan_rolling/rolling/`: 1,828 `.json.gz` files, 2021–2026 source coverage.
- `manifest.json`: exact file list, original sizes, SHA-256 hashes, part sizes, and part hashes.
- `part_*.tar`: independently extractable parts, each below GitHub's 100 MB file limit.

The existing `kaggle_2020_2024/README.md` remains in its original location. The raw source directories are not staged or committed by this package.

## Restore

From the repository root:

```bash
python3 "bot2/harness/data/back test bank/restore_backtest_bank.py" --verify-only
```

To restore into `bot2/harness/data/`:

```bash
python3 "bot2/harness/data/back test bank/restore_backtest_bank.py"
```

The restore command verifies every part hash and every restored file's original size and SHA-256. It refuses to overwrite existing files by default. Use `--overwrite` only when you explicitly intend to replace them. Use `--output-root /path/to/data` to restore elsewhere.

Kaggle CSVs are stored as `.csv.gz` inside the tar parts and are decompressed back to `.csv` during restore. Dhan `.json.gz` files remain gzip-compressed, matching the source layout.

## Safety and scope

- Parts are processed sequentially; no bulk download or backtest is started by the restore utility.
- No credentials, broker keys, or tokens are included.
- Zenodo 2017–2020 data is not included; it remains a separate external-data gap until an accessible official archive is supplied.
- After restore, use the repo's normal settings-only resume and explicit backtest rules. This package does not run or bake any experiment.

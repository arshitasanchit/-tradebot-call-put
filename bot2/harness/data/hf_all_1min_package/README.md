# HF all 1-minute data

Official source: https://huggingface.co/datasets/thetrademarkk/india-index-options-1m

Ye package Bot2 ke liye us dataset ke data files ka durable, resume-safe copy hai. Isme `index`, `options`, `mcx`, aur `stocks_options` ke parquet files hain. Source dataset ka license `CC-BY-NC-4.0` hai; source card kehte educational use only, option coverage partial, aur official exchange data se verify karna zaroori hai. `SOURCE_README.md` mein original card rakha gaya hai.

## Coverage

- `index/`: 3 files — NIFTY, BANKNIFTY, SENSEX spot 1-minute OHLC.
- `options/`: 477 files — NIFTY, BANKNIFTY, SENSEX option chains.
- `mcx/`: 7 files — ALUMINI, ALUMINIUM, COPPER futures; MCX options/currency 1-minute data is source mein nahi hai.
- `stocks_options/`: 2,848 files across 210 stock symbols.
- Total: 3,335 data files, 3,999,678,223 source bytes.
- 321 stock files jo pehle se repo mein the, unke official HF size aur SHA-256 verify karke reuse kiye gaye; baaki files sequential download hue.
- `TATAMOTORS` is HF dataset mein absent hai. Is source se uske liye download possible nahi; existing EOD TATAMOTORS data alag source hai.

## Restore

From the repository root:

```bash
python3 "bot2/harness/data/hf_all_1min_package/restore_hf_all.py" --verify-only
```

To restore the raw parquet layout under `bot2/harness/data/hf_all_1min/`:

```bash
python3 "bot2/harness/data/hf_all_1min_package/restore_hf_all.py"
```

The restore command verifies every part hash and every restored file's original size and SHA-256. It refuses to overwrite existing files by default. Use `--overwrite` only when explicitly intended. Use `--output-root /path/to/data` to restore elsewhere.

`manifest.json` contains exact file lists, sizes, hashes, and part hashes. `hf_metadata.json` is the official HF API metadata snapshot. `pack_hf_all.py` and `../../exp469_fetch_all.py` document the sequential fetch/package process.

## Safety and scope

- Parts are processed sequentially and remain below GitHub's 100 MB file limit.
- No credentials, broker keys, or tokens are included.
- Downloading or restoring this package does not run a backtest or bake a rule.
- Source data is provided as-is; verify it against official exchange data before relying on it for trading decisions.

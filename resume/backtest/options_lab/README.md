# Options-lab exact backtest

Candidate #1 ka independent backtest. Scripts, expiry calendar, per-year results, full aggregate, and restore helpers yahan hain.

## Files

- `exact_backtest.py` — Kaggle 2020–2024 exact options-lab logic.
- `zenodo_backtest.py` — Zenodo 2017–2019 monthly-expiry parser; file last date = contract expiry.
- `recent_backtest.py` — HF parquet + Dhan main/alt/live for 2025–2026.
- `aggregate_results.py` — per-year JSONs se full aggregate + last-30 holdout banata hai.
- `data/exp436_expiry_days_NIFTY.csv` — exact NIFTY expiry calendar 2015–2026.
- `results/` — per-year trades, skipped sessions, full aggregate JSON.
- `restore/` — exact sandbox restore helpers used for HF/Dhan packages.
- `RESULTS.md` — coverage, yearly/aggregate/holdout tables, caveats.

## Verify aggregate from repo root

```bash
python3 backtest/options_lab/aggregate_results.py
```

Output ko `backtest/options_lab/results/options_lab_full_results.json` se match karna chahiye.

## Rerun notes

Scripts original sandbox paths use karte hain; naye environment mein `ROOT`, `OUT`, `YEAR_ZIP`, `EXPIRY_PATH`, `HF_DIR`, `DHAN_DIR` adjust karna hoga.

- Kaggle: expected extracted files `/tmp/nifty_expiry_YEAR`.
- Zenodo: expected yearly zips `/tmp/zenodo_years` + expiry CSV.
- Recent: `pyarrow` chahiye; expected HF parquet `/tmp/hf_nifty_2025_2026` + Dhan JSON `/tmp/dhan_expiry`.
- Raw multi-GB datasets is repo mein duplicate NAHI kiye; restore helpers aur source notes resume ke liye hain.

## Source links

- options-lab strategy/code: https://github.com/mevishalsonawane-ai/options-lab
- Kaggle NIFTY/BANKNIFTY 2020–2024: https://www.kaggle.com/datasets/ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024
- Zenodo NIFTY options 2017–2020: https://zenodo.org/records/10899828
- HF India index options 1m: https://huggingface.co/datasets/thetrademarkk/india-index-options-1m
- Dhan rolling source: https://github.com/Ved-Aghera-15/dhan-nifty-sensex-options-1min
- Old repo data map: `bot2/harness/data/DATA_MAP.md` in `arshitasanchit/-tradebot-call-put`.

No external options-lab code is copied into this repo; scripts are independent reimplementations.

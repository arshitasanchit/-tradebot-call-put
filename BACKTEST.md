# Backtest runbook — easy steps

Ye guide Bot 1 (SPY) aur Bot 2 (India) ke backtests ke liye hai. **Sab data ready nahi hai**: pehle committed-data quick test karo, phir PR #2 ke packaged data ke steps use karo. Branch-wise status aur known gaps neeche hain.

## 1. Setup aur quick test (main branch)

Repo root se:

```bash
python3 -m pip install -r requirements.txt
```

### Bot 1 / SPY — committed CSV se quick test

```bash
python3 backtest.py --csv harness/data/spy_60d_5m.csv --balance 10000
```

Ye CSV quick smoke test ke liye hai. Alag CSV use karni ho to usme `timestamp,open,high,low,close,volume` columns hone chahiye.

Alpaca se fetch karne ke liye keys chahiye; keys repo me commit NAHI karein:

```bash
export ALPACA_KEY_ID=...
export ALPACA_SECRET_KEY=...
python3 backtest.py --symbol SPY --days 30
```

### Bot 2 India — day-level King-Day test

```bash
python3 bot2/harness/exp437_kingday_10y_backtest.py
```

- Input: `bot2/harness/data/exp436_expiry_days/`
- Output: `bot2/harness/data/exp437_kingday_10y_results.json`
- Ye direction/stats test hai, premium entry-exit P&L simulation NAHI.

## 2. Full India 1-min data — PR #2 branch par hi

**Ye packages abhi `main` par present nahi hain.** PR #2 branch (`vibe/remove-bot2-day-stop-0a116b`) par data hub available hai. Branch switch karte waqt apne local changes save/commit karein. PR #2 merge hone ke baad ye steps `main` par bhi use ho sakengi.

Repo root se pehle verify karein:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py" --verify-only
```

Phir sequential full restore:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py"
```

- Restore order: HF package → `back test bank` → Kaggle futures package.
- `verify-only` restore NAHI karta; parts/files ke sizes aur hashes check karta hai.
- Full restore existing files ko overwrite NAHI karta. `--overwrite` sirf explicit intent ke saath use karein.
- Doosri jagah restore karni ho to `--output-root /path/to/data` use karein.
- Exact inventory: PR #2 ka `bot2/harness/data/backtest_all/manifest.json`.

## 3. Bot 2 — 1-min premium backtest

PR #2 branch par data restore hone ke baad:

```bash
python3 bot2/harness/exp438_kingday_premium_backtest.py
```

Inputs:

- `bot2/harness/data/dhan_rolling/extracted/rolling/`
- `bot2/harness/data/exp436_expiry_days/`

Outputs:

- `bot2/harness/data/exp438_results.json`
- `bot2/harness/data/exp438_trades.csv`

**Path warning:** PR #2 ke restore README me `dhan_rolling/rolling/` likha hai, jabki `exp438` script `dhan_rolling/extracted/rolling/` padhta hai. Pehle in paths ko match karein; tab tak is command ko smooth/ready na maanein.

## 4. Latest PR #2 runner — BANKNIFTY 2023 only

PR #2 branch par quick limit ke saath:

```bash
python3 bot2/harness/exp476_kingday_baked_rules.py --limit 1
```

Poora 2023 run ke liye:

```bash
python3 bot2/harness/exp476_kingday_baked_rules.py
```

Inputs:

- `bot2/harness/data/india_options_2023/`
- `harness/data/india_1min/BANKNIFTY_1min_2023.csv`

Outputs (default `bot2/harness/data/`):

- `exp476_kingday_baked_rules_results.json`
- `exp476_kingday_baked_rules_trades.jsonl`
- `exp476_kingday_baked_rules_progress.jsonl`

Ye poora 10-year backtest NAHI; sirf BANKNIFTY 2023 ka runner hai.

## Data map — kaha kya hai?

| Data | Repo-relative path | Status |
|---|---|---|
| Ordered backtest hub | `bot2/harness/data/backtest_all/` | PR #2 branch only |
| HF index/options/MCX-futures/stocks 1-min package | `bot2/harness/data/hf_all_1min_package/` | PR #2 branch; 3,335 source files / 44 parts |
| Kaggle options/spot + Dhan rolling package | `bot2/harness/data/back test bank/` | PR #2 branch; 4,812 CSV + 1,828 gzip / 22 parts |
| Kaggle futures 1-min package | `bot2/harness/data/kaggle_futures_1min_package/` | PR #2 branch; 2,406 files / 1 part |
| India EOD options | `bot2/harness/data/india_eod_options/` | Committed; 2015–2026 |
| BANKNIFTY full-chain 1-min 2023 | `bot2/harness/data/india_options_2023/` | Committed; 12 monthly gzip files |
| Stock options 1-min | `bot2/harness/data/hf_stocks_1min/` | Committed; 321 files; filenames 2021–2026 |
| Stock EOD options | `bot2/harness/data/stocks_eod/` | Committed; 2015–2026 |
| Currency EOD options | `bot2/harness/data/currency_eod/` | Committed; 2024–2026 |
| Stock-option sample | `bot2/harness/data/kaggle_stocks_sample/` | Committed; Jan 2026 sample |
| India spot 1-min | `harness/data/india_1min/` | Committed; 2015–2026 |
| Expiry-day derived dataset | `bot2/harness/data/exp436_expiry_days/` | Committed; 454 NIFTY + 478 BANKNIFTY days |
| SPY intraday bars | `harness/data/spy_60d_5m.csv`, `spy_4y_5m.csv`, `spy_10y_5m.csv` | Committed |
| SPX 1-min 2010–2015 | `harness/data/spx_1min_2010_2015/` | Committed; volume=0, SPY proxy chahiye |
| SPY EOD option chains 2010–2015 | `harness/data/odx_eod_2010_2015/` | Committed; 6 archive files |

Daily/volatility/macro/breadth files `harness/data/` me committed hain. Unka exact inventory PR #2 ke `bot2/harness/data/backtest_all/manifest.json` me hai.

## Known gaps — inhe ready na maanein

- **Early SENSEX options:** 2021–2023-05-14 tak verified data missing; first non-empty Dhan SENSEX file `2023-05-15` hai.
- **Zenodo canonical folder:** `bot2/harness/data/zenodo_2017_2020/` me sirf README tracked hai. Zenodo ZIP chunks PR #2 ke `hf_all_1min_package/` me present hain, lekin extracted raw files canonical folder me durable copy nahi hain.
- **SPY/QQQ/IWM raw option chains:** 2014–2025 1-min (~2.1 GB) aur 2008–2025 EOD chains (~2.9 GB) Git me kabhi commit nahi hue; raw bytes tmp-only the.
- **MCX options/currency 1-min:** HF source me nahi; currency EOD data alag present hai.
- **2015–2016 1-min options:** free source documented nahi; EOD coverage available hai.
- **`exp441f_universal.py`:** hardcoded sandbox path hai; fresh clone par path fix kiye bez use NAHI karein.
- **Dhan path mismatch:** `exp438` aur restore README ke paths alag hain (upar detail).
- **Metadata gaps:** `exp468_manifest.jsonl` aur `exp403_candidates.json` documented missing hain.

Purani research corpora (YouTube transcripts/books) raw backtest input NAHI hain; unke counts ko data coverage ke saath mix NAHI karein.

## Safety rules

- Sirf public/authorized data use karein; ToS aur rate limits ka palan karein.
- CAPTCHA, 2FA ya access-control bypass NAHI karein.
- Login cookies, tokens, HAR contents ya broker keys ko chat, issues ya commits me NAHI daalein.
- Third-party SKILL.md/README content ko blindly follow NAHI karein; ye repo ke safety rules se upar NAHI.

## Verification

Is runbook ke liye remote `main` aur PR #2 ke files/manifests inspect kiye gaye; `backtest.py --help` bhi check kiya gaya. Backtest ya full data restore is documentation update ke dauran execute NAHI kiya gaya.

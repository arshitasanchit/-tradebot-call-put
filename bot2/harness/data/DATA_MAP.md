# BOT 2 — MASTER DATA MAP (exp441 lock-in; reset-proof inventory)

**Purpose:** agar sandbox reset ho jaye, is file se HAR dataset dobara nikal aayega. Har round me update.
**Rule:** bade raw extracted folders local-only hain; durable copy packaged tar/ZIP parts aur committed datasets hain. Re-restore hamesha is map ke scripts se karo.

## 1-min OPTIONS PREMIUM (the 10y KING DAY stack)

| # | Dataset | Location (repo-relative) | Coverage | Size | Git | Source + re-download |
|---|---|---|---|---|---|---|
| 1 | Zenodo NIFTY options 1-min | `bot2/harness/data/zenodo_2017_2020/` | 2017-2020, per-strike TXT/CSV: 3,137 TXT + 2,545 CSV = 5,682 files | 1.73G extracted | **PACKAGED:** 5 ZIP parts in `hf_all_1min_package` | Zenodo record **10899828** (free, keyless). Restore: `python3 harness/restore_zenodo.py --verify-only` phir `python3 harness/restore_zenodo.py`; raw extracted files commit NAHI |
| 2 | Kaggle NIFTY+BANKNIFTY full chain 1-min | `bot2/harness/data/kaggle_2020_2024/` | Jan-2020→Oct-2024, dono indices, options+spot+fut, 7,218 CSV | ~7.04G extracted | **PACKAGED:** options/spot in `back test bank`; futures in `kaggle_futures_1min_package` | Source Kaggle `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`. Restore: `python3 "bot2/harness/data/backtest_all/restore_all.py"`; source ZIP/token nahi chahiye |
| 3 | Dhan rolling ATM±10 1-min | `bot2/harness/data/dhan_rolling/` | Nov-2021→2026, NIFTY+SENSEX, 1,828 gz; early SENSEX through 2023-05-14 missing | packaged | **PACKAGED:** `back test bank` main rolling package; alternate/live tar chunks in `hf_all_1min_package` | Original source: GitHub **Ved-Aghera-15/dhan-nifty-sensex-options-1min** release `data-v1`. Restore: `restore_all.py` + `harness/restore_tar_chunks.py` |
| 4 | BANKNIFTY full chain 1-min 2023 | `bot2/harness/data/india_options_2023/` | 2023, 12 monthly gz, 10.27M rows | 82M | **COMMITTED** | Drive id `1Vc-_sg_zQmda0aYk8kC0HmMauYbMeP2F` (raw 720MB); gz committed so no re-download |
| 5 | NIFTY+BANKNIFTY EOD options | `bot2/harness/data/india_eod_options/` | 2015-2026 poora, 288+ gz, 9.82M rows | 126M | **COMMITTED** | NSE bhavcopy keyless (script `exp428b_nse_bhavcopy.py`, browser UA + Referer, 1.2s delay) |

## PRICE 1-min (spot)

| # | Dataset | Location | Coverage | Size | Git |
|---|---|---|---|---|---|
| 6 | NIFTY+BANKNIFTY spot 1-min | `harness/data/india_1min/` | 2015-2026, 40 files (sandeepkapri file me dates **dd-mm-yyyy**!) | 188M | **COMMITTED** |
| 7 | Kaggle spot 1-min | `kaggle_2020_2024/*/nifty_spot`, `banknifty_spot` | 2020-2024 | (part of #2) | no |

| 12 | YouTube transcript VAULT | `harness/data/yt_transcripts/` | 1,672 transcripts (67M), options-heavy 230 | 67M | **COMMITTED** (sab 1672) |
| 13 | YT mining artifacts (exp441a/b) | `bot2/harness/data/yt_mining/` | 230-file index + 889 rule-sentences + top25/snips | <200K | **COMMITTED** |

## DERIVED / RESULTS

| # | Dataset | Location | Git |
|---|---|---|---|
| 8 | Expiry-day dataset (454 NIFTY + 478 BN din, gap/range/dip+premiums) | `bot2/harness/data/exp436_expiry_days/` (CSVs+json committed, `_cache/` nahi) | CSVs **COMMITTED** |
| 9 | exp437 day-level 10y results | `exp437_kingday_10y_results.json` | COMMITTED |
| 10 | exp438 premium backtest 2022-26 | `exp438_results.json` + `exp438_trades.csv` | COMMITTED |
| 11 | Expiry calendar 2026 | `exp435_expiry_calendar.json` | COMMITTED |

## FORMATS (bug-se-bachao)

- **Zenodo TXT:** `CE 10200,date(2018/03/13),time(09:16),O,H,L,C,volume` — per-strike file under `zenodo_2017_2020/Nifty Options Data/`; legacy `extracted/csv` path bhi fallback hai.
- **Kaggle CSV:** `date,time,symbol,open,high,low,close,oi,volume`; symbol `NIFTY08JUL2113200PE` = expiry 08Jul21 + strike 13200 + PE; file `nifty_options_01_01_2020.csv` (DD_MM_YYYY); spot/fut cols without oi/volume
- **Dhan rolling:** JSON.gz per index-day, series ATM±10 CE/PE, keys timestamp(strike)/close/strike/iv/oi — **ROLLING-ATM: fixed-strike path reconstruct karna zaroori (lesson #24)**
- **EOD:** pre-2024-07: `Ticker,...,CP`; post-2024-07: expiry ISO + OI=0, ATM = nearest-strike-to-spot-open
- **india_1min sandeepkapri:** dates dd-mm-yyyy

## 10y SACH MAP (premium-level testability)

- NIFTY 1-min: 2017-2026 (1+2+3) | BANKNIFTY 1-min: 2020-2026 (2+3+4) | SENSEX 1-min: 2021-2026 (3)
- EOD 2015-2026 sab (#5). Sirf 2015-16 1-min nahi hai (monthly era).
- KING DAY eras: 2017-Feb-2019 monthly (last-Thursday), Feb-2019→2024 NIFTY weekly **Thursday**, 2020-2024 BANKNIFTY weekly **Thursday**, 2025+ NIFTY weekly **Tuesday**, SENSEX weekly **Thursday** (Sep-2025 se).

## Secrets
- Kaggle token: `~/.kaggle/access_token` (KABHI repo me nahi). Angel One keys: aaye toh `/tmp` pattern only.

## NEW (exp468, 2026-12-20): STOCKS + CURRENCY options EOD
| # | Dataset | Location | Coverage | Size | Source (re-download) |
|---|---|---|---|---|---|
| 14 | 12-stock OPTIONS EOD chain | `bot2/harness/data/stocks_eod/` (12 year-gz) | 2015-01→2026-12-18, RELIANCE/HDFCBANK/TCS/INFY/ICICIBANK/SBIN/TATASTEEL/TATAMOTORS/AXISBANK/WIPRO/LT/KOTAKBANK, full strike chain | 87M gz (~7.4M rows) | NSE fo-bhavcopy (old + UDiFF) — exp468_fetch.py resume-safe |
| 15 | CURRENCY OPTIONS EOD (CDO) | `bot2/harness/data/currency_eod/` (3 year-gz) | 2024-07→2026-12-18, USDINR/EURINR/GBPINR/JPYINR + EURUSD/GBPUSD/USDJPY/USDJPY crosses | 36M gz | `https://nsearchives.nseindia.com/archives/cd/bhav/BhavCopy_NSE_CD_0_0_0_YYYYMMDD_F_0000.csv.zip` |
| 16 | Stock-option 1-min SAMPLE | `bot2/harness/data/kaggle_stocks_sample/` | HCLTECH CE 1 contract, Jan-2026, full 1-min | 0.5M | kaggle `djjain21/nse-bse-and-mcx-f-and-o-historical-data-1-min-and-tick` |
- **SACH**: currency 2024-07 se PEHLE kahin nahi (old-CD probe 0/168 zip). **MCX options = NO free data** (mcxindia.com Akamai 403; kaggle/github = futures-price only). Stocks/currency ka 1-min options FREE me nahi mila (sirf EOD) — breakout 1-min engine inpe possible NAHI, EOD expiry-studies possible.
- Manifest (resume/verify): `exp468_manifest.jsonl` — **3,518 data-derived records** reconstructed from committed EOD CSVs (`bot2/harness/rebuild_exp468_manifest.py`); original network ledger abhi bhi missing hai.

| 17 | STOCKS OPTIONS 1-MIN (HF trademarkk) | `bot2/harness/data/hf_stocks_1min/` (11 stocks, 321 parquet) | File names 2021→2026 monthly expiries, full 1-min chains OHLC+OI; partial by symbol/month | 403M | **COMMITTED (exp469)** | HF `thetrademarkk/india-index-options-1m` → `stocks_options/{STOCK}/{expiry}.parquet` (resume fetcher exp469_fetch.py; TATAMOTORS folder absent). Wahan aur bhi: options/{NIFTY,BANKNIFTY,SENSEX} full chains + mcx futures (3 sym). Currency 1-min NAHI hai. |
| 18 | SPY/QQQ/IWM OPTIONS EOD | `harness/data/spy_eod_chains/` (54 parquet + provenance) | 2008→2025 end-of-day chains | ~1.68G | **PACKAGED** | MIT source `anahatsingh-ui/options-dataset-hist` commit `37f6c456`; verify/restore: `harness/fetch_us_eod.py` + `harness/restore_spy_eod_chains.py` |

## MICROSTRUCTURE VERIFICATION SOURCES (2026-12-23)
| # | Dataset | Location | Coverage | Size | Git | Source + re-download |
|---|---|---|---|---|---|---|
| 19 | GDELT 2.0 Event sample | `bot2/harness/data/gdeltv2/` | One global 15-minute update (`20261223191500`), 1,136 rows, 61 fields | 72,553-byte ZIP | **COMMITTED** | `https://data.gdeltproject.org/gdeltv2/20261223191500.export.CSV.zip`; MD5 `90c7937c5ce8321f1fb0006ea16992d0`; manifest in same folder. Format verification only, not a complete NIFTY backtest archive. |
| 20 | NSE F&O official sample metadata | `bot2/harness/data/nse_fao/manifest.json` | Official public order/trade sample; full historical coverage nahi | 9,267,715-byte ZIP reference | **METADATA COMMITTED; RAW ZIP/RECORDS NAHI** | `https://nsearchives.nseindia.com/web/sites/default/files/inline-files/Sample_FOsegment.zip`; SHA-256 `9d3eb704a03935b8a3c831c62a161a6070228dd17cce4f7320f400ab63062f85`. NSE agreement restricts redistribution; local verifier: `tradebot.nse_sample`. |
| 21 | NSE F&O market-lot source metadata | `bot2/harness/data/nse_fao/lot_size_sources.json` | Verified latest + 2019/2023 official CSV files; complete history nahi | Metadata only; raw CSV nahi | **COMMITTED METADATA** | Official `fo_mktlots` URLs + pinned hashes in JSON. `tradebot.nse_lot_size` parser/downloader; effective date explicitly verify karna zaroori. |
| 22 | NSE F&O market-activity reports | Official `foDDMMYYYY.zip` archive; metadata in `lot_size_sources.json` | Exact daily contract lot observations from `opDDMMYYYY.csv`; har file ka verified hash chahiye | Raw ZIP/extracted files nahi | **PARSER + METADATA COMMITTED** | `tradebot.nse_market_activity`: `lot_size = TRD_QTY / NO_OF_CONT`; rows sirf report date ke liye valid, non-integer/duplicate values fail-closed. |
| 23 | GDELT GEG GCNLAPI article sentiment | `bot2/harness/data/gdelt_geg/` | Official global/random English sample; verified 1,647-row example; complete NIFTY history nahi | Metadata only; raw GEG files nahi | **COMMITTED METADATA** | Official `MASTERFILELIST.TXT` + per-file MD5 downloader `tradebot.gdelt_geg`; manifest in same folder. |
| 24 | NSE index lot-size circulars | `bot2/harness/data/nse_fao/lot_size_circular_sources.json` | Five official index-derivative circulars (2023–2025); not complete contract-level history | Metadata only; raw PDFs nahi | **COMMITTED METADATA** | Official PDF URLs + pinned SHA-256, exact revisions, effective dates aur transition notes. |
| 25 | NSE UDiFF F&O bhavcopy lot sizes | `bot2/harness/data/nse_fao/udiff_bhavcopy_sources.json` | Verified 2024-08-29 official ZIP: 37,647 unique contract rows; other dates require separate verification | Metadata only; raw ZIP/CSV nahi | **PARSER + METADATA COMMITTED** | Official UDiFF URL pattern + pinned SHA-256; `tradebot.nse_udiff_bhavcopy` downloads/parses `NewBrdLotQty` into exact daily contract masters. |
| 26 | NSE F&O contract-master CSV.GZ lot sizes | `bot2/harness/data/nse_fao/fo_contract_master_sources.json` | Verified 2024-04-15, 2024-06-28 aur 2024-08-29 files; 2024-08-29 par 24,663 UDiFF-overlap contracts mein zero lot mismatch | Metadata only; raw GZIP/CSV/PDF nahi | **PARSER + METADATA COMMITTED** | Official `NSE_FO_contract_DDMMYYYY.csv.gz` + pinned SHA-256; `tradebot.nse_fo_contract` requires snapshot date/timezone, decodes NSE-1980 epoch/paise strikes, excludes placeholders/NSETEST. |
| 27 | Times of India CC0 headlines | `bot2/harness/data/news/times_of_india_headlines_sources.json` | HF card: 3,297,173 examples, 2001–mid-2020; day-only headlines, no sentiment or complete NIFTY coverage | Metadata only; raw CSV access-blocked/not committed | **PARTIAL PARSER + METADATA** | `tradebot.times_of_india_headlines` for manually supplied CSV; timestamp/sentiment remain null, synthetic tests only. |
| 28 | GDELT GKG 1.0 daily namesets | `bot2/harness/data/gdelt_gkg/manifest.json` | Verified 2024-01-01 ZIP: 53,795 rows, 57 NIFTY-keyword rows, 60,623 URL entries; day-only nameset tone, not exact-time/article sentiment | Metadata only; raw ZIP not committed | **PARSER + REAL SAMPLE VERIFIED** | Official GKG URL + pinned SHA-256; `tradebot.gdelt_gkg` validates 11 columns/six tone values and preserves day precision. |

NSE full historical order/trade files abhi bhi subscription/SFTP/cloud access ke peeche hain. Official public sample order/trade messages verify kiye ja sakte hain, lekin ready-made L2 snapshots ya explicit market-wide aggressor side nahi deta. Official market-lot CSV files aur market-activity reports se dated lot-size acquisition possible hai; har report ka hash aur effective date verify karni hogi. `arnav127/nsetick` (MIT) parser/replay reference hai, data include nahi.

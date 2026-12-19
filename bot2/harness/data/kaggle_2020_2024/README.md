# Kaggle 2020-2024 — NIFTY + BANKNIFTY full-chain 1-min options (exp440 JACKPOT)

Source: Kaggle `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`
Downloaded 2026-12-19 with user's Kaggle token (never committed). Zip = 1.1GB, extracted ~6.7GB.

## Coverage (SACH, verified on disk)
| Folder | Files | Months covered |
|---|---|---|
| nifty_data/nifty_options | 1203 | 2020:12, 2021:12, 2022:12, 2023:12, 2024:10 (Jan-Oct) |
| nifty_data/nifty_spot | 1203 | same |
| nifty_data/nifty_fut | 1203 | same |
| banknifty_data/banknifty_options | 1203 | same |
| banknifty_data/banknifty_spot | 1203 | same |
| banknifty_data/banknifty_fut | 1203 | same |

Full option CHAIN (all strikes, 36k+ rows/day), 1-min OHLC + OI + volume.
Zip kept in repo folder as re-extract source.

## Format
- Options: `date,time,symbol,open,high,low,close,oi,volume`
- Symbol encodes expiry + strike + type: `NIFTY08JUL2113200PE` = expiry 08-Jul-2021, strike 13200, PE. `BANKNIFTY22JUL2129300PE` = 22-Jul-2021, 29300 PE.
- Spot/Fut: `date,time,symbol,open,high,low,close`
- File date format: `nifty_options_01_01_2020.csv` (DD_MM_YYYY)

## Why it matters (10y KING DAY map)
- BANKNIFTY 1-min full chain: 2020-2024 (sirf 2023 tha pehle) → Thursday weekly era (2020-2024 BANKNIFTY weekly expiry = Thursday) ~190+ expiry days testable.
- NIFTY 1-min full chain 2020-2024: redundancy + full-chain (Dhan is rolling-ATM only; Zenodo 2017-2020 per-strike).
- King-day expiry days now testable 1-min premium pe: NIFTY 2017-2026 (Zenodo 2017-2020 + Kaggle 2020-2024 + Dhan 2021-2026), BANKNIFTY 2020-2026 (Kaggle 2020-2024 + 2023 dup + Dhan), SENSEX 2021-2026 (Dhan), EOD 2015-2026 sab.
- 2015-2016 = EOD-only (monthly era), 1-min free me exist nahi.

## NOT git-committed (data too big) — sirf ye README.

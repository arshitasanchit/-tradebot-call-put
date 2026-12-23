# Non-king Bot2 backtest — consolidated report

## Mode and critical compatibility warning

- `FRESH_BACKTEST`: exact requested no-lookahead rules; only BANKNIFTY full-chain 1-minute 2023 was run fresh in this pass.
- `EXISTING_LOG_REANALYSIS_REFERENCE_ONLY`: derived from committed logs, but **not exact** for the requested rules. exp462/464/466/467/469 choose a later 2x target before an earlier cost-to-cost exit; exp472/473 weapon entries map to the last red bar close instead of the requested next-bar close. These rows are reference only and are not used for pass/fail.
- `N/A`: required component is unavailable; N/A is not zero.
- `NOT_RUN`: exact fresh backtest was not run because multi-GB raw restoration exceeds this safe pass. No raw 11.8GB clone or parallel heavy job was run.

Full row-level output, including every one of the 210 HF stock symbols, is in `consolidated_report.csv`.

## Exact FRESH_BACKTEST — BANKNIFTY full-chain 1-minute 2023

| Source | Instrument/Stock | Variant | Valid days | Trades | Net ₹ | Per valid day ₹ | Win % | Worst day ₹ | Max DD ₹ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| BANKNIFTY full-chain 1-minute 2023 | BANKNIFTY | BREAKOUT_ONLY | 193 | 531 | -12562.07 | -65.09 | 3.2 | -1193.69 | 24274.65 |
| BANKNIFTY full-chain 1-minute 2023 | BANKNIFTY | BREAKOUT_PLUS_WEAPON_NO_STOP | 193 | 1242 | -31979.7 | -165.7 | 28.26 | -5501.58 | 44467.94 |
| BANKNIFTY full-chain 1-minute 2023 | BANKNIFTY | BREAKOUT_PLUS_WEAPON_STOP3K | 193 | 1233 | -31463.8 | -163.02 | 28.14 | -4285.95 | 43952.04 |
| BANKNIFTY full-chain 1-minute 2023 | BANKNIFTY | WEAPON_ONLY | 193 | 711 | -19417.63 | -100.61 | 46.98 | -4704.45 | 26673.87 |

Coverage: 245 spot dates, 52 exp436 BANKNIFTY expiry dates excluded, 193 valid non-king days, 0 nodata/error among those scheduled days. `2023-11-12` is present in the Kaggle 2023 calendar but absent from the committed spot file (1-day gap). Full V.cost, buy-only, no overnight. Weapon exit is the first available bar at/after +15 minutes, capped at 15:25. 2023 bull-year bias; scan-only.

Exact-chunk conclusion: all four variants have negative net and therefore fail this chunk. STOP3K reduces worst day from -5501.58 to -4285.95 and max DD from 44467.94 to 43952.04, but does not make the combined variant profitable.

## Reference-only committed-log re-analysis — index instruments

| Source | Instrument/Stock | Variant | Valid days | Trades | Net ₹ | Per valid day ₹ | Win % | Worst day ₹ | Max DD ₹ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Dhan rolling NIFTY 2021–2026 | NIFTY | BREAKOUT_ONLY | 978 | 2553 | 415708.72 | 425.06 | 7.83 | -2629.92 | 14785.55 |
| Dhan rolling NIFTY 2021–2026 | NIFTY | BREAKOUT_PLUS_WEAPON_NO_STOP | 978 | 6430 | 687751.38 | 703.22 | 35.74 | -8124.13 | 16850.29 |
| Dhan rolling NIFTY 2021–2026 | NIFTY | BREAKOUT_PLUS_WEAPON_STOP3K | 978 | 6344 | 652425.91 | 667.1 | 35.61 | -5406.9 | 16716.08 |
| Dhan rolling NIFTY 2021–2026 | NIFTY | WEAPON_ONLY | 982 | 3877 | 272042.66 | 277.03 | 54.11 | -6243.99 | 20555.94 |
| Dhan rolling SENSEX 2021–2026 | SENSEX | BREAKOUT_ONLY | 696 | 1805 | 319193.48 | 458.61 | 8.09 | -1735.89 | 13675.88 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | BANKNIFTY | BREAKOUT_ONLY | 951 | 2470 | 793158.34 | 834.03 | 8.66 | -2817.13 | 19939.84 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | BANKNIFTY | BREAKOUT_PLUS_WEAPON_NO_STOP | 951 | 5976 | 1094712.64 | 1151.12 | 36.93 | -8702.63 | 19053.1 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | BANKNIFTY | BREAKOUT_PLUS_WEAPON_STOP3K | 951 | 5898 | 1089590.65 | 1145.73 | 36.88 | -5356.25 | 20752.7 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | BANKNIFTY | WEAPON_ONLY | 955 | 3506 | 301554.3 | 315.76 | 56.85 | -7584.3 | 34321.9 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | NIFTY | BREAKOUT_ONLY | 950 | 2513 | 269657.05 | 283.85 | 8.52 | -1466.03 | 5871.09 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | NIFTY | BREAKOUT_PLUS_WEAPON_NO_STOP | 950 | 6183 | 328202.15 | 345.48 | 34.64 | -5390.63 | 7750.52 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | NIFTY | BREAKOUT_PLUS_WEAPON_STOP3K | 950 | 6180 | 329702.35 | 347.06 | 34.66 | -3890.43 | 6250.32 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | NIFTY | WEAPON_ONLY | 954 | 3670 | 58545.1 | 61.37 | 52.53 | -3924.6 | 22127.5 |
| Zenodo NIFTY options 2017–2020 | NIFTY | BREAKOUT_ONLY | 685 | 321 | -78490.03 | -114.58 | 13.4 | -15893.31 | 91251.59 |

## Reference-only AGGREGATE rows

| Source | Instrument/Stock | Variant | Valid days | Trades | Net ₹ | Per valid day ₹ | Win % | Worst day ₹ | Max DD ₹ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| HF stock options 1-minute | AGGREGATE — AXISBANK, HDFCBANK, ICICIBANK, INFY, KOTAKBANK, LT, RELIANCE, SBIN, TATASTEEL, TCS, WIPRO | BREAKOUT_ONLY | 833 | 12636 | 96167.47 | 115.45 | 4.44 | -5767.71 | 68036.35 |
| HF stock options 1-minute | AGGREGATE — AXISBANK, HDFCBANK, ICICIBANK, INFY, KOTAKBANK, LT, RELIANCE, SBIN, TATASTEEL, TCS, WIPRO | BREAKOUT_PLUS_WEAPON_NO_STOP | 833 | 22840 | 644003.57 | 773.11 | 25.5 | -8009.75 | 38834.91 |
| HF stock options 1-minute | AGGREGATE — AXISBANK, HDFCBANK, ICICIBANK, INFY, KOTAKBANK, LT, RELIANCE, SBIN, TATASTEEL, TCS, WIPRO | BREAKOUT_PLUS_WEAPON_STOP3K | 833 | 22793 | 638436.22 | 766.43 | 25.47 | -7525.25 | 37035.03 |
| HF stock options 1-minute | AGGREGATE — AXISBANK, HDFCBANK, ICICIBANK, INFY, KOTAKBANK, LT, RELIANCE, SBIN, TATASTEEL, TCS, WIPRO | WEAPON_ONLY | 833 | 10204 | 547836.1 | 657.67 | 51.59 | -10236.06 | 13162.13 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | AGGREGATE — BANKNIFTY, NIFTY | BREAKOUT_ONLY | 1000 | 4983 | 1062815.39 | 1062.82 | 8.59 | -4283.16 | 21847.58 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | AGGREGATE — BANKNIFTY, NIFTY | BREAKOUT_PLUS_WEAPON_NO_STOP | 1000 | 12159 | 1422914.79 | 1422.91 | 35.77 | -12264.16 | 24970.13 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | AGGREGATE — BANKNIFTY, NIFTY | BREAKOUT_PLUS_WEAPON_STOP3K | 1000 | 12078 | 1419293.0 | 1419.29 | 35.74 | -6981.06 | 23898.17 |
| Kaggle NIFTY+BANKNIFTY 2020–2024 | AGGREGATE — BANKNIFTY, NIFTY | WEAPON_ONLY | 1004 | 7176 | 360099.4 | 358.66 | 54.64 | -9774.7 | 48158.7 |

Aggregates use unique calendar days across entities. HF stock aggregate covers only the 11 symbols with committed logs; it is not a 210-stock result.

## Exact data gaps and coverage counts

- HF stock options manifest: 210 symbols; 11 have committed reference logs; **199 NOT_RUN**.
- HF index options: NIFTY 267 expiry files, BANKNIFTY 62, SENSEX 148; all 3 instruments **NOT_RUN** for exact fresh backtest. CC-BY-NC-4.0 educational/partial-data caveat applies.
- Zenodo reference log: 685 valid non-king days; 92 invalid = 62 `nospot` + 30 `thin`; weapon log unavailable.
- Dhan SENSEX reference log: 696 valid non-king days; actual coverage starts 2023-05-15; early SENSEX options through 2023-05-14 remain missing; weapon log unavailable.
- Dhan NIFTY reference log: breakout 978 valid + 4 invalid; weapon 982 valid; combined valid-day intersection 978.
- Kaggle reference log: NIFTY breakout 950 valid + 4 invalid, weapon 954 valid; BANKNIFTY breakout 951 valid + 4 invalid, weapon 955 valid.
- HF stock weapon logs have 1,069 component-day unknown king classifications; those days are excluded from weapon/combined reference metrics and counted in the CSV.
- EOD datasets, YouTube and exp403 were excluded as requested. No Kaggle token, broker key, cookie, HAR or secret was read or committed.

## Verification

- Kaggle max-3 re-analysis exactly matched all 5,014 exp464 BASE-NK trades on identical dates.
- Dhan max-3 truncation matched 941/941 daily BASE totals exactly.
- SENSEX max-3 truncation matched 669/669 daily BASE totals exactly.
- HF stock weapon reference matched committed non-king h15 net 547,836.1 (rounded committed result 547,836).
- Fresh BANKNIFTY 2023 smoke test processed 2 days before the full resume-safe run; all 193 scheduled valid days completed with 0 errors.
- Raw monthly files were size and Git blob-hash verified before use; raw gzip files were not duplicated into extracted CSVs.

## Reproduce

```bash
python3 bot2/harness/non_king_log_reanalysis.py
python3 bot2/harness/non_king_banknifty_2023_fresh.py --limit 2
python3 bot2/harness/non_king_banknifty_2023_fresh.py
```

Outputs: `consolidated_report.csv`, `results.json`, `progress.jsonl`, `validation.json`, and `banknifty_2023_fresh/`.

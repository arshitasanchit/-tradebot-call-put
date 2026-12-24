# Options-lab expiry-put — exact backtest results

## Scope

Candidate **#1: options-lab expiry-put, 0.75% OTM**. Ye ek independent standard-library reimplementation hai; external options-lab code copy NAHI kiya. Original code links `README.md` mein hain.

## Exact rules implemented

- Entry: NIFTY expiry day, **11:00 IST**, snapshot at/before 11:00.
- Forward: median of the 10 nearest strikes of `K + CE - PE` (put-call parity from options, not futures).
- Strike: nearest listed strike to `F × 0.9925`; ties break to lower strike.
- Credit: selected PE close in the 11:00 snapshot.
- Settlement: mean of parity forwards computed per minute in **15:00–15:30 IST**.
- Position: one naked short put, held to cash settlement, never bought back.
- Lot: OI chain inference first, dated NSE lot table fallback. No guessed lot sizes.
- Costs: options-lab **quoted sell-to-settle** model. Spread is an assumption, not observed broker quotes.

## Data coverage

| Year | Source | Calendar expiry days | Usable sessions | Trades | Note |
|---|---|---:|---:|---:|---|
| 2017 | Zenodo | 12 | 12 | 11 | Monthly only; 1 thin settlement-window skip |
| 2018 | Zenodo | 12 | 11 | 11 | 2018-01-25 has no matching expiry contract |
| 2019 | Zenodo | 47 | 12 | 12 | Only monthly expiry contracts; weekly sessions unavailable |
| 2020 | Kaggle | 53 | 53 | 53 | Full chain; OI lot inferred |
| 2021 | Kaggle | 52 | 52 | 52 | Full chain; OI lot inferred |
| 2022 | Kaggle | 51 | 51 | 51 | Full chain; OI lot inferred |
| 2023 | Kaggle | 52 | 52 | 52 | Full chain; OI lot inferred |
| 2024 | Kaggle | 49 | 41 | 41 | Jan–Oct only; Nov–Dec data missing |
| 2025 | HF + Dhan | 53 | 53 | 53 | Union of available sources |
| 2026 | HF + Dhan | 50 | 40 | 33 | 7 skipped for missing expiry-day rows; 10 calendar days have no source |

## Aggregate results

### Index points — 2017–2026

- **369 trades, 343 wins / 26 losses, 92.95% WR**
- Net **+1,607.87 index points**
- Max drawdown **306.18 points**
- Worst trade **−221.48 points**
- Profit factor **2.0639**

### Rupee — 2020–2026

- **335 trades, 310 wins / 25 losses, 92.54% WR**
- Net **+₹83,709.49**
- Max drawdown **₹17,298.38**
- Worst trade **−₹11,800.90**
- Profit factor **1.9493**

Rupee aggregate excludes 2017–2019 because Zenodo has no OI lot field; those years are index-point only.

## Year-wise results

| Year | Index WR | Index net (points) | Rupee WR | Rupee net (₹) |
|---|---:|---:|---:|---:|
| 2017 | 90.91% | +12.17 | — | — |
| 2018 | 90.91% | +52.51 | — | — |
| 2019 | 91.67% | +0.56 | — | — |
| 2020 | 88.68% | +316.64 | 84.91% | +21,172.44 |
| 2021 | 92.31% | +327.85 | 92.31% | +19,009.14 |
| 2022 | 88.24% | −120.73 | 88.24% | −8,038.87 |
| 2023 | 98.08% | +193.35 | 98.08% | +7,741.59 |
| 2024 | 95.12% | +303.97 | 95.12% | +9,705.78 |
| 2025 | 100.00% | +409.50 | 100.00% | +28,302.27 |
| 2026 | 87.88% | +112.03 | 87.88% | +5,817.13 |

## Sealed holdout — last 30 sessions

Holdout window: **2026-01-27 to 2026-12-01**.

| Metric | Train | Holdout |
|---|---:|---:|
| Index trades | 339 | 30 |
| Index WR | 93.51% | 86.67% |
| Index net | +1,504.63 points | +103.23 points |
| Rupee trades | 305 | 30 |
| Rupee WR | 93.11% | 86.67% |
| Rupee net | +₹78,342.57 | +₹5,366.92 |
| Rupee max DD | ₹17,298.38 | ₹15,779.18 |
| Rupee worst trade | −₹11,800.90 | −₹7,483.83 |

## Conclusion and caveats

- Strategy is **regime-dependent**: 2022 was net negative; 2025 shows 100% WR, but the 2026 holdout WR is lower.
- Data gaps are explicit: Zenodo monthly-only/no-OI, 2024 Nov–Dec missing, 2026 has 10 unavailable expiry days, and 7 HF files lacked expiry-day rows and were skipped.
- Quoted spread/costs are modelled, not real broker quotes. Live margin, true bid-ask, and broker force-close behaviour are unmeasured.
- These are historical backtests, not live-trading proof or guaranteed profit.

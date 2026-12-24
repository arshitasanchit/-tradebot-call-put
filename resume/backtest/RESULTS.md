# Backtest results — NIFTY expiry-day short put

Ye results current reproduction ke hain: **zero transaction costs**, explicit settlement assumptions, 2020–2024. Ye small-sample / in-sample results hain; guaranteed profit ya live performance proof nahi hai.

Max drawdown **date-sorted trade sequence** par compute kiya gaya hai. Included per-year result JSON files bhi chronological order mein hain.

## Aggregate 2020–2024

| Variant | Trades | Wins / Losses | Win rate | Net P&L | Max drawdown | Worst trade |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 249 | 228 / 21 | 91.57% | +₹47,286.25 | ₹13,390.00 | −₹11,402.50 |
| 15:00 exit | 249 | 224 / 25 | 89.96% | +₹43,538.75 | ₹12,435.00 | −₹10,690.00 |
| 5× premium stop | 249 | 214 / 35 | 85.94% | +₹42,326.25 | ₹11,017.50 | −₹7,730.00 |

Machine-readable aggregate: `results/aggregate.json`.

## Position sizing — baseline

Scaling baseline P&L by position-size fraction; win rate unchanged.

| Scale | Trades | Win rate | Net P&L | Max drawdown | Worst trade |
|---:|---:|---:|---:|---:|---:|
| 1.00× | 249 | 91.57% | +₹47,286.25 | ₹13,390.00 | −₹11,402.50 |
| 0.50× | 249 | 91.57% | +₹23,643.13 | ₹6,695.00 | −₹5,701.25 |
| 0.25× | 249 | 91.57% | +₹11,821.56 | ₹3,347.50 | −₹2,850.62 |

## Year-wise baseline

| Year | Trades | Wins / Losses | Win rate | Net P&L | Max drawdown | Worst trade |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 53 | 47 / 6 | 88.68% | +₹18,530.00 | ₹11,975.00 | −₹8,170.00 |
| 2021 | 52 | 48 / 4 | 92.31% | +₹12,880.00 | ₹6,465.00 | −₹6,465.00 |
| 2022 | 51 | 45 / 6 | 88.24% | −₹1,802.50 | ₹13,390.00 | −₹11,402.50 |
| 2023 | 52 | 50 / 2 | 96.15% | +₹8,940.00 | ₹1,155.00 | −₹1,155.00 |
| 2024 | 41 | 38 / 3 | 92.68% | +₹8,738.75 | ₹2,331.25 | −₹2,225.00 |

## Year-wise variants

| Year | Variant | Wins / Losses | Win rate | Net P&L | Max drawdown |
|---|---|---:|---:|---:|---:|
| 2020 | Baseline | 47 / 6 | 88.68% | +₹18,530.00 | ₹11,975.00 |
| 2020 | 15:00 exit | 48 / 5 | 90.57% | +₹18,945.00 | ₹8,222.50 |
| 2020 | 5× stop | 46 / 7 | 86.79% | +₹29,387.50 | ₹2,642.50 |
| 2021 | Baseline | 48 / 4 | 92.31% | +₹12,880.00 | ₹6,465.00 |
| 2021 | 15:00 exit | 47 / 5 | 90.38% | +₹10,857.50 | ₹8,380.00 |
| 2021 | 5× stop | 46 / 6 | 88.46% | +₹13,277.50 | ₹3,517.50 |
| 2022 | Baseline | 45 / 6 | 88.24% | −₹1,802.50 | ₹13,390.00 |
| 2022 | 15:00 exit | 43 / 8 | 84.31% | −₹1,225.00 | ₹12,435.00 |
| 2022 | 5× stop | 40 / 11 | 78.43% | −₹6,045.00 | ₹11,017.50 |
| 2023 | Baseline | 50 / 2 | 96.15% | +₹8,940.00 | ₹1,155.00 |
| 2023 | 15:00 exit | 48 / 4 | 92.31% | +₹6,172.50 | ₹1,295.00 |
| 2023 | 5× stop | 47 / 5 | 90.38% | +₹3,812.50 | ₹3,062.50 |
| 2024 | Baseline | 38 / 3 | 92.68% | +₹8,738.75 | ₹2,331.25 |
| 2024 | 15:00 exit | 38 / 3 | 92.68% | +₹8,788.75 | ₹1,602.50 |
| 2024 | 5× stop | 35 / 6 | 85.37% | +₹1,893.75 | ₹5,303.75 |

## Conclusion

- Koi tested stop-loss universal improvement nahi deta.
- 2022 baseline negative tha; tested variants us year ko positive nahi kar paye.
- 2023 baseline best tha; stops worse the.
- Position sizing drawdown reduce karne ka cleanest lever hai bina win rate change kiye.
- Next logical validation: **2025 Dhan rolling data**. Uska format Kaggle CSV files se different hai; existing parser blindly reuse mat karna.

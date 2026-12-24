# Candidate #3 — weekly ATR-band strangle

## Status

Independent, bounded rerun completed for **2021-10-01 through 2024-10-31**. This is not a full 2021–2026 reproduction and is not live-trading proof.

The original source is [weekly-atr-band-strangle](https://github.com/sachin80d/all-common-nifty-strategy-backtests/tree/main/strategies/weekly-atr-band-strangle). The original trade log contains **241 trades** over 2021-10-01 through 2026-09-30. The independent run stops at 2024-10-31 because genuine NIFTY F1 futures were restored only through that date. Missing later futures were not replaced with spot, synthetic rolls, or estimated ATR.

## Independent aggregate

| Metric | Result |
|---|---:|
| Trades | 159 |
| Wins / losses | 131 / 28 |
| Win rate | 82.39% |
| Net P&L | +₹42,358.38 |
| Mean / median trade | ₹266.40 / ₹516.88 |
| Worst trade | −₹3,716.25 |
| Max drawdown | ₹4,107.50 |
| Gross P&L | ₹59,466.87 |
| Slippage | ₹1,908.00 |
| Brokerage | ₹15,009.60 |
| Taxes | ₹190.89 |
| Profit factor | 1.9668 |
| Exit mix | 131 expiry; 23 stop 2.5x; 5 stop 3x |
| Estimated expiry exits | 0 |

One candidate week was skipped fail-closed: **2022-02-25**, because the independent previous VIX close was **31.98 > MAX_VIX 30**.

## Year-wise independent results

| Year | Trades (W/L) | WR | Net P&L | Max DD | Worst trade |
|---|---:|---:|---:|---:|---:|
| 2021 | 13 (10/3) | 76.92% | +₹2,793.00 | ₹2,781.82 | −₹1,703.49 |
| 2022 | 51 (43/8) | 84.31% | +₹18,075.70 | ₹3,489.02 | −₹1,929.24 |
| 2023 | 52 (42/10) | 80.77% | +₹8,251.78 | ₹2,712.74 | −₹1,933.04 |
| 2024 through October | 43 (36/7) | 83.72% | +₹13,237.90 | ₹3,716.25 | −₹3,716.25 |
| **Total** | **159 (131/28)** | **82.39%** | **+₹42,358.38** | **₹4,107.50** | **−₹3,716.25** |

## Original log comparison

Original full log, recomputed from the committed CSV:

- **241 trades; 195 wins / 46 losses; 80.91% WR**
- Net **+₹39,348.16**; mean ₹163.27; median ₹597.84
- Worst trade **−₹19,206.64**; max drawdown **₹29,102.44**
- Exit mix: 195 expiry; 38 stop 2.5x; 8 stop 3x

Original log restricted to the independent period (2021-10-01 through 2024-10-31):

- **159 trades; 131 wins / 28 losses; 82.39% WR**
- Net **+₹36,570.08**; max drawdown **₹7,766.41**; worst trade **−₹7,766.41**

Common-date comparison (**156 dates**):

| Side | Trades | WR | Net P&L | Max DD | Worst |
|---|---:|---:|---:|---:|---:|
| Independent | 156 | 82.69% | +₹41,839.77 | ₹4,475.05 | −₹3,716.25 |
| Original | 156 | 82.69% | +₹36,893.69 | ₹7,766.41 | −₹7,766.41 |
| Difference | — | — | **+₹4,946.08** | — | — |

The independent-only dates are `2021-11-01`, `2021-12-31`, and `2023-06-30`. The original-only dates are `2021-10-29`, `2022-01-03`, and `2023-06-28`. Some of these reflect different available contract calendars or strategy skips; they are not silently treated as matched trades.

## Why the rerun is not byte-identical

- **120 of 156 common-date net P&Ls match exactly.** The remaining differences are retained in the trade-level evidence.
- The independent futures ATR uses the restored Kaggle F1 series with the source's 09:15–15:29 session filter. It closely tracks the original ATR but differs on some weeks.
- The independent VIX is a public daily OHLC series decoded from `average-developer/stocks-INDIAVIX-1D-candles`, checked against an NSE-derived Kaggle series. It is **not** the original lake's intraday India VIX series. VIX differences change some 2.5x/3.0x stop decisions.
- HF option files are hash-verified and matched the sampled original entry prices and parity forward exactly. Some HF chains have missing strikes or different prints; those differences can change the Black-76 delta-floor strike and subsequent P&L.
- No missing futures, VIX values, option strikes, or prices were fabricated. The source's out-of-band OTM expiry fallback was implemented, but this independent run used **zero estimated expiry exits**.

## Instrument and capital

- **Instrument:** NIFTY 50 weekly index options.
- **Position:** two short legs only — short CE and short PE; `WING_STRIKES=0` (no wings).
- **Backtest quantity:** fixed **65** units, one lot in the original log.
- **Source capital field:** approximate full option-selling margin **₹1,40,000 per lot** at NIFTY around 25,000.
- The source `Config` also contains approximate constants of ₹75,000 pre-2025 and ₹120,000 in 2025; those constants were not used in the original P&L calculation.
- **₹5,000–₹15,000 cannot trade one lot under these assumptions.** A practical capital figure must cover the applicable exchange/broker margin plus a loss buffer; this report is not a recommendation to trade.

## Verification

From the resume repository root:

```bash
python3 backtest/weekly_strangle/aggregate_results.py
```

Expected final line:

```text
VERIFIED: stored summaries, skips, and common-date metrics match
```

The aggregator recomputes the independent aggregate, original full log, original-period subset, common-date comparison, year-wise metrics, drawdowns, costs, exit mix, and skips from the stored evidence.

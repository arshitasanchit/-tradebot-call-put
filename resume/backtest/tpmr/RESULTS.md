# Candidate #4 — Nifty-Algo-Engine TPMR

## Verification status

**Independent source-code rerun completed on the named public NIFTY 1-minute dataset.** The rerun used the source backtest unchanged and the research cutoff of **2026-11-06**.

- Data validation: **888,302 unique regular-session bars**, 2017-04-03 09:15 through 2026-11-06 15:29; zero duplicate timestamps in the research window.
- The compact rerun trade log is **byte-identical** to the original 153-trade log.
- The rerun `backtest_summary.json` is **identical** to the original summary JSON.
- This is exact reproduction on public data, **not live-trading proof**.

## Overall result

| Metric | Result |
|---|---:|
| Trades | 153 |
| Wins / losses | 111 / 42 |
| Win rate | 72.55% (source rounded: 72.5%) |
| Net P&L | **+6,059.72802 points** |
| Net P&L at 65 units | **+₹393,882.32 per lot** |
| Profit factor | 1.5692 (source rounded: 1.57) |
| Mean / median trade | 39.6061 / 80.9270 points |
| Worst trade | −1,120.0604 points / −₹72,803.92 |
| Max drawdown | 1,931.6973 points / ₹125,560.32 per lot |
| Exit mix | 150 target exits; 3 time exits; 0 disaster stops |
| In-sample 2017–2022 | 92 trades; 70.65% WR; PF 1.5127 |
| Out-of-sample 2023+ | 61 trades; 75.41% WR; PF 1.6241; +₹219,271.96 |

The source backtest implements its cost as **0.0004 × entry price in index points per trade**. Rupee figures above multiply index-point P&L by the source's fixed **65-unit lot**.

## Year-wise results

Year-wise drawdown is calculated from cumulative closed-trade P&L reset at the start of each entry year, with initial equity peak zero. Rupee values use 65 units.

| Entry year | Trades (W/L) | WR | Net points | Net P&L | Max DD | Worst trade |
|---|---:|---:|---:|---:|---:|---:|
| 2017 | 11 (7/4) | 63.64% | −317.10548 | −₹20,611.86 | ₹50,065.90 | −₹18,297.85 |
| 2018 | 18 (11/7) | 61.11% | −132.09052 | −₹8,585.88 | ₹23,919.75 | −₹22,265.70 |
| 2019 | 19 (13/6) | 68.42% | +57.62092 | +₹3,745.36 | ₹34,141.40 | −₹32,711.56 |
| 2020 | 11 (11/0) | 100.00% | +1,579.50452 | +₹102,667.79 | ₹0.00 | +₹62.55 |
| 2021 | 18 (14/4) | 77.78% | +1,727.54198 | +₹112,290.23 | ₹68,637.68 | −₹52,769.64 |
| 2022 | 15 (9/6) | 60.00% | −229.15824 | −₹14,895.29 | ₹43,764.92 | −₹32,867.70 |
| 2023 | 16 (13/3) | 81.25% | +475.09500 | +₹30,881.18 | ₹67,662.84 | −₹40,733.28 |
| 2024 | 20 (16/4) | 80.00% | +2,194.22872 | +₹142,624.87 | ₹67,779.87 | −₹67,779.87 |
| 2025 | 18 (13/5) | 72.22% | +810.28182 | +₹52,668.32 | ₹72,803.92 | −₹72,803.92 |
| 2026 through November cutoff | 7 (4/3) | 57.14% | −106.19070 | −₹6,902.40 | ₹19,947.55 | −₹19,947.55 |
| **Total** | **153 (111/42)** | **72.55%** | **+6,059.72802** | **+₹393,882.32** | **₹125,560.32** | **−₹72,803.92** |

## Starting capital and instrument

- **Signal instrument:** NIFTY 50 index.
- **Source execution choices:** NIFTY futures or deep-ITM options. The source does not model futures basis, rollover, or option premium P&L; the verified rupee figures are index points × 65 units.
- **Risk-based capital estimate:** the source research identifies approximately **₹1.26 lakh max drawdown per lot** and recommends at least **2× that**, or approximately **₹2.51 lakh per lot** (computed: **₹251,120.65**), plus exchange/broker margin and a loss buffer.
- The source's `capital_per_trade=100000` is a paper-notional setting, not sufficient actual futures risk capital.
- **Exact exchange/broker minimum margin is not supplied by the source and was not invented.** ₹5,000–₹15,000 cannot trade one NIFTY futures lot; practical capital must cover the applicable margin plus the risk buffer above.

## Data cutoff note

The research dataset was explicitly filtered to **2026-11-06 15:29:59**. A preliminary run with all of November produced two additional later trades; those were excluded because they are outside the stated research window. The final 153-trade log and summary match the original exactly.

## Verification

From the resume repository root:

```bash
python3 backtest/tpmr/aggregate_results.py
```

Expected final line:

```text
VERIFIED: exact trade log, summary, year-wise metrics, and risk calculations match
```

The aggregator checks byte-identical compact trades, identical summary JSON, overall and year-wise source metrics, in-sample/out-of-sample metrics, and rupee risk calculations.

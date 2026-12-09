# exp313 VISUAL SWEEP - Book 4: kissell_science_algotrading (Robert Kissell - Science of Algorithmic Trading, Academic Press)

NOTE: vector-drawn figures (only 3 embedded raster images) -> PAGE-RENDER pipeline
(127 heavy pages >20 drawings, 4-up page sheets at 110dpi, 32 sheets).
Status: sheets 00-12 done (48/127 pages), 20 sheets remaining.

## Findings (sheets 00-12)

- p24 F1.1: NYSE consolidated volume 2000-2012 — structural market change era.
- p25 F1.2: NYSE Floor % vs NYSE Group % — floor death, electronic shift.
- p26 F1.3/F1.4: AVERAGE TRADE SIZE decline (decimalization) by market (NYSE/NASDAQ/ETF/ARCA). Lesson: order completion harder — slicing needed.
- p27 F1.5/F1.6: volume vs trade size + trade size distribution.
- p29 F1.8: program trading % of volume 2000-2012.
- p30 F1.9: ALGO TRADING % of volume 2003-2012: 15% -> 85%. Lesson: algo dominance.
- p31 F1.10: volumes by participant stacked bars (Asset Mgr/Retail/HF-Quant/Market Making/HFT-Rebate) 2003-2012.
- p38, p49, p69, p70-71, p76: context/table pages.
- p49 F1.12: algorithm usage evolution by type (VWAP/TWAP, Arrival Price, Liquidity, Volume, Passive) 2003-2012.
- p69 F1.13: EFFICIENT TRADING FRONTIER (Almgren-Chriss) — market impact vs timing risk, points A (high cost/low risk) B (medium) C (low cost/high risk). Lesson: the book's core tradeoff — THE execution framework.
- p77: cost estimation studies tables; venue pricing rules; Specialist vs DMM comparison.
- p79: NASDAQ Select Market Maker requirements (ADV tiers).
- p82: volume share bars large-cap vs small-cap by exchange (NYSE 20%/NASDAQ 18%/ARCA 13%/BATS 10%... vs NASDAQ 32%/NYSE 31%...).
- p84 T2.9: daily volume stats (ADV/median/stdev/skew/kurtosis/CoV) — volume skewness ~4x, fat right tail. Lesson: volume uncertainty is extreme.
- p89: INTRADAY VOLUME PROFILES (large/small/market-cap/exchange) — U-shape, open higher & persists longer; small-cap vol higher.
- p90: INTRADAY VOLATILITY PROFILES — open volatility elevated, close reduced by transparent closing auction. NYSE DMM lowers opening spreads.
- p91: coefficient of variation profiles.
- p97: crash/bubble chapter intro — "crashes are recurrent, be prepared".
- p100-101: FLASH CRASH May 6 2010 tables + intraday volume patterns — volumes 200% (large cap) / 183% (small cap) of average; price collapse & rebound intraday.
- p102 F2.11: major market crashes comparison chart.
- p113, p149: TCA cost classification tables — VISIBLE (commission, fees, rebates, spreads, taxes) vs HIDDEN (delay cost, price appreciation, market impact, timing risk, opportunity cost). Lesson: hidden costs dominate — the book's cost taxonomy.
- p151 F4.1: market impact price trajectories for buy/sell orders — temporary vs permanent impact picture.
- p153 F4.2/F4.3: supply-demand equilibrium shift + TEMPORARY IMPACT DECAY functions (fast/medium/slow exponential). Lesson: impact decays — speed cost.
- p157 F4.4/F4.5: impact trajectories (temporary/permanent/disguised) + temporary impact as function of POV rate.
- p169 F5.1: LARGE-CAP COST REGRESSIONS — cost vs size (%ADV), volatility, POV rate, price, each with equation + R². Lesson: empirically fit cost factors.
- p190 F5.3/F5.4: cost vs log market cap (y=-2.9295x+35.838, R²=0.696) + cost vs spreads (weak, R²=0.13).
- p192: I-STAR MODEL formulation: I* = a1*(Size/ADV)^a2 * sigma^a3. Lesson: Kissell's market impact model core.
- p198-203: I-Star parameter estimation chapter — non-linear least squares, factor correlation matrix (independence requirement), PARAMETER SENSITIVITY graphs (R² sensitivity to a1-a4, b1). Lesson: model validation discipline.
- p204 F5.7: estimated cost curves by POV rate (10/20/40%) — concave cost-size.
- p205 T5.6: cost grid table by %ADV x POV rate — pre-trade cost table.
- p206 F5.8: model validation quad — actual vs estimated, error, Z-SCORE error analysis. Lesson: TCA feedback loop.

## Torch notes (so far)
- Hidden costs (delay, impact, timing risk, opportunity) are where losses hide — visible commission/spread is the small part.
- Efficient trading frontier: every execution = impact-vs-risk tradeoff; no free speed.
- Flash crash volume evidence (2x normal) — liquidity evaporates asymmetrically; size down in stress.
- I-Star concavity: cost grows sublinearly with size but superlinearly with urgency (POV).
- Model validation loop (z-score error analysis) — never trust an unvalidated cost model.

## Remaining
- Sheets 13-31 (79 pages): MI model continuation, timing risk, algos (VWAP/TWAP/POV/IS), dark pools, portfolio management chapters.

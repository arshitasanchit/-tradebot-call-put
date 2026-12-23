# exp313 VISUAL SWEEP - Book 4: kissell_science_algotrading (Robert Kissell - Science of Algorithmic Trading, Academic Press)

NOTE: vector-drawn figures (only 3 embedded raster images) -> PAGE-RENDER pipeline
(127 heavy pages >20 drawings, 4-up page sheets at 110dpi, 32 sheets).
Status: **COMPLETE - all 32 sheets, 127/127 heavy pages visually analyzed**.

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

## Findings (sheets 13-31)

- p209 T5.7: stock-specific error analysis — error negatively related to mktcap/price, positively to spreads/beta/TE. Lesson: cost model errors cluster in small/spread-wide/high-TE stocks.
- p213 F6.1: log vs % change — diverge beyond +-10%.
- p218 F6.2: volatility/correlation/dispersion 2000-2012 + SPX daily change — vol-corr-dispersion trio.
- p226: VIX implied vs SPX realized + avg ratio — implied premium.
- p228-230: RMSE & RMZSE equations; volatility model horse race (HMA, HMA-VIX, EWMA, GARCH) outlier bars for SP500 & R2000. Lesson: vol model choice matters; HMA-VIX fewer outliers.
- p235: FALSE COVARIANCE schematics — false negative/positive price movement pairs (Stocks A-D). Torch: historical covariance can show relationships that do not exist.
- p238: covariance matrix estimation needs 10+ years for 500 stocks — impractical; factor models required.
- p242-250: factor independence transforms; single/multi-index models; PCA eigenvalue decomposition equations.
- p253 F6.9: eigenvalue explanatory power (100-stock portfolio) — cumulative variance explained curve.
- p258-265: POV/trade-rate/volume-time strategy equations; TIMING RISK derivation (price vol + volume variance + parameter error).
- p267 T7.1: MI parameters by strategy (POV vs trade rate vs schedule; all/large/small samples) — R² nearly equivalent POV vs rate.
- p270-275: ARMA daily volume forecasting — error reduction 17% (large) / 21% (small) vs 30-day ADV. Lesson: naive ADV is a weak forecast.
- p278 F7.5: monthly volume seasonality bars 2002-2011.
- p281: volume-price inverse relationship note; short-term risk models.
- p284 F7.7: TRAJECTORY STRATEGIES A1-A4 — impact vs timing risk tradeoff visualized per strategy.
- p287-308: algorithmic decision framework chapters — Best Execution Strategy must align with investment objective; benchmarks (arrival/historical/future); index managers use closing price to minimize tracking error.
- p296: EFFICIENT TRADING FRONTIER with strategies (a)-(d) — cost/impact/risk per strategy choice.
- p314 F8.5: Z-SCORE RE-OPTIMIZATION — trading rate adapts to price movement in real time. Lesson: adaptive execution.
- p317: TRADER'S DILEMMA formulation — cost vs risk at specified risk aversion.
- p320-329: portfolio algorithms — one-sided optimization, covariance adjustment, objective simplification (omitting permanent impact), trade-rate optimization.
- p332 F9.1: OPTIMIZER SOLUTION TIME by technique vs portfolio size — quadratic optimizer practical only to ~100 stocks. Lesson: optimizer scalability limit.
- p335-344: AIM/PIM portfolio trading; max trading opportunity; residual risk curve; program-block decomposition (min-max residual risk).
- p350-356: portfolio construction with transaction costs — constraint matrices; PM and trader goal alignment.
- p359 F10.2: UTILITY CURVES (U1-U3) on efficient investment frontier — optimal portfolio = highest utility curve intersecting frontier.
- p362 F10.4: investment frontier + trading frontier overlay (portfolios A1, x, y, z) — cost-adjusted frontier inversion.
- p365 F10.5: INDIFFERENCE CURVES intersecting trading frontier — single strategy x maximizes investor utility (VWAP shown). Lesson: Kissell's unified investment+execution selection.
- p374-380: chapter conclusions; alpha capture, investment capacity, back-testing intro.
- p389 T11.2: pre-trade of pre-trades regression table (ln(a1), a2-a4, R², F-stat).
- p395 F11.2: MARKET IMPACT vs DOLLAR INVESTMENT (SP500 vs R2000 curves) — investment capacity by stock class.
- p398 F11.5: cost to liquidate each position, $100mm 100-stock small-cap portfolio — highly uneven liquidation costs.
- p401: acquisition vs liquidation cost asymmetry; strategy must be specified.
- p404: MI factor scores as screening tool.
- p410: ALPHA CAPTURE PROCESS chart (cost vs days) + trade characteristics tables — alpha decay vs cost tradeoff. Lesson: net profit = alpha - total cost; time is a cost.
- p416-425: COST INDEX 2012 (large/small cap, VWAP 10% ADV); real-time cost index from buying/selling pressure imbalance; AAPL daily cost index + imbalance %ADV chart. Lesson: costs are time-varying; measure market state before trading.

## Torch notes (final)
- False covariance warning (p235): historical correlation can be spurious — validate before risking capital.
- Optimizer scalability cliff (~100 stocks quadratic) — computational constraints shape strategy.
- Alpha decay vs cost (alpha capture): waiting costs money; net profit accounting must include time.
- Cost index time-variation: same trade costs different amounts on different days — market-state awareness.
- Liquidation cost unevenness: portfolio risk must be computed per-position, not just aggregate.
- Z-score re-optimization: adapt execution to realized price movement (regret minimization).

## BOOK 4 VISUAL SWEEP: COMPLETE (127/127 pages, 32 sheets)
Next: Book 5 (ghosh_low_latency_cpp) — likely vector-heavy, check pipeline.

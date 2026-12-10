# exp313 READ NOTES — unknown_4c703736 (ADDENDUM BOOK 58)

**Item**: Chan, Ernest P. — "Quantitative Trading: How to Build Your Own Algorithmic Trading Business" (Wiley 2009, ~186pp + MATLAB appendix)
**Status**: READ_COMPLETE zero-miss (7,702 lines; stride pass Ch1-8 + appendix)
**Identity resolved**: stem unknown_4c703736 = 4c7037365a4bf1623734c1c899baed7855061ace_copy.pdf from Drive books.zip

## TORCH (baking-round fuel)

- #58-1 Manual intervention degrades quant systems ("the more you manually interfere, the worse it performs") — despair AND greed both → overleveraging. Golden rule: keep portfolio size controlled at ALL times.
- #58-2 Chan's own blowups: added $100M to a 6-month-old strategy (greed) → lost $1M; XLE-CL spread averaging-into-loss (despair) → six-figure loss, spread reverted after exit. Averaging into a losing mean-reversion trade = classic ruin path.
- #58-3 Strategy idea scarcity is a MYTH: ideas are everywhere (papers, forums, books); the bottlenecks are (a) distinguishing good vs bad strategy pre-backtest, (b) rigorous backtest, (c) execution infra.
- #58-4 CAPACITY concept: amount of equity a strategy can generate good returns on. "Far, far easier to generate high Sharpe on small equity" = THE reason independent traders outperform megafunds (2007 quant quake: big funds lost billions, indies thrived). Indie structural edges: small capacity fits, no constraint politics, niche strategies.
- #58-5 Backtest pitfall trinity: survivorship bias (needs point-in-time data; cheap data has it), data-snooping bias (simple models survive better), look-ahead bias (lag1 discipline).
- #58-6 Train/test split mandatory (252d train / rest test in GLD-GDX example); optimize on train only; z-score entry ±2σ, exit within ±1σ on regression hedge ratio.
- #58-7 Holding-period ↔ data-frequency match: shorter holding period → higher Sharpe typically (more samples/yr); momentum at low freq, mean-reversion at high freq work best.
- #58-8 Kelly formula: f* = m/σ² for continuous returns; trade at HALF-Kelly; then cap by worst historical one-period loss: max leverage = tolerable one-period dd / max historical one-period loss. Black Monday example: 20.47% one-day loss → even half-Kelly (1.26x) too big if you tolerate 20%.
- #58-9 Fat tails: Gaussian Kelly overstates safe leverage; "black swan" events at far higher frequency than bell curve; Wittgenstein on unknowables: models must be silent.
- #58-10 STOP-LOSS debate (engine-critical): stop-loss realizes catastrophic loss in discontinuous markets; beneficial ONLY in momentum regimes; HARMFUL in mean-reversion regimes (exits at worst point, loss would have been recouped). Best: derive exits from the ENTRY MODEL ITSELF — reverse-signal exit; no arbitrary stop price = no extra data-snooping parameter. Reversal models never recommend stops (they recommend profit caps/target prices).
- #58-11 News-driven moves = momentum regime → "don't stand in front of a freight train"; regime detection decides stop vs no-stop.
- #58-12 Seasonal/calendar effects (January effect etc.): equity seasonality decayed with popularity; commodity futures seasonality persists.
- #58-13 Strategy decay is a LAW: strategies lose potency as others catch on; regime upheavals kill strategies ~once a decade; perpetual R&D pipeline required. As long as markets demand instant liquidity, quant niche survives.
- #58-14 Execution reality: semiautomated loop (historical data → order-file generator → basket trader), DDE links, order triplets; automation levels from monthly-manual to fully-automated-with-alerts.

## 10 takeaways (engine-facing)
1. Kelly-with-fat-tail-cap = exact template for engine sizing: half-Kelly ∩ worst-loss cap (mirrors BAKE #49 sanity gate philosophy).
2. Stop-loss must be regime-conditional: our engine's PUT/CALL logic + VIX-pctl gates = the momentum/mean-reversion detector Chan demands.
3. Reverse-signal exits > arbitrary stops: no extra parameter, no snooping bias — engine should prefer model-implied exits.
4. Capacity discipline: don't scale a strategy beyond its sample-proven regime length (Chan's XLE-CL = averaging-into-loss horror story).
5. Train/test split on ANY parameter tuning — engine's EXACT verify vs 10y era-split mirrors this.
6. Survivorship/look-ahead bias checks belong in bake hygiene checklist.
7. Short holding period → more samples → higher Sharpe potential: supports intraday 5m cadence with mean-reversion family.
8. Despair/greed leverage audit: max-size rule independent of P&L state.
9. Strategy half-life assumption: every bake needs a decay-monitoring plan (follow-through check).
10. Liquidity-provision niche permanence: market-making/liquidity-demand structure keeps small fast traders viable.

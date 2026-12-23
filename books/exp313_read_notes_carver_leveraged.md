# EXP313 READ NOTES — BOOK 43: carver_leveraged_fulltext.txt
Book: Robert Carver, "Leveraged Trading" (Harriman House, 2019), 370pp / 11,143 lines, READ_COMPLETE zero-miss.
Prior books: 42 complete (BOOK 42 gliner was entry 36). This is ledger entry 37.

## Book map
- Ch1 (pp.1-61): leverage mechanics, product taxonomy, 8 worked products, margin/mark-to-market
- Ch2 (pp.61-72): setup — hardware, brokers, clearing houses, regulation, costs-first broker choice
- Ch3 (pp.72-81): systems — AHL story, prospect theory, anti-system rebuttals, EA/copy-trading scams
- Ch4 (pp.81-94): concepts — σ, Sharpe invariance, leverage ladder, Kelly, minimum capital
- Ch5 (pp.94-117): costs — risk-adjusted costs, speed limit SR/3, product menu, instrument choice
- Ch5b (pp.117-140): opening rule MAC 16,64; sizing; 4 risk ceilings; half-Kelly 12%
- Ch5c (pp.140-155): closing rule — trailing stop fraction 0.5, no same-direction re-entry, day-trading costs
- Ch6 (pp.156-183): trading the Starter System — 5 accounts, diary, rolls, contract choice
- Ch7 (pp.183-232): diversification — IDM ladder, correlation matrix, addition order, LIFO removal
- Ch8 (pp.232-263): more rules — breakout, carry, weighted average, top-down weights, stop recalibration
- Ch9 (pp.263-281): continuous trading — drop the stop loss, stop-and-reverse
- Ch10 (pp.281-312): non-binary trading — forecasts ±20, scaling factors, 10% exposure buffer
- Ch11 (pp.313-325): what next — 3 routes, semi-automatic, performance-ratio recalibration
- Epilogue/Glossary (pp.326-335); App A useful info; App B costs; App C calculations (pp.336-366)

## All TORCH entries (#43-1..#43-156)
#43-1 3 amateur sins: overconfidence, over-betting, overtrading — professionals blow up too (LTCM parallel).
#43-2 Leverage danger math: 50x leverage = 50x costs = burn half account; costs scale linearly with leverage.
#43-3 Leverage factor = notional ÷ capital; leverage ratio = factor − 1; factor = 1/margin%.
#43-4 Mark-to-market + margin call + auto-liquidation chain; negative-balance protection EU vs US asymmetry.
#43-5 optionsellers.com blowup Nov 2018: short option sellers, natgas spike, accounts wiped to negative.
#43-6 Short-selling mechanics + financing spread; products taxonomy: physical/derivative, dated/undated, exchange/OTC.
#43-7 Futures GBPUSD £62,500 contract with $1,800 margin = max leverage 46.3x — margin sets max factor.
#43-8 Asset-class × product availability tables: not every instrument available in every product.
#43-9 Hardware realism: $300 laptop + $500 headless futures machine; data costs ~0.003%/yr — never a blocker.
#43-10 Sweets-bag analogy: broker hedges your trade by buying elsewhere; cheaper if hedging cheap.
#43-11 Clearing house vs broker: no clearing-house failure in 30+ yrs vs 3 broker failures in 7 yrs (Lehman/Bear/MF Global).
#43-12 Broker dealing methods ranked: straight-through/DMC > full hedging > partial > no hedging (bucket shop).
#43-13 Broker-quoted-price problems: indicative quotes, re-quotes, no quotes in chaos, missed/fake stop triggers, stop triggered by spread widening.
#43-14 Minimum account sizes: $2,000 margin US, $25k pattern-day-trader rule.
#43-15 Choose broker by costs + regulation (SEC/FCA), never by marketing; avoid offshore.
#43-16 AHL story: Very Senior Person ordered Carver to dump bond futures on insider info; he refused — purely systematic means never overriding.
#43-17 Systems decide direction + size + duration; humans cut winners/hold losers (prospect theory, Kahneman-Tversky).
#43-18 "Selling Fast and Buying Slow" (Akepanidtaworn 2018): institutional selling is unskilled — pros' discretionary exits destroy alpha.
#43-19 Momentum evidence: Geczy-Samonov 200 years of returns — trend is not a data-mined artifact.
#43-20 Avoid third-party EAs/robots (fabricated backtests, broker kickbacks) and copy-trading leaderboards (poor scoring, multiple-account gaming).
#43-21 Good system test: no excessive risk + doesn't overtrade + no curve-fitting.
#43-22 Position size/duration must ALWAYS be systematic; direction can be discretionary only for skilled semi-automatic traders.
#43-23 Instrument vs product vs dated product: three separate layers of the trading decision.
#43-24 Gaussian σ tables: 34.1/68.2/2.2/95% zones — health warning: fat tails make tails fatter than tables imply.
#43-25 Annual σ ≈ 16× daily σ (√256); square-root-of-time scaling everywhere in this book.
#43-26 Formula 1 annual risk = notional × annualσ% — the core risk equation.
#43-27 Futures multiplier: GBPUSD 62,500, WTI 1,000 bbl, ES $50 × index — notional = price × multiplier.
#43-28 Sharpe comparison must hold risk equal: Bill 0.4 vs Carol 0.6 — Carol better at same risk.
#43-29 Sharpe = (r−b)/s is leverage-invariant — proof via scaling both return and σ by same factor.
#43-30 Required leverage = target risk ÷ instrument risk (25%/0.3% = 83.3x for Schatz — low-risk instruments need huge leverage).
#43-31 Leverage ladder table: +5/−10/+20 strategy at factors 1/2/3/5/8.5 → 13.4%/16.25%/14.29%/−5.65%/−100%. Profitable strategy + factor 8.5 = wiped out.
#43-32 Kelly f* = (r−b)/s²; optimal Kelly risk target = Sharpe ratio (Formula 6).
#43-33 Minimum trade sizes: 10 shares margin min, micro lots FX — minimum capital is the binding constraint for small accounts.
#43-34 Risk-adjusted costs = cost ÷ instrument risk — leverage-invariant, eats Sharpe units directly; THE universal cost currency.
#43-35 Holding costs (funding spread + rolls) vs transaction costs (spread + commission + tax) — must sum both annually.
#43-36 US 2yr bond worked example: 0.061 holding + 0.025 transaction = 0.086 total risk-adjusted cost/yr.
#43-37 Figure 1: pre-cost SR avg 0.24 across instruments; BTP best 2.5, SMI worst — huge spread.
#43-38 Statistical uncertainty: box-whiskers 68% box / 95% whiskers; BTP 95% CI [−0.26,+3.43] — IGNORE pre-cost returns when picking instruments.
#43-39 Pick instruments by COSTS + minimum capital + diversification, never by backtest performance.
#43-40 One-third speed limit: max risk-adjusted costs = SR/3 (= 0.08 for SR 0.24); cost budget = half of post-cost SR (SRpost/2 equivalence proof).
#43-41 Table 3 product menu: futures $53k/0.01, margin $3.65k/0.02, spot FX $760/0.07, cash CFD $8.4k/0.10, DFB $2.6k/0.11 — capital vs cost tradeoff.
#43-42 FX holding-cost problem: 2% funding spread ÷ 6-15% risk = 0.13-0.33 >> 0.08 limit; need ≤0.4% funding spread — spot FX mostly fails speed limit.
#43-43 Tables 4/5: cheapest instrument+product per capital band UK/US (Nasdaq futures-SB 0.015, S&P FB 0.015, corn future 0.0037).
#43-44 Dated vs undated crossover ~50 trades/yr; Starter at 5.4 trades/yr → dated products win (gold future 0.006 vs cash CFD 0.078).
#43-45 Wealthy = ultra-cheap futures (Nasdaq 0.0018); UK tax break-even £339,327 capital where spread-bet CGT exemption beats futures.
#43-46 Opening rule criteria: objective, simple, explicable, intuitive, profitable — in that order.
#43-47 Starter opening = MAC 16,64 (MAC = MA_fast − MA_slow; f:s ratio fixed 4, 2-6 range fine).
#43-48 Figure 4: crossovers box-whiskers all similar except 2,8 significantly worse.
#43-49 32,128 / 64,256 rejected: converge to static long bias (US bonds 72% long in 64,256) + boredom risk.
#43-50 Position sizing 2 steps: notional exposure then units; Formula 14 notional = (target risk% × capital) ÷ instrument risk%.
#43-51 Risk target = MIN of 4 ceilings: broker max leverage, prudent leverage, personal appetite, half-Kelly (SR/2).
#43-52 Prudent leverage ceiling: bearable loss ÷ worst-day loss (1987 25% crash ÷ 33.3% = 1.33x → 21.3% max target).
#43-53 Personal appetite tables: 24% target → 10%+ annual loss in 26% of years — loss-probability tables drive tolerance choice.
#43-54 12% chosen: half-Kelly for SR 0.24, = hedge-fund range 10-20%.
#43-55 Expected return Formula 19: r = (SR × s) + b → 4.9% pre-cost, 3.9% post-cost at Starter settings.
#43-56 Leverage siren: 120% risk target needs SR 2.4 — never justify leverage with heroic SR assumptions.
#43-57 Min capital = (min exposure × instrument risk%) ÷ target risk%; higher risk target LOWERS capital requirement (siren again).
#43-58 Start with 2× minimum capital — buffer for drawdown without dropping below min size.
#43-59 Closing rule: AVOID separate rule/time exit/stop-profit/fixed stop; USE trailing stop matched to opening rule.
#43-60 Stop gap factors that DON'T matter: account size, position size (sizing rule already handles them).
#43-61 Stop gap factors that DO matter: instrument risk, opening-rule interaction, costs.
#43-62 Table 12 stop fraction ↔ frequency: 0.025 ↔ 97.5 trades/yr ... 0.5 ↔ 16,64 MAC ... 1.4-1.5 ↔ ~1 trade/yr.
#43-63 Formulas 22-24: price-unit vol = risk% × price; gap = 0.5 × that; level = high-watermark ∓ gap (gold $1,300 → stop $1,228.50).
#43-64 Capital at risk per trade = target risk × stop fraction = 12% × 0.5 = 6%.
#43-65 Day-trader 1%-per-trade rule is far too HIGH for their frequency (0.025 fraction → 0.3% per trade).
#43-66 DIY mental stop on daily close RECOMMENDED; broker stop NOT (stop-fishing risk); guaranteed stop AVOID (0.3pt on gold doubles cost 0.028→0.057).
#43-67 Re-entry rule: after stop, only re-enter when opening rule FLIPS direction — never same-direction re-entry.
#43-68 Day trading destroys via costs not risk: AUDUSD day-trade cost 0.35/yr needs SR 1.05; day trader losing 2 months = −21% vs Starter −6%.
#43-69 Grinold-Kahn √bets IR boost is theoretical — costs kill it at retail size.
#43-70 5 example accounts (gold SB £1,200, corn $40k, ES CFD $13k, AUDUSD £1,100, SPY $7,100 = 2× minimums each).
#43-71 Back-adjusted (Panama) prices for dated products; stitched prices create fake jumps; roll = adding offset to entire history.
#43-72 Table 16 instrument risks: gold 11.0%, corn 11.9%, ES 9.6%, AUDUSD 8.7%, SPY 16.0%.
#43-73 Risk-method ranking: own σ calc > website σ > ATR×14 approximation > eyeball chart.
#43-74 Roll scheduling: corn Dec18→Dec19 early Sep (before Sept expiry), gold Aug→Dec, ES Sep→Dec; roll before your near contract loses the "nearer contract" needed for carry.
#43-75 Which dated contract: nearest for most; second-month for vol indices (near contract crash-prone); ~3yr out for STIR; fixed December for seasonal w/ forward liquidity (crude); nearest for seasonal without (natgas).
#43-76 Trading diary: Oct 10 2018 corn+ES stops hit (SPX −100 day); ES re-entered short (rule already short); corn waited 2 weeks for rule flip (Oct 26 long).
#43-77 Nov 8 summary: gold +4.6%, corn +2.9%, ES −1.0%, AUDUSD +3.6%, SPY −6.6% — magnitudes as expected at 12% risk.
#43-78 Buffett "diversification is protection against ignorance" quote rebutted: for systematic traders diversification is protection against being wrong about the edge.
#43-79 2-instrument math: risk 12%→9.2%, IDM = 1.304, per-instrument target 15.6%, account return 4.9%→5.7% at same 12% account risk.
#43-80 $25k: 2 CFDs (SR 0.30) beats 1 cheap Bund CFD (SR 0.24) — breadth beats cheapness of single instrument.
#43-81 Figure 19: SR 0.24 → ~0.30 at 2 → doubled at 15+ instruments (IDM 2.3); benefits flatten ~25-30.
#43-82 More capital needed for multi-instrument BUT no 2× minimum rule — fall back to fewer instruments instead.
#43-83 Correlations are of TRADING SYSTEMS per instrument, not raw returns — much lower than return correlations (footnote 99).
#43-84 Correlation matrix Table 38: bonds-STIR 0.4, eq-vol 0.5, most cross-class 0-0.2, commodities-FX 0.2.
#43-85 Asset-class addition order menus (Tables 39-42) incl. Bitcoin future; EM FX too expensive (0.15 > 0.08); avoid correlated pairs (AUD/JPY).
#43-86 Further diversification priority: commodity groups (ag/metals/energy) → subgroups → within; equities EM>DM → regions → countries → sectors; bonds by rating/maturity.
#43-87 LIFO instrument removal on losses ("last in first out"), "last out first back in" on recovery.
#43-88 Equal capital allocation per instrument; 97/3 split = diversification in name only.
#43-89 IDM ladder Table 43: 1/1.20/1.48/1.56/1.70/1.90/2.10/2.20(8-14)/2.30(15-24)/2.40(25-29)/2.50(30+); single-asset caps at 1.40.
#43-90 Account risk target ladders (Tables 44/45): multi-asset 12→25% at 30+; single-asset caps 15%; instrument target = account × IDM, cap 62.5%.
#43-91 Never add an instrument whose risk-adjusted costs exceed one-third of expected SR (footnote 100) — even in diversification drives.
#43-92 Formula 27: minimum capital rescales by risk-target ratio (12%/15.6%) → ES $5,000 + 10yr $4,165 = $9,165 total < $13,000 single-ES requirement.
#43-93 Multi-instrument min-capital monitoring (Table 46): capital bands → allocation actions; drop instrument below threshold, re-add above.
#43-94 Remove instruments only via natural stop closes — never force-close (avoids churn costs near thresholds); temporarily skip new opens elsewhere.
#43-95 IDM technical: 1 ÷ √(W·H·Wᵀ) for N subsystems with correlation matrix H (footnote 104).
#43-96 Complex trading rules (elitetrader 620-word monster) are almost guaranteed over-fit — fail objective/simple/explicable/intuitive test.
#43-97 Multiple rules exist for DIVERSIFICATION, not higher per-rule returns; Figure 20: no rule significantly better pre-cost.
#43-98 Table 47: instruments beat rules as SR source — 19 instruments SR 0.55 vs 19 rules SR 0.36; add instruments first, rules second.
#43-99 Rules are capital-free (share the pool) — no extra minimum capital, unlike instruments.
#43-100 Carver rule suite: 6 MAC variations + 6 breakouts (N=10..320, doubling) + carry.
#43-101 Breakout Formula 28: scaled price in range = (Pt − RAVG_N) ÷ (RMAX_N − RMIN_N), range ±0.5; long above 0, short below 0 — trades before edge of range (early entry).
#43-102 Breakout N doubling ladder; beyond N=320 too slow, becomes static long bias; N=10 fastest viable.
#43-103 Carry = expected annualised return if price unchanged; goes LONG positive carry, SHORT negative carry — profit when nothing happens, diversifies trend rules.
#43-104 Carry for physical products: average of long carry and negative short carry — excludes funding spread (already in holding costs).
#43-105 Carry method 1 (nearer contract): (near − current)/0.25 ÷ price; method 2 (spot, time to expiry annualise); method 3 (next contract when no spot: current − next).
#43-106 Carry cost table 49: 5.4 trades/yr, costs 0.004-0.054 — cheap enough for all example instruments.
#43-107 Multi-rule combination: AVOID separate trading (Turtle-style, capital-hungry), weird interactions (overfit), unanimous voting (starves); majority NOT recommended; weighted average RECOMMENDED.
#43-108 Weighted average of +10/−10 votes rounded to nearest 10; equal weights = majority voting.
#43-109 Top-down rule weights: 50% carry, 25% MAC, 25% breakout; split equally among cheap-enough variations (Table 53).
#43-110 Recalibrate stop fraction to weighted-average trade frequency (7.75/yr → 0.4; Table 55 suggested fractions 0.35-0.43 for the menu).
#43-111 Risk target rises with rules: Table 50 12%→16% at 10+ rules; combined tables 51/52 multiply instrument × rule improvements, cap 30% account target.
#43-112 Do NOT remove losing trading rules — losses never reach statistical significance in real time; tracking per-rule P&L is impractical unless automated.
#43-113 Add rules anytime (use new set on next open); removing = don't.
#43-114 Ch9: drop the stop loss — Starter stop loss is redundant: time-based risk control (annual target) handles risk; opening rule handles exits.
#43-115 Continuous trading ("stop and reverse"): always in the market; close when opening rule reverses, immediately open opposite.
#43-116 Dropping stop: SR 0.24 → 0.27 (+13%), consistent across rules though not individually significant; do NOT raise risk target for it.
#43-117 Royal Mail stop-loss horror story: stop at £4.42, profit warning gap through to £3.60 — stops do NOT cap real losses (gaps).
#43-118 Time-based risk control makes no promises it can't deliver; σ is the most predictable quantity in markets, but only on average.
#43-119 Keep a stop if >50% of opening weight is non-trend rules (e.g., heavy carry) or if rule buys dips (value) — Carver keeps stop in his UK-equity value sub-portfolio, drops it in futures trend system (40% carry weight, no stop) and buy-and-hold ETFs (no stop).
#43-120 Re-run of 5 example trades without stop: corn $1,165→$945, gold £54.69→£48.39, ES −$131→−$174, AUDUSD same, SPY −$468→+$264 — 3 better 1 worse; single cases meaningless, backtests decide.
#43-121 Ch10 non-binary trading: poker analogy — bet size should reflect hand strength; same risk for weak Euro Stoxx signal and strong corn signal makes no sense.
#43-122 Non-binary requires continuous trading (no stop) to make sense — with a stop you'd open tiny on weak signals and sit.
#43-123 Forecast = scaled risk-adjusted confidence, average 10, capped ±20; notional = (forecast/10) × target risk × capital ÷ instrument risk.
#43-124 Why cap at ±20: forecast 40 = effective risk 48% → 3.6% chance of −25% month (every couple of years); capped 20 = 24% risk → 0.02%. Also trend forecasts strongest at reversal points (post-crash rallies, "dead cat bounce").
#43-125 Thai baht 1997: 11% vs 6% carry gap + peg → strong carry forecast → peg dropped, baht halved, carry traders wiped — carry extremes = crisis signals.
#43-126 4-step forecast: raw → ÷instrument risk → × scaling factor (avg 10) → cap ±20.
#43-127 MAC forecast worked: corn MAC −20/45.10 × 57.12 → −25.3 → capped −20; Euro Stoxx +20/325.54 × 57.12 → +3.5.
#43-128 Scaling factors Table 65 (MAC 2,8:180.8 ... 64,256:25.28) and 66 (breakout 28.6-33.5); carry factor 30.
#43-129 Multi-rule non-binary: weight the forecasts themselves (no rounding); FDM deliberately omitted — simpler, safer.
#43-130 Non-binary needs 4× min capital in theory; advice: ignore that, use spare capital for more instruments instead — 2-instrument gain (0.06 SR) ≈ non-binary gain (0.06 SR) but more significant, and capital-starved non-binary degradation < 0.02 SR.
#43-131 Risk adjustment: instrument risk 3%→9% triples exposure — must shrink; 2008-style bond rally example: $180k → $66.7k target.
#43-132 Buffer rule to avoid churn: adjust only if |deviation| ≥ 10% of AVERAGE exposure (not current); formulas 30/31/32.
#43-133 Adjusting trades must also clear broker minimum size, else skip.
#43-134 Position management plan: daily ideal-exposure check; no explicit closing rule — positions close when adjusting trade requires sign flip.
#43-135 July 4 2018 example: corn deviation −255%, ES −97.6% (sign flip), AUDUSD +98.4%, SPY −14.2% (below min size → skip), gold −6.5% (no trade).
#43-136 Ch11 three routes: improve Starter (instruments 1.25-2.3x SR, rules 1.13-1.48x, no-stop 1.13x, non-binary 1.25x more), back-test own rules, or Semi-Automatic Trading.
#43-137 Semi-automatic: discretion for direction ONLY; system for sizing + stop; start at 12% risk / 0.5 stop fraction; multiple subjective rules must NOT raise risk target (unbacktestable).
#43-138 Semi-automatic must KEEP stop loss — without it emotion drives exits; must not change forecast size mid-trade (overtrading guard).
#43-139 Performance ratio = mean trade return ÷ σ of trade returns (r/s); conservative SR from Table 72 (75% confidence floor, capped 1.0, floor 0.24).
#43-140 Calibration: risk target = conservative SR ÷ 2; max trades/yr = [(SR/2) − holding cost] ÷ cost per trade; stop fraction + horizon from Table 73 (0.5 ↔ 10 weeks ↔ 5.4/yr).
#43-141 Example: 12 trades, PR 0.513 → SR 0.39 → risk 19.5%, 55 trades/yr max, fraction 0.1/8-day horizon; degradation to PR 0.38 after 20 trades → SR 0.26 → cut to 13%/fraction 0.20.
#43-142 Epilogue: "semi-sucker" grade (Lefevre 1923) — a little learning + lucky streak = greed + over-leverage + overtrading; remember: stick to system, modest risk targets, low frequency, stay sceptical.
#43-143 Glossary anchors: trailing stop = high-watermark ∓ gap; speed limit = 1/3 pre-cost SR on costs; performance ratio; semi-automatic trader.
#43-144 Appendix B cost formulas per product: TCccy = C + (S×X)/2; TCratio = TCccy/exposure; TCrisk = TCratio ÷ V.
#43-145 Appendix B holding costs: dated = TCratio × rolls × 2; margin = avg(long, short) legs; FX = funding-spread averages (AUDUSD 0.3625%).
#43-146 Worked TCrisk: corn 0.000504, AUDUSD 0.000690, gold SB 0.00209, ES CFD 0.00307, SPY 0.00239; HCrisk: corn 0.00101, AUDUSD 0.0417, gold 0.0173, ES 0.0246, SPY 0.00781.
#43-147 Ctotal = TCrisk×N + HCrisk; at N=5.4: corn 0.0037, AUDUSD 0.0454, gold 0.0286, ES 0.0412, SPY 0.0207 — all under 0.08 speed limit.
#43-148 Minimum capital ↔ cost inverse relationship: higher instrument risk → higher min capital but LOWER risk-adjusted cost (Table 75: 6%→$500/0.333, 12%→$1,000/0.167, 24%→$2,000/0.083); cheapest Nasdaq future is riskiest (19%), most expensive Schatz safest (0.3%).
#43-149 Execution: spread cost = half spread; pay/mid/capture ladder (Table 76) — CFD/SB biggest spread savings (ES 0.040→0.008 capture), FX/futures minimal (holding cost dominant).
#43-150 Limit-order plan: execution window (1 day), start with capture-level limit, cancel→market on adverse move, cancel→market at <10% window left; Carver's actual cost 0.053 vs 0.071 always-pay (4 years of data).
#43-151 Fast trend following = market orders always, spread always paid — prohibitively expensive; mean reversion can capture spread on both sides but MUST use stops (rule doesn't exit).
#43-152 Stop-loss exits ALWAYS market orders, never limits (gap risk >> spread saving).
#43-153 Back-adjustment mechanics: work backwards from latest contract; roll offset = current − previous contract on roll date, added to entire earlier series; current adjusted price = current contract price (live series grows naturally).
#43-154 Instrument risk calc: 25-day rolling σ of % returns, ×16 annualise; back-adjusted series → divide by CURRENT contract price (col B), not adjusted price.
#43-155 Breakout spreadsheet: rolling MAX/MIN windows, RAVG = (RMAX+RMIN)/2, scaled = (A − D)/(B − C).
#43-156 Performance-ratio spreadsheet: AVERAGE/STDEV/COUNT over trade-return column.
## Trade2 takeaways (final, 10)
#T1 Leverage ladder is the kill table: profitable +5/−10/+20 strategy at factor 8.5 = −100% (ruin). Optimal Kelly risk target = SR; half-Kelly = SR/2 = 12% for SR 0.24. Trade2's leverage decision should be half-Kelly-anchored to its measured SR, never to intuition.
#T2 Risk-adjusted costs (cost ÷ instrument risk) are the universal, leverage-invariant currency; speed limit = spend ≤ SR/3 on costs (Carver himself runs ~SR/6). Trade2's cost gate should be denominated in Sharpe units, not dollars.
#T3 Instruments beat rules: 19 instruments → SR 0.55 vs 19 rules → 0.36 from same base 0.24. Breadth first, rule-count second — matches Trade2's multi-instrument diversification priority.
#T4 Trailing stop fraction must match opening-rule frequency (0.5 ↔ 5.4 trades/yr; 0.025 ↔ 97.5/yr) and capital-at-risk = target × fraction (6% at Starter). A stop parameter is inseparable from trade frequency.
#T5 Forecast capping at ±20 with average 10: risk-adjusted confidence scaling prevents effective risk blowups (forecast 40 = 48% effective risk, 3.6% monthly −25% odds). If Trade2 sizes positions by signal strength, cap it.
#T6 Buffer-based rebalancing: trade only when |deviation| ≥ 10% of average exposure — cost-aware position maintenance, directly portable to Trade2's re-sizing logic.
#T7 Never re-enter same direction after a stop; wait for rule flip. Cheap mechanical discipline against revenge trading.
#T8 Carry is the diversifier that profits when trend rules starve; but carry extremes (Thai baht 1997) are crisis signals — cap carry forecasts hardest.
#T9 Stops don't cap real losses (Royal Mail gap: stop £4.42 → exit £3.60); time-based (vol-target) risk control "makes no promises it can't deliver". Drop stop only when rule set exits on its own (>50% trend weight); keep stop for mean-reversion/value legs.
#T10 Execution taxonomy: slow trend = capture-level limit orders with market-order fallback (Carver: 0.053 actual vs 0.071 always-pay over 4 years); stop exits always market; minimum-capital ↔ cost inverse law (higher risk instrument = cheaper in SR units).

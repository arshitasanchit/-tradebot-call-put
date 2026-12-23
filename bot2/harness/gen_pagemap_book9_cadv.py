import json
import re

D = json.load(open('/tmp/cadv_pages.json'))

def head(p, n=115):
    return ' '.join(D.get(str(p), '').split())[:n]

def blank(p):
    return len(' '.join(D.get(str(p), '').split())) < 5

TORCH_PROTECT = re.compile(
    r'fail|false|danger|caution|warning|trap|overfit|over-fit|risk|loss|wrong|'
    r'mislead|bias|artifact|unreliab|pitfall|avoid|never|does not|don\'t|'
    r'lag|noise|random|unrealistic|optimistic|distort|inflat|whipsaw|delusion|'
    r'devastating|toxic|grievous|deception|deceptive|error|bug|slippage|'
    r'survivorship|look-ahead|borrow|delist|asynchron|hard-to', re.I)
TORCH_LOSSKAM = re.compile(
    r'fewer trad|less trad|reduce|smaller|cut |lower|improve|better perform|'
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]|drawdown|capital|leverage|kelly', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|strategy|optimi[sz]|walk-forward|robust|test|'
    r'measure|profile|window|parameter|search|objective|mean rever|cointegr|'
    r'momentum|stationar|hedge|kalman|bollinger|adf|hurst', re.I)

def classify_torch(text):
    if TORCH_LOSSKAM.search(text):
        return 'loss-kam'
    if TORCH_PROTECT.search(text):
        return 'protect'
    if TORCH_DIRECTION.search(text):
        return 'direction'
    return 'none'

def distill(kya):
    t = kya.strip()
    parts = re.split(r'\s*;\s*', t)
    first = parts[0].strip()
    if len(first) < 25 and len(parts) > 1:
        first = (first + ' - ' + parts[1].strip()).strip()
    if len(first) > 150:
        first = first[:147].rstrip() + '...'
    return first

CUR = {
13: ("Capital rule of thumb: most futures strategies require much more than a few thousand dollars.",
     "Minimum capital is a hard gate before strategy choice.", "protect"),
15: ("List of what this book does not cover: subjective decisions, options, stocks.",
     "Scope discipline: futures-only, fully systematic.", "none"),
22: ("STRATEGY ONE opens: buy and hold, single contract - the zero-intelligence baseline.",
     "Every ladder starts at buy-and-hold baseline.", "direction"),
31: ("Roll trade costs: commission plus spread on every roll, charged repeatedly.",
     "Rolling is a recurring cost line, not a free event.", "protect"),
33: ("Back-adjusted price vs original raw prices: lines overlap but levels differ.",
     "Back-adjustment preserves returns, not price levels.", "direction"),
35: ("An adjusted futures price includes the return from carry/rolling effects.",
     "Adjusted price = spot drift + carry; decompose before crediting trend.", "direction"),
38: ("Backtest defined: test of a trading strategy using historical data.",
     "Definition anchors the whole book's method.", "direction"),
39: ("What a trader in 1970 with no forward-looking information could have achieved.",
     "KEY: no-look-ahead framing - could-have-known bar for every test.", "protect"),
40: ("Trading EUR/USD purely because it had the highest backtest return = instrument selection overfit.",
     "KEY: picking the best backtested instrument is hindsight selection.", "protect"),
41: ("Good traders use backtest results when significant, plus other information.",
     "Significance-gated use of backtests.", "protect"),
45: ("Assessing performance: quoting percentage returns alone is misleading - need risk context.",
     "Return without risk context is half a statistic.", "protect"),
47: ("Preferred symmetric risk measure: standard deviation of returns.",
     "Std-dev as the canonical risk unit.", "direction"),
49: ("Negative autocorrelation of daily returns makes annualised std-dev too high.",
     "KEY: autocorrelation distorts volatility annualisation.", "protect"),
52: ("Gaussian expectation says ~1 daily 7.2% move per 100 years; reality shows ~40.",
     "Fat tails: Gaussian risk math underestimates tail events.", "protect"),
55: ("Adjusted price series significantly outperforms raw futures price - roll return effect.",
     "Part of 'trend' profits are actually roll/carry harvest.", "direction"),
62: ("Buy-and-hold on some markets has substantial positive skew - many small losses, rare big payouts.",
     "Skew profile defines the pain pattern of a strategy.", "direction"),
64: ("Picking the right instrument post-hoc is tricky without the benefit of foresight.",
     "Hindsight instrument choice is not a strategy.", "protect"),
68: ("STRATEGY TWO opens: buy and hold with risk scaling - fixed risk per contract.",
     "Risk-targeted position sizing replaces naive contract counts.", "direction"),
73: ("Alternative risk formulation: measure risk in daily standard deviation units.",
     "Daily sigma as sizing unit - the book's core unit.", "direction"),
76: ("Prudent leverage: from zero leverage to personal risk appetite.",
     "Leverage cap is a policy choice, not an optimisation output.", "protect"),
79: ("Increasing the risk target gradually increases expected final value - and the tail.",
     "Risk target trades growth against survival.", "protect"),
80: ("Target risk should be the LOWEST of the binding constraints (capital, appetite, margin).",
     "KEY: tau = min(constraints) rule.", "loss-kam"),
87: ("Futures contracts are indivisible - you cannot buy 0.278 of a contract.",
     "Indivisibility sets minimum capital per instrument.", "protect"),
94: ("STRATEGY THREE opens: buy and hold with variable risk scaling.",
     "Variable risk (vol targeting) introduced.", "direction"),
97: ("When a large return drops out of the estimation window, the risk forecast jumps.",
     "KEY: rolling-window vol estimates have artefact jumps.", "protect"),
98: ("EWMA span 32 has almost the same half-life as a 22-day SMA.",
     "EWMA/SMA half-life equivalence for vol estimation.", "direction"),
106: ("Spread cost table by instrument (Rice 0.022, VSTOXX 0.020, ...).",
     "Instrument-level spread costs feed risk-adjusted cost math.", "direction"),
113: ("Exclude instruments whose costs are excessive - cost screening rule of thumb.",
     "Cost screen gates the tradable universe.", "loss-kam"),
115: ("Reasonable minimum threshold for daily volume in risk terms.",
     "Liquidity floor for instrument inclusion.", "protect"),
116: ("Honest verdict: fixed-to-variable risk does NOT produce an outstanding performance boost.",
     "Vol targeting = risk control, not alpha.", "protect"),
119: ("STRATEGY FOUR opens: portfolio of instruments with variable risk position sizing; Jumbo portfolio of 100+ instruments.",
     "Diversified portfolio layer + Jumbo testbed.", "direction"),
128: ("Portfolio SR higher than any single instrument.",
     "Diversification raises SR by construction.", "direction"),
130: ("Efficient frontier: core of portfolio optimisation theory.",
     "Portfolio theory context.", "direction"),
134: ("Handcrafting: split into 7 asset classes, each 1/7 of risk.",
     "Handcrafted equal-class weights = robust, no optimiser.", "direction"),
136: ("IDM approximation for traders who cannot hold all instruments.",
     "IDM correction for partial diversification.", "direction"),
138: ("Include a new instrument only if portfolio SR falls <10% vs current best.",
     "Instrument inclusion heuristic (SR-drop test).", "direction"),
145: ("With 2-6 instruments interpolate the risk target between 10% and 20%.",
     "Risk-target scaling by breadth.", "loss-kam"),
147: ("Proof: two equal-SR instruments - correlation math for combined SR.",
     "Correlation math behind diversification benefit.", "direction"),
149: ("STRATEGY FIVE opens: slow trend following, long only.",
     "First trend strategy - long-only trend filter.", "direction"),
150: ("Hundreds of technical indicators exist; the book focuses on EWMAC crossovers.",
     "EWMAC chosen as the canonical trend signal.", "direction"),
153: ("EWMAC outperforms the corresponding MAC, mostly from smoothing.",
     "EWMA smoothing beats SMA in the crossover test.", "direction"),
155: ("Trend filter cuts mean annual return 12.1% -> 9.6% on S&P micro.",
     "Trend filter costs return in bull-biased markets.", "protect"),
159: ("Figure 26: the trend filter avoids most of the deep drawdowns.",
     "Trend filter's real payoff = drawdown avoidance.", "loss-kam"),
164: ("STRATEGY SIX opens: slow trend following, long and short.",
     "Symmetric trend.", "direction"),
168: ("If you are wedded to stop losses, you can modify strategy six - but drawdowns are worse without the filter.",
     "Stop-loss doctrine: optional, not sacred.", "protect"),
171: ("Long+short gives better volatility balance - probably a better bet for the future.",
     "Symmetry improves robustness.", "direction"),
174: ("Performance difference explained by IDM values - linear correlation is a limited estimate.",
     "Correlation linearity limits.", "protect"),
178: ("STRATEGY SEVEN opens: slow trend with trend strength - scaled forecasts.",
     "Forecasts = conviction, not binary signals.", "direction"),
181: ("Forecasts are proportional to expected Sharpe ratios.",
     "Forecast scaling = SR-proportional sizing.", "direction"),
182: ("Robust forecast scalar estimates are considerable work; pooled across instruments.",
     "Forecast scalars: pooled, not per-instrument fitted.", "protect"),
184: ("Two new elements: scaled forecast and the fixed constant 10.",
     "Forecast scale anchored at average abs 10.", "direction"),
188: ("A forecast measures the level of conviction in our trades.",
     "Conviction-graded positioning doctrine.", "direction"),
189: ("Technical note: full Kelly scaling if forecast equalled expected SR.",
     "Kelly link to forecast sizing.", "protect"),
190: ("VIX forecast distribution has high kurtosis - scaling assumptions break.",
     "Fat-tailed forecast distributions need care.", "protect"),
191: ("STRATEGY EIGHT opens: fast trend following, long and short with trend strength.",
     "Faster EWMAC variants.", "direction"),
194: ("Correct capping value F depends on speed and profitability of the rule.",
     "Capping is a calibrated, not fixed, parameter.", "direction"),
199: ("Strategy eight is the star of the book so far.",
     "Fast trend with strength = best risk-adjusted so far.", "direction"),
202: ("STRATEGY NINE opens: multiple trend following rules combined.",
     "Multi-speed trend blend.", "direction"),
204: ("EWMAC(2,8) is too expensive for almost all futures instruments.",
     "KEY: trading speed limit - fastest rules die on costs.", "loss-kam"),
205: ("Forecast scalars table: EWMAC2 12.1, EWMAC4 8.53, ...",
     "Per-speed scalar ladder.", "direction"),
206: ("At holding periods of a few days, std-dev varies wildly - hard to forecast.",
     "Short-horizon vol estimation instability.", "protect"),
209: ("The most profitable filter historically on... (beware historical best-picking).",
     "Historical-best filter selection = overfit risk.", "protect"),
215: ("Several possible explanations for the fast-trend return effect.",
     "Effect attribution kept multi-hypothesis.", "protect"),
216: ("Choosing only EWMAC16 (best) would certainly be overfitting; drop the fastest couple instead.",
     "KEY: anti-overfit selection - drop extremes, don't crown winners.", "protect"),
217: ("The trading speed limit: do not trade instruments too expensive for a given rule speed.",
     "Speed limit doctrine formalised.", "loss-kam"),
227: ("Is trend following dead? Press loves the question; evidence says decay, not death.",
     "Edge-decay monitoring doctrine.", "protect"),
233: ("STRATEGY TEN opens: basic carry - the other great risk premia.",
     "Carry as second engine.", "direction"),
239: ("Measuring expected carry from price differences between contracts.",
     "Carry forecast construction.", "direction"),
241: ("Annualisation of carry price differences.",
     "Carry must be annualised before scaling.", "direction"),
243: ("Prior to 2000 the forecast is 'blocky' - sparse historical data artefact.",
     "KEY: sparse-data artefacts visible in early forecasts.", "protect"),
247: ("Seasonal carry: forecast systematically wrong when holding March vs June.",
     "Seasonal bias in raw carry forecasts.", "protect"),
248: ("Longer spans smooth the carry forecast but make it less reactive; spans differ per instrument.",
     "Carry smoothing span = per-instrument choice.", "direction"),
257: ("Carry under promises and over delivers in all but two asset classes.",
     "Carry's realised-vs-promised profile.", "direction"),
260: ("'Carry is dead': no money since late 2017 - but premia persist over long horizons.",
     "Premia decay debate - monitor, don't panic.", "protect"),
265: ("STRATEGY ELEVEN opens: combined carry and trend.",
     "The flagship combination strategy.", "direction"),
266: ("Build strategies from individual trading rules, each producing its own scaled forecast.",
     "Modular forecast-combination architecture.", "direction"),
269: ("Two styles: convergent (carry, 40%) and divergent (trend, 60%).",
     "Convergent/divergent style allocation.", "direction"),
279: ("STRATEGY TWELVE opens: adjusted trend - non-linear forecast adjustments.",
     "Forecast-response reshaping.", "direction"),
283: ("Forecast of -30 gets a 50% bigger position than -20: far more bearish - but the figure shows non-linearity.",
     "KEY: forecast-response is NOT linear at extremes.", "protect"),
286: ("At slower trend speeds the mean-reversion effect disappears; clearer linear response.",
     "Fast forecasts embed MR behaviour - speed-dependent response.", "direction"),
290: ("Keep adjustments simple or risk overfitting the trading strategies.",
     "KEY: complexity budget - each adjustment is an overfit chance.", "protect"),
294: ("Author's own verdict: 'I wouldn't trade strategy twelve' - small gains, no way to trust them.",
     "Author rejects his own overfitted tweak - model intellectual honesty.", "protect"),
297: ("STRATEGY THIRTEEN opens: trend and carry in different risk (volatility) regimes.",
     "Vol-regime-dependent forecasts.", "direction"),
301: ("Performance badly degraded moving from low to high volatility environments.",
     "KEY: strategy performance is regime-dependent on vol.", "protect"),
307: ("STRATEGY FOURTEEN opens: spot trend - synthetic spot price from futures rolls.",
     "Trend on synthetic spot strips out carry.", "direction"),
308: ("Synthetic spot price construction from back-adjusted prices minus carry.",
     "Spot/trend/carry decomposition mechanics.", "direction"),
310: ("Trend differences largely caused by carry, especially bonds and volatility.",
     "Apparent trend alpha can be carry in disguise.", "protect"),
317: ("STRATEGY FIFTEEN opens: accurate carry - correcting for roll-timing and seasonality.",
     "Carry forecast refinement.", "direction"),
320: ("Remove incorrectly included carry, then add back expected seasonal component.",
     "Seasonal-adjustment pipeline for carry.", "direction"),
331: ("STRATEGY SIXTEEN opens: trend and carry allocation - dynamic style weights.",
     "Dynamic convergent/divergent weighting.", "direction"),
335: ("The weighting formula was arbitrarily chosen - author flags arbitrariness.",
     "Honest flagging of arbitrary parameter choices.", "protect"),
339: ("Dynamic allocation helps exactly when trend was good and carry less compelling.",
     "Regime-aware style switching value.", "direction"),
343: ("STRATEGY SEVENTEEN opens: normalised trend - trend on volatility-normalised prices.",
     "Normalised-price trend variant.", "direction"),
345: ("Normalised price follows the same path but smoother.",
     "Vol-normalisation changes signal texture.", "direction"),
352: ("Which variant should you trade? No slam-dunk standout.",
     "No single best variant - pick by diversification.", "protect"),
353: ("Strategy fourteen's synthetic spot vs back-adjusted price comparison.",
     "Spot-trend variant honest comparison.", "direction"),
356: ("STRATEGY EIGHTEEN opens: trend following asset classes - aggregate asset-class trend.",
     "Asset-class-level trend signals.", "direction"),
358: ("Aggregate price gives a more robust measure of asset price trends.",
     "Aggregation = robustness trade for specificity.", "direction"),
362: ("Turnover penalty (x5) negates the instrument-level improvements.",
     "KEY: added signal quality killed by added costs.", "loss-kam"),
367: ("STRATEGY NINETEEN opens: cross-sectional momentum.",
     "Relative momentum engine.", "direction"),
372: ("Horizon5/10/20 net returns: -13.8% / -4.3% / +5.6% - costs kill fast momentum.",
     "KEY: net-of-cost horizon selection is decisive.", "loss-kam"),
377: ("Prefer a little more diversification even at the expense of some backtested SR.",
     "Diversification > point-estimate SR.", "protect"),
379: ("STRATEGY TWENTY opens: cross-sectional carry.",
     "Relative carry engine.", "direction"),
382: ("Cross-sectional carry SR about half of directional carry.",
     "Relative carry underperforms absolute carry.", "protect"),
383: ("Nothing about cross-sectional carry improves upon original carry.",
     "Author's honest null result.", "protect"),
390: ("STRATEGY TWENTY-ONE opens: breakout (Donchian-style rolling min/max).",
     "Breakout engine.", "direction"),
391: ("Properly scientific method for determining a price range.",
     "Rolling-window range definition.", "direction"),
396: ("Different breakout horizons: turnover 74.7 (10d) down to 2.0 (320d).",
     "Breakout speed/cost ladder.", "direction"),
405: ("STRATEGY TWENTY-TWO opens: value - long-horizon mean reversion.",
     "Value engine (5-year horizon).", "direction"),
407: ("Value considered over a five-year horizon.",
     "Very slow convergence horizon.", "direction"),
409: ("In-sample fitting caveat: results give an indication only.",
     "KEY: in-sample honesty for slow strategies.", "protect"),
410: ("If a premia is relatively predictable, additional returns should persist.",
     "Economic rationale = persistence test.", "direction"),
412: ("STRATEGY TWENTY-THREE opens: acceleration - second derivative of trend.",
     "Acceleration engine.", "direction"),
414: ("Acceleration2 and acceleration4 are prohibitively expensive to trade.",
     "Fast acceleration dies on costs.", "loss-kam"),
416: ("Potential criticism: acceleration too similar to EWMAC rules.",
     "Redundancy check between rules.", "protect"),
423: ("STRATEGY TWENTY-FOUR opens: skew - a case study in designing a new strategy.",
     "Full strategy-design walkthrough.", "direction"),
424: ("Need to know WHY money is made - identify the risk premia or behavioural cause.",
     "KEY: causal rationale precedes deployment.", "direction"),
425: ("Forecasts should be robust - not too sensitive to small perturbations.",
     "Robustness bar for any new forecast.", "protect"),
432: ("Distribution checked at this stage, not earlier.",
     "Sequence discipline in forecast design.", "direction"),
433: ("Average absolute forecast value 0.30 -> scalar calibration.",
     "Scalar set from realised forecast distribution.", "direction"),
439: ("Many strategies aren't great in isolation - check combinations.",
     "Portfolio context mandatory.", "direction"),
441: ("Excluded strategies exploiting seasonal/calendar effects - popular in energy but fragile.",
     "Seasonality exclusion doctrine.", "protect"),
445: ("STRATEGY TWENTY-FIVE opens: dynamic optimisation for small capital.",
     "Optimiser replaces unaffordable diversification.", "direction"),
448: ("Objective: minimise standard deviation of tracking error vs the ideal portfolio.",
     "Tracking-error objective definition.", "direction"),
449: ("The greedy algorithm: iterative single-instrument improvement.",
     "Greedy search over positions.", "direction"),
460: ("Total cost multiplied by 50 and added to tracking error.",
     "Cost-penalty calibration in optimiser.", "protect"),
463: ("Buffer: no trade if tracking error smaller than buffer.",
     "Buffered rebalancing to control turnover.", "loss-kam"),
471: ("Dynamic optimisation SR 1.06-1.22 vs static adjusted 0.73-0.94 at low capital.",
     "Dynamic optimisation beats naive small-capital allocation.", "direction"),
478: ("STRATEGY TWENTY-SIX opens: fast mean reversion.",
     "Fast MR engine.", "direction"),
480: ("Multi-year horizons: mean reversion works but results not statistically significant.",
     "Slow MR: real but statistically weak.", "protect"),
481: ("Most tested fast strategies had very low or negative returns even before costs.",
     "KEY: fast MR pre-cost fragility.", "protect"),
489: ("Unwise to leave limit orders on the book overnight.",
     "Overnight limit-order risk.", "protect"),
495: ("Daily strategies have slow alpha decay - we can take our time about execution.",
     "Alpha-decay-aware execution doctrine.", "direction"),
497: ("Mean reversion suffers in March 2020, Q1 2022, late 2014.",
     "MR crisis regime documented.", "protect"),
501: ("STRATEGY TWENTY-SEVEN opens: safer fast mean reversion.",
     "Safety-engineered MR variant.", "direction"),
502: ("MR trades directly against the current trend - a very nice diversifier alongside trend.",
     "MR as trend diversifier.", "direction"),
503: ("If price rises above the equilibrium we do NOT go short - asymmetric safety rule.",
     "Asymmetric entry = MR safety valve.", "protect"),
505: ("Safer MR: drawdowns -11.5% -> -8.1%, SR improved.",
     "Safety modifications measurably improve tails.", "loss-kam"),
508: ("Hard to backtest a limit-order strategy that effectively trades continuously.",
     "KEY: backtest fidelity limit for continuous limit strategies.", "protect"),
509: ("Would I trade this with my own money? Yes, absolutely - but with caveats.",
     "Author's strongest endorsement, caveated.", "direction"),
511: ("Path dependence: today's forecast depends on yesterday's forecast.",
     "MR forecast path-dependence documented.", "protect"),
515: ("STRATEGY TWENTY-EIGHT opens: cross instrument spreads.",
     "Spread engine.", "direction"),
523: ("Focus on outright risk rather than market-related risk for spreads.",
     "Spread risk measurement simplification.", "direction"),
531: ("Word of warning for wannabe fixed income spread traders - ratio construction matters.",
     "KEY: spread construction warning.", "protect"),
538: ("Execute spread legs as close to simultaneously as possible - avoid partial unhedged exposure.",
     "KEY: legging risk doctrine.", "protect"),
534: ("Bitcoin vs Gold spread slightly negative - 'digital Gold' not as shiny as thought.",
     "Cross-asset correlation reality check.", "protect"),
554: ("STRATEGY TWENTY-NINE opens: cross instrument triplets.",
     "Triplet (butterfly) engine.", "direction"),
567: ("Triplets = supercharged spreads: everything bad for spreads is worse here.",
     "KEY: triplet risk amplification warning.", "protect"),
572: ("STRATEGY THIRTY opens: calendar trading strategies.",
     "Calendar/term-structure engine.", "direction"),
573: ("Far expiry has just 3% of front expiry's volume and open interest.",
     "KEY: far-expiry liquidity trap.", "protect"),
585: ("Each spread trades around some equilibrium for long periods.",
     "Spread equilibrium behaviour documented.", "direction"),
598: ("TACTIC ONE opens: contract selection and rolling.",
     "Tactics part begins.", "direction"),
602: ("Many futures are seasonal - ags and energy clearly.",
     "Seasonality inventory for roll planning.", "direction"),
605: ("Difficult to summarise contract-selection factors into one cohesive rule.",
     "Contract choice = multi-factor judgement.", "protect"),
606: ("Best: choose the expiry with the best carry forecast.",
     "Carry-forecast-driven expiry selection.", "direction"),
608: ("Does it matter when you roll? Research approached by fund colleagues.",
     "Roll timing studied seriously.", "direction"),
611: ("Two problems with rolling via separate trades: cost and doubled-up overnight exposure.",
     "KEY: separate-leg roll = cost + gap risk.", "protect"),
615: ("Several prosecutions of traders implicated in roll-marking activity.",
     "Roll manipulation = legal red line.", "protect"),
617: ("'If you can't measure it, you can't manage it' - advanced cost modelling.",
     "Cost measurement doctrine.", "direction"),
621: ("Even single-contract trades can be 1.5% of daily volume - constant strategy flow moves markets.",
     "Market impact from repeated small flow.", "protect"),
625: ("Fast directional strategies can't use the execution algo - need trading ladders.",
     "Execution architecture per strategy speed.", "direction"),
627: ("People with more capital have limit orders closer together - capital buys execution quality.",
     "Capital scale improves fill quality.", "protect"),
629: ("TACTIC THREE opens: cash and compounding.",
     "Account mechanics.", "direction"),
632: ("Broker bankruptcy risk - diversify counterparty exposure.",
     "Counterparty risk doctrine.", "protect"),
645: ("Running the account like a hedge fund: 0% management fee, 100% performance fee.",
     "High-watermark self-compounding scheme.", "direction"),
648: ("TACTIC FOUR opens: risk management.",
     "Risk management capstone.", "direction"),
651: ("Except strategy twenty-five, none of the strategies care about portfolio-level risk.",
     "Portfolio-level risk needs its own layer.", "protect"),
659: ("Maximum leverage 20 still scarily high - multiplier kicks in ~5% of the time.",
     "Leverage caps with rare-trigger design.", "loss-kam"),
663: ("Best of all: completely avoid instruments with very low volatility.",
     "KEY: min-vol instrument exclusion.", "loss-kam"),
666: ("Position limits illustrated with Eurodollar example.",
     "Hard position limits per instrument.", "loss-kam"),
670: ("Going over position limits is a clue something is going wrong.",
     "Limits as anomaly detectors.", "protect"),
681: ("APPENDIX B: back-adjusting futures price series - full construction.",
     "Reference implementation of back-adjustment.", "direction"),
}

CHAPTERS = {
    'front': (1, 19), 'P1-open': (20, 21),
    'S1': (22, 67), 'S2': (68, 93), 'S3': (94, 118), 'S4': (119, 148),
    'S5': (149, 163), 'S6': (164, 177), 'S7': (178, 190), 'S8': (191, 201),
    'S9': (202, 232), 'S10': (233, 264), 'S11': (265, 276),
    'P2-open': (277, 278),
    'S12': (279, 296), 'S13': (297, 306), 'S14': (307, 316), 'S15': (317, 330),
    'S16': (331, 342), 'S17': (343, 355), 'S18': (356, 366), 'S19': (367, 378),
    'S20': (379, 387),
    'P3-open': (388, 389),
    'S21': (390, 404), 'S22': (405, 411), 'S23': (412, 422), 'S24': (423, 444),
    'S25': (445, 475),
    'P4-open': (476, 477),
    'S26': (478, 500), 'S27': (501, 512),
    'P5-open': (513, 514),
    'S28': (515, 553), 'S29': (554, 571), 'S30': (572, 595),
    'P6-open': (596, 597),
    'T1': (598, 615), 'T2': (616, 628), 'T3': (629, 647), 'T4': (648, 671),
    'glossary': (672, 676), 'appendices': (677, 698), 'back': (699, 703),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 704):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank page.', 'seekh': 'No content.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'glossary':
        entries.append({'page': p, 'kya': 'Glossary of terms.', 'seekh': 'Definitions only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'appendices':
        if p in CUR:
            kya, seekh, torch = CUR[p]
        elif p == 677:
            kya, seekh, torch = 'Appendices divider.', 'Navigation only.', 'none'
        else:
            h = head(p)
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
        entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})
        continue
    if ch == 'back':
        entries.append({'page': p, 'kya': 'Acknowledgements / publishing details.', 'seekh': 'Context only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if p in CUR:
        kya, seekh, torch = CUR[p]
        if isinstance(torch, str) and torch not in ('loss-kam', 'protect', 'direction', 'none'):
            torch = 'direction'
        if seekh == 'Choose the expiry with the best carry forecast.':
            torch = 'direction'
    else:
        h = head(p)
        if ch in ('front', 'P1-open', 'P2-open', 'P3-open', 'P4-open', 'P5-open', 'P6-open'):
            kya = 'Front/part-divider/TOC/reviews: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
    entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book9_cadv',
    'book': "BOOK#9 Advanced Futures Trading Strategies: 30 fully tested strategies - Robert Carver (2023)",
    'created': '2026-12-08',
    'exp': 'exp312 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
    'pages_total': 703,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'note': 'PDF page = fulltext ===PAGE n=== (books/carver_advanced_fulltext.txt); structure = 30 strategies (S1-S30) + 4 tactics (T1-T4), no chapter openers.',
}
counts, tc = {}, {}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 704)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
}
json.dump(pm, open('harness/data/book9_carver_advanced/pagemap_book9_cadv.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts, '| torch:', tc)

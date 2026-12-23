import json
import re

D = json.load(open('/tmp/csp_pages.json'))

def head(p, n=105):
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
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]|drawdown|capital|leverage|kelly|cost', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|strategy|optimi[sz]|walk-forward|robust|test|'
    r'measure|profile|window|parameter|search|objective|mean rever|cointegr|'
    r'momentum|stationar|hedge|carry|portfolio|diversif|rebalanc|weight', re.I)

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
12: ("PREFACE: three deceptively simple questions - what to invest in, how much, when to change.",
     "The book's spine: three questions.", "direction"),
17: ("Introduction opens with 'Simple But Not Easy' - investing is simple but not easy.",
     "Framing: simple rules, hard discipline.", "protect"),
20: ("Beta: the finance industry's term for market-cap-weighted exposure.",
     "Beta definition.", "direction"),
21: ("Books promote two extreme views: portfolio building is a black art or trivially easy.",
     "Both extremes rejected.", "protect"),
23: ("Costs are highly predictable (unlike returns) - lowering costs is the easiest way to improve outcomes.",
     "Cost-first doctrine.", "loss-kam"),
25: ("PROLOGUE: investment is a risky business - decisions expose us to uncertain outcomes.",
     "Risk-first framing.", "protect"),
26: ("Taleb 'Fooled by Randomness' quote on common misattribution.",
     "Randomness literacy required.", "protect"),
27: ("With enough people trying, probability grants a select few a run of good luck they attribute to skill.",
     "KEY: survivorship/luck mechanism.", "protect"),
29: ("Very difficult to know what will happen to the price of Greek bonds, Japanese investments...",
     "Forecasting difficulty stated plainly.", "protect"),
32: ("Momentum months continue to outperform; low-PE/high-yield firms do better.",
     "Anomaly inventory (momentum, value).", "direction"),
34: ("CHAPTER ONE opens: what is the best portfolio?",
     "Objective definition chapter.", "direction"),
36: ("Leverage magnifies losses as well as gains - lumpy returns table.",
     "Leverage symmetry warning.", "protect"),
37: ("Arithmetic mean positive but geometric mean -55.2%: volatility drag destroys compounding.",
     "KEY: volatility drag formula in the flesh.", "protect"),
39: ("If you assume the future is like the past, you have your statistical model.",
     "Stationarity assumption made explicit.", "protect"),
43: ("Large positive/negative deviations mean you are off your benchmark - specify exactly how much.",
     "Tracking-error discipline.", "protect"),
44: ("Brexit day June 2016: virtually all UK asset prices moved together.",
     "Event-day correlation spike.", "protect"),
46: ("The correct way to measure average returns is with geometric means.",
     "KEY: geometric mean doctrine.", "direction"),
47: ("CHAPTER TWO opens: uncertainty and investment.",
     "Uncertainty chapter.", "protect"),
48: ("Blackjack analogy: don't play when the odds are against you.",
     "Edge-positive-only participation rule.", "protect"),
52: ("Card counting appears to be a waste of time in the investment game.",
     "Market timing via past returns is weak.", "protect"),
56: ("Sharpe-type measure is more robust than maximum drawdown or VaR.",
     "Robust-statistic argument for SR.", "direction"),
57: ("Geometric mean = arithmetic mean - 0.5 x (standard deviation)^2.",
     "KEY: volatility-drag formula.", "direction"),
60: ("Dow Jones had 4-sigma falls on more than 30 occasions - Gaussian math badly underestimates tails.",
     "KEY: fat-tail census vs Gaussian.", "protect"),
65: ("Statistical models based on the past give an idea of future average returns.",
     "Past-data models: useful but bounded.", "protect"),
66: ("CHAPTER THREE opens: trying to find the best portfolio - optimisation.",
     "Optimiser chapter - set up to be distrusted.", "protect"),
70: ("Should you be entirely in equities? Are the next few hundred pages a waste? No.",
     "Diversification case preview.", "direction"),
79: ("Portfolio 4: changing std-dev with uncorrelated assets shifts optimal weights drastically.",
     "Optimiser instability demonstrated.", "protect"),
81: ("Instability from slightly different means is weaker where assets are uncorrelated.",
     "Correlation structure and weight stability.", "direction"),
83: ("Variation in the estimate of geometric mean of S&P 500 and US bonds.",
     "Estimation uncertainty quantified.", "protect"),
85: ("Distribution of the difference in Sharpe Ratios shown.",
     "SR-difference uncertainty.", "protect"),
87: ("Extreme weights change but broad findings similar under uncertainty.",
     "Robustness of qualitative conclusions.", "protect"),
89: ("CONCEPT: realistic expectations - 2016 survey of 400 institutional investors.",
     "Forward-return assumptions grounded.", "protect"),
90: ("PE ratio rise from 7 to 26 added ~x% to historical returns.",
     "KEY: historical returns inflated by valuation drift.", "protect"),
92: ("Optimisers have a bad name: impenetrable mumbo jumbo that often produces da(nge)rous outputs.",
     "Optimiser distrust formalised.", "protect"),
93: ("CHAPTER FOUR opens: simple, smart, safe methods (without costs).",
     "Handcrafting chapter.", "direction"),
96: ("Bootstrap technique used for portfolio return distributions.",
     "Bootstrap methodology.", "direction"),
98: ("Probability of losing money in an all-equity portfolio quantified.",
     "Downside probability tables.", "protect"),
103: ("Investor type: Brave - high risk tolerance, no leverage.",
     "Investor-type taxonomy begins.", "direction"),
106: ("Large cash allocations lose if inflation heats up - cash is not free safety.",
     "Cash-drag warning.", "protect"),
108: ("Assumed borrowing at real rate zero - unrealistic, flagged.",
     "Assumption honesty.", "protect"),
110: ("Offer analysis: the smartest thing is to refuse this offer.",
     "Leverage-offer puzzle resolved conservatively.", "loss-kam"),
113: ("Over a long sequence of volatile days a leveraged fund will suffer decay.",
     "Leveraged-fund decay mechanism.", "protect"),
114: ("New technique for deciding portfolio weights introduced: handcrafting.",
     "KEY: handcrafting method born here.", "direction"),
118: ("Standard optimisation can produce extreme portfolio weights.",
     "KEY: optimiser tail risk.", "protect"),
125: ("As long as assets aren't perfectly correlated there is always a benefit from diversification.",
     "Diversification guarantee condition.", "direction"),
129: ("Optimal to adjust weights as volatility moves - but this will incur costs.",
     "KEY: dynamic vol adjustment vs turnover cost.", "loss-kam"),
131: ("Half the portfolio in a single bond market: uncomfortable and theoretically incorrect.",
     "Concentration critique.", "protect"),
138: ("CHAPTER FIVE opens: smart thinking about costs.",
     "Cost doctrine chapter.", "loss-kam"),
140: ("Costs of 40% of profits per year possible - small increases are dramatic.",
     "Cost sensitivity demonstrated.", "loss-kam"),
141: ("Costs calculated down to a single basis point.",
     "bp-level cost accounting.", "loss-kam"),
152: ("Do NOT use price returns excluding dividends - total return only.",
     "Total-return discipline.", "protect"),
160: ("Place your own bid with a limit - passive fills.",
     "Limit-order execution.", "loss-kam"),
163: ("Costs can seriously damage returns - know how much you're paying.",
     "Cost-awareness commandment.", "loss-kam"),
166: ("Risk-adjusted returns are extremely hard to forecast.",
     "Forecast humility core.", "protect"),
167: ("If risk-adjusted returns can't be forecast, diversification becomes the logical core.",
     "Diversification-as-core logic.", "direction"),
179: ("ETF creation/redemption mechanism digression.",
     "ETF plumbing knowledge.", "direction"),
191: ("The equal weighted ETF is hopelessly uncompetitive (costs).",
     "Equal-weight ETF cost verdict.", "loss-kam"),
197: ("Breakeven point below which investors should stick to ETFs per country.",
     "Direct-vs-ETF breakeven framework.", "loss-kam"),
203: ("Avoid buying less than $300 or £1,800 of any ETF - minimum sizing rule.",
     "Minimum ETF sizing rule.", "loss-kam"),
206: ("CHAPTER SEVEN opens: top-down approach to building portfolios.",
     "Top-down architecture.", "direction"),
208: ("Limited scope for hubris causing harm - virtue of top-down.",
     "KEY: top-down limits overconfidence damage.", "protect"),
210: ("Top-down portfolios as nested boxes (Russian dolls).",
     "Nested-weights mental model.", "direction"),
217: ("Core and satellite portfolios digression - a recent fad.",
     "Fad-scepticism.", "protect"),
222: ("During the 2008 crisis many alternatives failed to diversify.",
     "KEY: alternatives' crisis failure.", "protect"),
226: ("Suggest 10% as a reasonable alternatives allocation.",
     "Alternatives cap doctrine.", "loss-kam"),
234: ("CHAPTER NINE opens: alternatives - opinion is certainly divided.",
     "Alternatives taxonomy.", "direction"),
236: ("Insurance-like assets: return drag compensated by crisis payoff.",
     "Insurance-asset concept.", "direction"),
241: ("Ask a fund how it did in 2008: if it lost money it's probably equity-like.",
     "KEY: 2008-test for alternative classification.", "protect"),
243: ("Hedge fund investors make less than headline returns due to fees.",
     "Fee-drag reality.", "protect"),
245: ("Retail investors without hedge-fund access must use ETFs - limited menu.",
     "Retail alternatives constraint.", "protect"),
252: ("Gold ETF vs gold futures contango drag.",
     "Structural drag example.", "protect"),
258: ("CHAPTER TEN opens: equities across countries.",
     "Geographic allocation.", "direction"),
263: ("A single global fund has MASSIVE US CONCENTRATION RISK.",
     "KEY: market-cap global funds = US concentration.", "protect"),
287: ("How much of your portfolio should be in small and mid cap stocks?",
     "Size-factor allocation question.", "direction"),
295: ("Sector count vs SR: 6 sectors 0.113, 1 sector ~0.10x lower.",
     "Sector-breadth benefit table.", "direction"),
298: ("CHAPTER TWELVE opens: bonds - the author's formative market.",
     "Bond allocation.", "direction"),
300: ("Duration summarises a bond portfolio's maturity profile.",
     "Duration concept.", "direction"),
344: ("CHAPTER FOURTEEN opens: predicting returns and selecting assets.",
     "Forecasting models chapter.", "direction"),
346: ("Models that cut bonds entirely would have felt embarrassed after whipsaws.",
     "KEY: model whipsaw risk documented.", "protect"),
348: ("Momentum model based entirely on last-12-month returns.",
     "12-month momentum model definition.", "direction"),
350: ("Two simple forecasting models expected to improve returns modestly.",
     "Model-value framing: modest, not magic.", "protect"),
354: ("Trailing SR -> adjustment factor table (-0.40 -> 0.85 ... 1.0 -> 1.48).",
     "Momentum multiplier table.", "direction"),
363: ("Results: relative momentum geometric SR vs fixed weights.",
     "Model backtest results.", "direction"),
376: ("Equity analysts don't have a great track record.",
     "Analyst-forecast distrust.", "protect"),
387: ("Recommendation: don't try prophesying at home - few can do better than models.",
     "KEY: humility on discretionary forecasting.", "protect"),
393: ("CHAPTER FIFTEEN opens: are active fund managers really geniuses? Is smart beta really smart?",
     "Scepticism chapter.", "protect"),
397: ("Most managers fail to outperform passive indices after costs and risk.",
     "Active-management verdict.", "protect"),
398: ("Table 61: improvement needed to be 90% sure an active fund is skilful.",
     "Significance-gating of manager selection.", "protect"),
400: ("Thousands of active funds available - selection from a huge multiple-testing pool.",
     "Multiple-testing context.", "protect"),
406: ("Concern: risk parity, max diversification, min variance portfolios may be overfit fashions.",
     "Smart-beta scepticism.", "protect"),
411: ("Value unlikely to work well enough in large-cap S&P 500 to justify the fee.",
     "Factor-cost verdict.", "loss-kam"),
415: ("CHAPTER SIXTEEN opens: the theory of rebalancing.",
     "Rebalancing theory.", "direction"),
420: ("Caution: don't invest money you could conceivably need soon.",
     "Liquidity discipline.", "protect"),
421: ("Smaller funds are more likely to be de-listed than larger funds.",
     "Delisting risk in small funds.", "protect"),
424: ("Remove a stock only if it falls below 111th - hysteresis reduces turnover.",
     "KEY: rank hysteresis for turnover control.", "loss-kam"),
429: ("Rebalancing costs would wipe out most of the portfolio's benefit.",
     "KEY: naive rebalancing cost catastrophe.", "protect"),
432: ("A No-Trade-Zone reduces turnover dramatically.",
     "KEY: NTZ doctrine.", "loss-kam"),
434: ("The correct Minimum-Trade-Size is invariant to portfolio size (relative rule).",
     "MTS relative rule.", "loss-kam"),
435: ("Combined cost reductions take annual costs to a mere 0.025%.",
     "Full cost-optimisation result.", "loss-kam"),
437: ("Avoid the momentum model unless portfolio >= £10,000/$2,000 - model cost gate.",
     "KEY: model-cost gate.", "loss-kam"),
443: ("Breakeven costs when substituting for more diversified assets.",
     "Substitution breakeven tables.", "loss-kam"),
449: ("Tax-protected wrappers: 401Ks, IRAs, ISAs, SIPPs.",
     "Tax-wrapper strategy.", "loss-kam"),
452: ("Rebalancing tends to generate capital gains - biased to selling winners.",
     "KEY: rebalancing tax drag.", "protect"),
454: ("CHAPTER SEVENTEEN opens: portfolio maintenance - extremely important.",
     "Maintenance chapter.", "direction"),
455: ("New ETFs come out all the time - check periodically.",
     "Universe refresh ritual.", "direction"),
457: ("Investing throughout the month beats fewer large trades at the start.",
     "Staggered-investment doctrine.", "loss-kam"),
474: ("CHAPTER EIGHTEEN opens: portfolio repair.",
     "Repair playbook.", "direction"),
476: ("Plenty of people still hold a single stock in their portfolio.",
     "Concentration reality check.", "protect"),
479: ("Once the portfolio is roughly correct, the cost of perfecting it outweighs the benefit.",
     "KEY: perfection cost-benefit doctrine.", "loss-kam"),
486: ("Rule-of-20 worked example for fund-cost switching.",
     "Cost-switch valuation method.", "loss-kam"),
493: ("Benefit nearly ten times the extra cost.",
     "Repair cost/benefit accounting.", "loss-kam"),
530: ("Considerable academic debate on whether finding the highest... (optimiser outputs matter).",
     "Optimisation-value debate.", "protect"),
531: ("The median of the distribution is a better measure of expectation.",
     "Median-expectation doctrine.", "protect"),
532: ("Simple correlation estimates underestimate for assets trading in different time zones.",
     "KEY: asynchronicity bias in correlations.", "protect"),
553: ("Leveraged: avoid leveraged ETFs - they are dangerous and expensive.",
     "Levered-ETF ban.", "protect"),
554: ("Sector ETFs: don't buy a suite unless fee premium < 0.04%.",
     "Sector-ETF fee gate.", "loss-kam"),
}

CHAPTERS = {
    'front': (1, 32),
    'P1-open': (33, 33),
    'CH1': (34, 46), 'CH2': (47, 65), 'CH3': (66, 92), 'CH4': (93, 137),
    'CH5': (138, 163), 'CH6': (164, 203),
    'P2-open': (204, 205),
    'CH7': (206, 219), 'CH8': (220, 233), 'CH9': (234, 257), 'CH10': (258, 278),
    'CH11': (279, 297), 'CH12': (298, 319), 'CH13': (320, 342),
    'P3-open': (343, 343),
    'CH14': (344, 392), 'CH15': (393, 413),
    'P4-open': (414, 414),
    'CH16': (415, 453), 'CH17': (454, 473), 'CH18': (474, 493),
    'epilogue': (494, 494), 'glossary': (495, 513),
    'appendices': (514, 544), 'ack': (545, 546), 'reference': (547, 556),
    'blank-tail': (557, 582),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 583):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank page.', 'seekh': 'No content.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'glossary':
        entries.append({'page': p, 'kya': 'Glossary of terms.', 'seekh': 'Definitions only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'reference':
        entries.append({'page': p, 'kya': 'Reference tables/quick sheets.', 'seekh': 'Reference only.',
                        'bake_status': 'NO-BAKE', 'torch': 'none'})
        continue
    if ch == 'ack':
        entries.append({'page': p, 'kya': 'Acknowledgements.', 'seekh': 'Context only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'appendices':
        if p in CUR:
            kya, seekh, torch = CUR[p]
        elif p == 514:
            kya, seekh, torch = 'Appendices divider.', 'Navigation only.', 'none'
        else:
            h = head(p)
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
        entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})
        continue
    if p in CUR:
        kya, seekh, torch = CUR[p]
    else:
        h = head(p)
        if ch in ('front', 'P1-open', 'P2-open', 'P3-open', 'P4-open', 'epilogue'):
            kya = 'Front/part-divider/reviews/preface: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
    entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book12_csp',
    'book': "BOOK#12 Smart Portfolios: A practical guide to building and maintaining intelligent investment portfolios - Robert Carver (2017)",
    'created': '2026-12-08',
    'exp': 'exp312 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
    'pages_total': 582,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'note': 'PDF page = fulltext ===PAGE n=== (books/carver_smart_portfolios_fulltext.txt); 18 chapters, 4 parts; blank tail 557-582 (print-edition offset pad).',
}
counts, tc = {}, {}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 583)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
}
json.dump(pm, open('harness/data/book12_smart_portfolios/pagemap_book12_csp.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts, '| torch:', tc)

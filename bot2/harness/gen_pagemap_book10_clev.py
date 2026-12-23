import json
import re

D = json.load(open('/tmp/clev_pages.json'))

def head(p, n=110):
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
    r'momentum|stationar|hedge|kalman|bollinger|adf|hurst|carry|breakout|crossover', re.I)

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
15: ("PREFACE: leverage defined - use borrowed capital expecting profits > cost.",
     "Leverage is the book's central subject and central danger.", "protect"),
17: ("Product inventory: futures, CFDs, spread betting, margin stocks, spot FX.",
     "Product taxonomy for leveraged trading.", "direction"),
18: ("Systematic Trading systems need at least 100k; the Starter System needs far less.",
     "Capital-tiering: Starter System = retail entry point.", "direction"),
22: ("All quoted research is on amateur traders, not professionals.",
     "KEY: evidence base caveat - amateur loss statistics.", "protect"),
25: ("Easy access to huge leverage is superficially attractive but dangerous for amateurs.",
     "KEY: leverage access = the retail trap.", "protect"),
27: ("A trader pessimistic about likely performance will limit trading and avoid excess leverage.",
     "Calibrated pessimism = protective behaviour.", "loss-kam"),
29: ("CHAPTER ONE opens: types of leveraged trading products.",
     "Product fundamentals begin.", "direction"),
41: ("Funding spread example: interest paid on borrowed position each month.",
     "Financing cost mechanics.", "protect"),
43: ("Short sellers earn interest on proceeds - at least in theory; many brokers do not pay.",
     "Short rebate is broker-dependent.", "protect"),
47: ("FX moved ~6% but leveraged return was 65.3%.",
     "Leverage amplification example.", "protect"),
50: ("Trading vs gambling distinction examined.",
     "Trading with rules != gambling.", "direction"),
51: ("Most traders must worry about tax.",
     "Tax is a real cost line.", "protect"),
56: ("Margin calls exist with futures; deposit sized to survive drawdowns.",
     "Margin call mechanics.", "protect"),
61: ("Going long GBPUSD at 1.3333 = going short USDGBP at 0.75.",
     "FX pair duality math.", "direction"),
63: ("Trading-desk theatre: multiple monitors with dazzling coloured lines.",
     "Complexity theatre is not edge.", "protect"),
64: ("Even the more complex systems can be deployed with free data and a spreadsheet.",
     "KEY: simplicity doctrine - no exotic tooling needed.", "direction"),
66: ("Broker safety: capital backing and implicit/explicit government guarantee.",
     "Counterparty due-diligence checklist.", "protect"),
68: ("Missed stop loss: the stop is an instruction, fills can slip through gaps.",
     "Stop-loss execution risk.", "protect"),
70: ("MF Global bankruptcy 2011 - broker failure is real, funds were trapped.",
     "KEY: real broker-bankruptcy case.", "protect"),
71: ("How much money do you need for the Starter System?",
     "Minimum capital question answered concretely.", "protect"),
73: ("Trading systems have two jobs: open/close decisions and position sizing.",
     "System = entry rule + sizing rule.", "direction"),
75: ("Beginners should delegate decisions to systematic trading rules.",
     "Discretion ban for novices.", "protect"),
76: ("Following rules rigorously avoids human failings: too much risk, too much trading.",
     "KEY: rigour beats intuition.", "loss-kam"),
78: ("Trade daily for $500/week or hourly for $4,000? Faster trading has costs.",
     "KEY: trading faster is not free money - speed/cost trade.", "loss-kam"),
83: ("Stop loss: designed to limit losses, sized by position sizing rule.",
     "Stop-loss role definition.", "protect"),
84: ("Daily profits are small relative to risk, even for exceptional traders.",
     "Expectation calibration: edge is small.", "protect"),
85: ("HEALTH WARNING: market returns are badly behaved, do not fit neat statistical assumptions.",
     "KEY: distributional fragility of all backtest math.", "protect"),
90: ("Forum quote: 'my daily target is $1,000 per day' - the daily-target fallacy.",
     "Daily targets = overtrading fuel.", "protect"),
91: ("Most traders assume you should always take more risk if you can - wrong.",
     "Risk target is a choice with survival consequences.", "protect"),
92: ("Leverage table: -5.65% total return at factor 1 vs -100% at high leverage.",
     "Leverage turns recoverable losses into ruin.", "protect"),
94: ("Optimal risk target = (r - b)/s - the SR-derived leverage formula.",
     "Kelly-style optimal sizing formula.", "direction"),
96: ("All costs calculated in risk-adjusted terms: annual proportion of target risk.",
     "Cost unit = fraction of risk target, the book's core cost metric.", "direction"),
97: ("Holding costs: funding spread, borrowing fees, roll costs.",
     "Cost taxonomy part 1: holding.", "protect"),
100: ("The cost of carry is NOT equal to the holding cost.",
     "KEY: carry vs holding-cost distinction.", "protect"),
101: ("CHAPTER FIVE opens: the Starter System.",
     "The flagship starter strategy.", "direction"),
103: ("'Forex trading is faster, more risky, but may be more profitable' - extremely poor advice.",
     "Author debunks retail Forex marketing.", "protect"),
106: ("Figure 2: statistical uncertainty of Sharpe ratio estimates per instrument.",
     "KEY: SR estimates have wide error bars.", "protect"),
108: ("The one-third of costs rule: a speed limit on trading.",
     "KEY DOCTRINE: spend max 1/3 of expected return on costs.", "loss-kam"),
110: ("Why spot FX is often expensive to trade despite accessibility.",
     "Accessible != cheap.", "protect"),
115: ("Starter System expected to trade only ~5.4 times per year.",
     "Ultra-low turnover by design.", "loss-kam"),
119: ("The opening rule is simple and objective; used by many professionals.",
     "Rule-selection criteria: simple, objective, professionally validated.", "direction"),
120: ("How do we choose the right pair of crossover lengths?",
     "MA-pair selection framework.", "direction"),
122: ("Faster crossovers are more expensive - cost depends on the product.",
     "Cost-per-speed varies by instrument.", "protect"),
124: ("Faster crossovers avoided: prohibitively expensive for most products.",
     "KEY: speed limit applied to rule selection.", "loss-kam"),
128: ("Prudent leverage factor = Maximum bearable loss / worst possible instrument loss.",
     "KEY: leverage formula anchored to worst-case loss.", "loss-kam"),
131: ("24% risk could be far too high; back-tested returns cannot precisely forecast the future.",
     "Backtest humility in risk targeting.", "protect"),
132: ("The LOWEST and most conservative risk target from the list is the one to use.",
     "Same min-constraint rule as Advanced book.", "loss-kam"),
140: ("Instrument choice should not be personal whims; same discipline as system rules.",
     "Instrument selection discipline.", "protect"),
141: ("Stop loss story: catching a profitable trend, staying in during the trade.",
     "Stop-loss framing.", "direction"),
148: ("Makes no sense to set an arbitrary constant percentage stop without considering the system.",
     "KEY: stops must be system-consistent, not arbitrary.", "protect"),
153: ("Extremely sceptical that discretionary trade selection can beat the rule success rate.",
     "Discretion overlay scepticism.", "protect"),
157: ("NEVER trade with borrowed money; only capital you can afford to lose.",
     "Capital-preservation commandment.", "protect"),
168: ("If the 16-day MA is higher than the 64-day go long; lower go short.",
     "The Starter System's actual rule.", "direction"),
202: ("CHAPTER SEVEN opens: adding new markets.",
     "Diversification part begins.", "direction"),
204: ("Lower risk is nice, but most traders would prefer higher expected return.",
     "Diversification's real payoff = return per unit risk.", "direction"),
206: ("Formula 19: r = (SR x s) + b for comparing instrument additions.",
     "Expected-return math for universe expansion.", "direction"),
207: ("Cynicism is a very desirable quality in any trader.",
     "KEY: scepticism doctrine.", "protect"),
208: ("Performance expectation when trading two instruments.",
     "Diversification math in practice.", "direction"),
211: ("Asset-class correlation matrix: bonds/STIR 0.4, others ~0.1.",
     "Correlation assumptions for handcrafting.", "direction"),
212: ("Add instruments from other asset classes until capital or menu runs out.",
     "Universe-building algorithm.", "direction"),
215: ("Strong preference to avoid volatility (high correlation, cost issues).",
     "Asset-class exclusion reasoning.", "protect"),
218: ("Single asset class means lower instrument diversification multiplier.",
     "IDM shrinks without breadth.", "protect"),
220: ("When capital-constrained, remove the last instrument you added.",
     "Universe-shrinking rule.", "loss-kam"),
221: ("IDM: the factor used to calculate target risk on individual instruments.",
     "IDM definition.", "direction"),
222: ("Higher IDM values increase leverage.",
     "IDM-leverage link.", "protect"),
224: ("In backtests the SR from higher diversification is lower than theoretically expected.",
     "KEY: theoretical diversification benefit overstates reality.", "protect"),
230: ("Frequent capital-threshold crossing causes extra costs from constantly closing/reopening trades.",
     "KEY: universe churn cost - hysteresis needed.", "loss-kam"),
232: ("CHAPTER EIGHT opens: adding new trading rules.",
     "Rule diversification part.", "direction"),
233: ("Traders love complexity because it validates their search effort.",
     "KEY: complexity as ego validation - the psychological trap.", "protect"),
234: ("If additional rules don't provide higher returns, why bother?",
     "Marginal-rule value question posed.", "protect"),
236: ("More diversification from a few instruments than from the same number of rules.",
     "KEY: instrument breadth > rule breadth.", "direction"),
238: ("Breakout formula: rolling max/min over N days.",
     "Breakout rule definition.", "direction"),
240: ("Selecting the right N for breakouts involves the same cost tradeoffs.",
     "Breakout speed/cost tradeoff.", "direction"),
242: ("Carry: the return you expect if asset prices remain static.",
     "Carry definition.", "direction"),
250: ("Only one recommended solution for rule-position conflicts: trade separately - AVOID combining.",
     "Position-conflict resolution doctrine.", "protect"),
252: ("Risk-target table by number of rules: 3 rules 15%, 4-9 17%, 10+ 17.5%.",
     "Rule-count risk ladder.", "direction"),
255: ("We can safely ignore pre-cost performance and capital requirements in rule selection.",
     "Simplification: cost-adjusted screening only.", "direction"),
261: ("If a rule loses money with statistically significant losses, drop it - but with care.",
     "Rule-retirement criterion.", "protect"),
267: ("Take a weighted average of your rules to determine the combined forecast.",
     "Forecast-weighted combination.", "direction"),
268: ("Evidence: dropping the stop loss improves Starter System performance by ~13%.",
     "KEY: stop-loss cost quantified - doctrine conflict with CH5 stop.", "protect"),
282: ("CHAPTER TEN opens: position adjustment - non-binary trading.",
     "Continuous sizing part.", "direction"),
284: ("Non-binary trading only makes sense combined with continuous forecasts.",
     "Framework link between forecasts and sizing.", "direction"),
287: ("Notional exposure = [(forecast/10) x risk target x capital] / instrument risk %.",
     "The continuous sizing formula.", "direction"),
288: ("What's wrong with large forecasts - capped at 20x average for reasons.",
     "KEY: forecast capping rationale.", "protect"),
289: ("Thailand 1997: 11% interest rates vs 6% US produced extreme carry forecasts.",
     "Carry forecast extremes = regime artefacts.", "protect"),
292: ("Scaling factors for MAC pairs: 8,32 -> 83.84 ... 64,256 -> 25.28.",
     "Per-speed forecast scalars.", "direction"),
296: ("If you lost half your money you'd be down to two contracts - minimum position granularity.",
     "Small-account granularity problem.", "protect"),
298: ("Current position nearly three times larger than it should be.",
     "Position-drift example - adjustment necessity.", "protect"),
306: ("Check daily that exposure implied by open positions hasn't deviated from ideal.",
     "Daily position-audit ritual.", "direction"),
308: ("Adjust when actual exposure deviates by 10% of average exposure.",
     "Buffered adjustment threshold.", "loss-kam"),
311: ("Keeping a tiny position after the forecast changed sign makes no sense.",
     "Sign-flip handling in continuous sizing.", "protect"),
313: ("CHAPTER ELEVEN opens: what next after the Starter System.",
     "Progression roadmap.", "direction"),
315: ("Do not commit chapter-three sins: excessive risk, too-fast trading, trusting backtests blindly.",
     "KEY: the three sins recap.", "protect"),
316: ("Semi-automatic trader: hybrid of person and machine.",
     "Discretion-overlay framework.", "direction"),
320: ("The SR you can be reasonably confident of achieving given what you've done.",
     "Expectation-shrunk SR concept.", "protect"),
321: ("Expected Sharpe ratio capped at 1.0 even when theory says higher.",
     "KEY: SR cap = anti-optimism doctrine.", "protect"),
324: ("If volatility target and stop loss fraction are too high, they must be reduced.",
     "Parameter sanity ceiling.", "loss-kam"),
326: ("EPILOGUE: 'A little learning is a dangerous thing' - Pope.",
     "Closing warning on partial knowledge.", "protect"),
350: ("Smarter execution to avoid paying the spread.",
     "Execution alpha introduction.", "loss-kam"),
352: ("The solution to capture the spread is limit orders inside the quote.",
     "Limit-order execution tactic.", "loss-kam"),
}

CHAPTERS = {
    'front': (1, 27),
    'CH1': (29, 61), 'CH2': (62, 71), 'CH3': (72, 80), 'P2-open': (81, 81),
    'CH4': (82, 100), 'CH5': (101, 155), 'CH6': (156, 200),
    'P3-open': (201, 201),
    'CH7': (202, 231), 'CH8': (232, 262),
    'P4-open': (263, 263),
    'CH9': (264, 280), 'CH10': (281, 312), 'CH11': (313, 325),
    'epilogue': (326, 327), 'glossary': (328, 335),
    'appendixA': (336, 340), 'appendixB': (341, 357), 'appendixC': (358, 366),
    'back': (367, 370),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 371):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank page.', 'seekh': 'No content.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'glossary':
        entries.append({'page': p, 'kya': 'Glossary of terms.', 'seekh': 'Definitions only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch in ('appendixA', 'appendixB', 'appendixC'):
        if p in CUR:
            kya, seekh, torch = CUR[p]
        elif p in (336, 337, 340, 357):
            kya, seekh, torch = 'Appendix divider / OceanofPDF marker.', 'Navigation only.', 'none'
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
    else:
        h = head(p)
        if ch in ('front', 'P2-open', 'P3-open', 'P4-open', 'epilogue'):
            kya = 'Front/part-divider/reviews/preface: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
    entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book10_clev',
    'book': "BOOK#10 Leveraged Trading: A professional approach to trading FX, stocks on margin, CFDs, spread bets and futures - Robert Carver (2019)",
    'created': '2026-12-08',
    'exp': 'exp312 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
    'pages_total': 370,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'note': 'PDF page = fulltext ===PAGE n=== (books/carver_leveraged_fulltext.txt); 11 chapters + epilogue + glossary + appendices A/B/C.',
}
counts, tc = {}, {}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 371)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
}
json.dump(pm, open('harness/data/book10_carver_leveraged/pagemap_book10_clev.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts, '| torch:', tc)

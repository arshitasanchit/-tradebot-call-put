import json
import re

D = json.load(open('/tmp/cas_pages.json'))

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
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]|drawdown|capital|leverage|kelly|buffer', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|strategy|optimi[sz]|walk-forward|robust|test|'
    r'measure|profile|window|parameter|search|objective|mean rever|cointegr|'
    r'momentum|stationar|hedge|carry|portfolio|diversif', re.I)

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
9: ("PREFACE: is trading an art or a science - answer is a hybrid.",
     "Framing: rules (science) + intuition (art), combined deliberately.", "direction"),
15: ("INTRODUCTION: rules and methods, strategy definition, artistic vs scientific traders.",
     "Taxonomy of trader types and method components.", "direction"),
17: ("You will often lose money even if you follow rules perfectly - understanding the role of luck.",
     "KEY: luck dominates short-run outcomes even with perfect execution.", "protect"),
18: ("Guru satire: exclusive $5,000 course joke.",
     "The guru industry monetises secrets, not edges.", "protect"),
19: ("Could still be cherry-picking - Microsoft may be unusually suited to the strategy.",
     "KEY: single-instrument examples are cherry-pick candidates.", "protect"),
20: ("Metric zoo: Drawdown, Sortino, Profit Factor - author prefers CAGR.",
     "Metric selection is a decision; CAGR chosen as headline.", "direction"),
23: ("Outcome table: 99% probability minimum CAGR -1.4% (Vicki) vs -36% (Debbie).",
     "KEY: probability-weighted CAGR bands expose risk differences.", "protect"),
24: ("Two probabilities (median and 75%) used for all experiments in the book.",
     "Cautious-75% convention for forward estimates.", "protect"),
29: ("CHAPTER ONE opens: initial choices before trading.",
     "Product/broker/method choice sequence.", "direction"),
33: ("Leveraged ETFs can get very expensive: the quadruple-leveraged ones worst of all.",
     "Levered-ETF cost decay warning.", "protect"),
34: ("Short unleveraged ETFs are less problematic than leveraged longs.",
     "Short-ETF tooling note.", "protect"),
36: ("Crypto can potentially earn three/four-digit returns over short periods.",
     "Crypto return dispersion documented.", "direction"),
37: ("Crypto lacks insider-trading/market-manipulation rules, especially in smaller coins.",
     "KEY: unregulated venues = manipulation exposure.", "protect"),
40: ("Profitable trading is the FINAL item in the product-selection list.",
     "Selection order: costs/risks first, profitability last.", "protect"),
43: ("Check broker's history of regulatory infringement or warnings.",
     "Broker vetting checklist.", "protect"),
46: ("Trading educators and gurus: be sceptical - scientists are sceptical and you should be too.",
     "KEY: guru-scepticism doctrine.", "protect"),
48: ("Copy trading = handing control of your money to a complete stranger whose real name you don't know.",
     "Copy-trading risk statement.", "protect"),
49: ("Publicly available systems stop working because their buyers trade them.",
     "KEY: crowded-edge decay mechanism.", "protect"),
50: ("Even a genuinely good trader needs substantial luck to pass some difficult tests.",
     "Survivorship in track records.", "protect"),
51: ("Summary: avoid dodgy gurus, copy traders, trading bots, and signal services.",
     "Banned information sources list.", "protect"),
52: ("CHAPTER TWO opens: opening methods.",
     "Entry-rule taxonomy chapter.", "direction"),
54: ("The best opening method is the one that will make the most money in the future - unknowable ex ante.",
     "Method selection is forward-looking guesswork - humility required.", "protect"),
57: ("World-class technical trader anecdote: technicals are just...",
     "Even pros discount their own signals.", "protect"),
58: ("The retail investor must ask: does this model... (predictive validity).",
     "Predictive-validity question for any model.", "protect"),
59: ("HFT firms pay colocation fees just to be in the same building as the exchange.",
     "Speed arms race context.", "protect"),
60: ("Anomaly list: mean reversion, value, momentum...",
     "Risk-premia inventory.", "direction"),
62: ("Counterparties must keep paying the premium in the future - the premia-persistence question.",
     "KEY: premia need a structural reason to persist.", "protect"),
63: ("An overfitted method is like a creature evolved to live in a very specific environment.",
     "KEY: canonical overfitting metaphor - specialisation = fragility.", "protect"),
65: ("Fit on prices up to 2015, test on the last ten years - out-of-sample split.",
     "OOS validation demonstrated on MSFT.", "direction"),
66: ("Same procedure with a much simpler model considering the entire 64 days...",
     "Simple model as OOS benchmark.", "direction"),
67: ("Seven charting indicators over five time frames before deciding - complexity example.",
     "Complexity theatre quantified.", "protect"),
70: ("Method one: simple trend - if something recently went up, buy it.",
     "The book's baseline method.", "direction"),
72: ("Method: preference-premium carry, well known among professionals.",
     "Carry method grounding.", "direction"),
73: ("Trading frequency = 365 / forecasting horizon (calendar days).",
     "Speed/horizon conversion formula.", "direction"),
74: ("CHAPTER THREE opens: costs.",
     "Cost chapter - the edge killer.", "protect"),
76: ("Brokers may look competitive on commissions while paying zero interest on cash.",
     "Hidden-cost awareness.", "protect"),
77: ("Include charges not paid directly to your broker.",
     "Full-cost accounting rule.", "protect"),
80: ("Pretend you are trading something mostly going up in price.",
     "Drift-vs-cost interaction example.", "direction"),
81: ("Traders hold balances in non-interest-paying stablecoins - opportunity cost.",
     "Crypto cash-drag example.", "protect"),
93: ("UK mid-cap stocks cost 9.8%/yr - need ~14%/yr to beat a savings account.",
     "KEY: cost hurdle can exceed realistic edge.", "loss-kam"),
95: ("CHAPTER FOUR opens: expected returns, trading speed and position sizing.",
     "The quantitative core chapter.", "direction"),
96: ("How large should positions be? As large as possible - under risk math.",
     "Sizing philosophy with constraints.", "direction"),
104: ("Table 7 is one of the most important in the book.",
     "Risk-target/CAGR relationship table.", "direction"),
105: ("Three-quarters of optimal risk earns 3/4 of optimum CAGR; twice the appropriate risk earns NOTHING.",
     "KEY: over-risking destroys compounding entirely.", "protect"),
106: ("Assumptions about future returns calculated and stated.",
     "Forward-return assumptions made explicit.", "direction"),
120: ("Cautious perspective: the point where 75% of outcomes occur.",
     "75%-cautious estimation convention.", "protect"),
121: ("Rules to avoid spending excessive amounts on costs.",
     "Cost-budget rules constructed.", "loss-kam"),
124: ("Why day traders are mostly doomed.",
     "KEY: day-trading structural critique.", "protect"),
126: ("Day-trading study: only 0.5% earned more than a bank teller's initial salary.",
     "Empirical nail in the day-trading coffin.", "protect"),
129: ("CHAPTER FIVE opens: forecasting with opening methods.",
     "Forecast construction.", "direction"),
131: ("Forecast property: comparable across speed - fast and slow forecasts directly comparable.",
     "Scale-compatible forecast design.", "direction"),
135: ("Risk-normalised returns: divide by square root of horizon for time scaling.",
     "Time-scaling of risk-normalised returns.", "direction"),
136: ("Forecast = scalar 13.3 x time-scaled risk-normalised return.",
     "Concrete forecast formula.", "direction"),
137: ("Dividend adjustment: price drops by the dividend on ex-date.",
     "Total-return correction in forecasts.", "protect"),
139: ("Per-instrument/per-period parameters: handle different volatility levels.",
     "Parameter scope discipline.", "protect"),
142: ("Once your points system exists, do NOT keep tweaking it - or you won't know if it works.",
     "KEY: anti-tweaking discipline.", "protect"),
143: ("CHAPTER SIX opens: position sizing.",
     "Sizing chapter.", "direction"),
144: ("Set position size from instrument risk and expected SR.",
     "Two-input sizing doctrine.", "direction"),
148: ("Forum debate: don't scale up/down because future profitability is unpredictable.",
     "Adaptive-sizing scepticism.", "protect"),
151: ("Feeding a trading account like a slot machine.",
     "Gambler psychology warning.", "protect"),
155: ("Formula 27: proportion of account = min(1.0, risk target / instrument risk).",
     "Core sizing formula.", "direction"),
156: ("CHAPTER SEVEN opens: basic trade management rules.",
     "Stops and exits.", "direction"),
158: ("Break-even stops only make sense in conjunction with...",
     "Break-even stop scope limits.", "protect"),
160: ("Forecast-based stop RECOMMENDED - exit when the forecast turns negative.",
     "Forecast-consistent exit rule.", "direction"),
161: ("Trailing stop definition: high-watermark minus gap.",
     "Trailing-stop mechanics.", "direction"),
163: ("Stop calibrated to the horizon, else you sit on losers for weeks after the edge died.",
     "KEY: stop/horizon matching.", "protect"),
166: ("Explicit orders close positions automatically - no possibility of hesitation.",
     "Explicit vs virtual stop discipline.", "protect"),
168: ("Stop formula: fill price - (annualised sigma x fill price x stop fraction)/16.",
     "Stop-gap formula.", "direction"),
171: ("CHAPTER EIGHT opens: putting together a trading strategy.",
     "Full strategy assembly.", "direction"),
172: ("Do not trade anything with instrument risk below 15% of the 20% risk target.",
     "Min-risk instrument filter.", "loss-kam"),
173: ("Simple trend expectation: SR around 0.20.",
     "Calibrated expectation for the baseline method.", "direction"),
183: ("Why update your forecast if you already have a position?",
     "Continuous monitoring rationale.", "direction"),
186: ("Do not close a position immediately if it fails review - wait for natural close.",
     "Review-failure handling: no panic exits.", "protect"),
187: ("Don't expect outlier performance from other instruments or from this one again.",
     "KEY: outlier humility - no extrapolation from best cases.", "protect"),
193: ("CHAPTER NINE opens: trading by substituting instruments from a pool.",
     "Pool-substitution framework.", "direction"),
195: ("Long/short ETFs allow profiting from markets going down.",
     "Short-side tooling.", "direction"),
196: ("In absence of a proper estimate for T (time in market), assume T=70%.",
     "Practical default for time-in-market.", "direction"),
197: ("Annual cost budget = (CAGR pre-cost - fixed - position costs)/3.",
     "One-third cost-budget rule restated.", "loss-kam"),
205: ("CHAPTER TEN opens: trading with a portfolio (communist-era restaurant analogy).",
     "Portfolio chapter.", "direction"),
207: ("What instruments should be in the wider pool - same criteria as single choice.",
     "Pool-construction criteria.", "direction"),
210: ("Calculate the expected reduction in risk for a given portfolio.",
     "Diversification quantification.", "direction"),
213: ("Diversification benefits arrive as lower risk, higher returns, or both.",
     "Benefit decomposition.", "direction"),
215: ("The initial SR estimate should be for the performance of...",
     "SR estimation scope.", "protect"),
216: ("Multiply the SR by the IDM (1.22 for five same-class ETFs).",
     "IDM application.", "direction"),
223: ("Fill portfolio slots with the instruments having the highest forecasts.",
     "Forecast-ranked slot-filling rule.", "direction"),
231: ("Diversification arrives as lower risk AND/OR higher return - better CAGR either way.",
     "Diversification value statement.", "direction"),
235: ("CHAPTER ELEVEN opens: trading with multiple opening methods.",
     "Method diversification.", "direction"),
242: ("Method five: yield carry; trading frequencies per horizon (N=14 -> 72/yr).",
     "Carry method + speed table.", "direction"),
248: ("An almost infinite variety of opening methods to choose from.",
     "Method-space breadth warning.", "protect"),
249: ("Get the most diversification from methods that find DIFFERENT good trades.",
     "Method-diversification criterion.", "direction"),
251: ("Assume all opening methods have the same expected SR as simple trend.",
     "Equal-SR assumption for weighting.", "direction"),
252: ("'A great deal of theoretical medicine (because it's good for you)'.",
     "Theory-before-testing doctrine.", "direction"),
259: ("CHAPTER TWELVE opens: adjusting positions and stops when risk changes.",
     "Volatility-adaptive management.", "direction"),
261: ("Principle: when a significant risk change occurs, adjust positions/stops.",
     "Risk-change response principle.", "direction"),
263: ("Example: expected annualised risk drifts to 40% vs 20% target after vol shock.",
     "Risk-drift quantification.", "protect"),
267: ("Options when cash-constrained: do nothing, or do half a job.",
     "Degraded-adjustment hierarchy.", "protect"),
276: ("Buffering doesn't unduly affect the returns from adjusting.",
     "Buffering is cheap insurance.", "loss-kam"),
277: ("CHAPTER THIRTEEN opens: forecast-based stop losses.",
     "Forecast-driven exits.", "direction"),
279: ("Closing trades on a whim (deciding the forecast is negative) violates the key principle - rules, not moods.",
     "KEY: discretion ban on exits.", "protect"),
280: ("Pure forecast stop needs no calibrated stop-loss fraction; safety-net still required.",
     "Forecast-stop + safety-net architecture.", "protect"),
284: ("This does not prove one closing rule is better - an extreme example.",
     "Comparison humility.", "protect"),
285: ("CHAPTER FOURTEEN opens: continuous trading.",
     "Continuous-sizing chapter.", "direction"),
291: ("If the position ratio exceeds the buffer, trade back to target.",
     "Buffered rebalancing rule.", "loss-kam"),
292: ("Multiplier table: trading costs under continuous trading by initial trade frequency.",
     "Turnover-cost multiplier table.", "protect"),
293: ("A 30% buffer reduces trading frequency to 12 x 2.48 = 30 trades annually.",
     "Buffer/turnover quantification.", "loss-kam"),
311: ("Limit order mechanics: our bid comes into the market before sell orders execute.",
     "Queue-position mechanics for passive fills.", "direction"),
312: ("If you use limit orders to improve slippage, keep good records.",
     "Execution-experiment discipline.", "protect"),
315: ("CHAPTER FIFTEEN opens: journalling and basic analysis.",
     "Journaling chapter.", "direction"),
326: ("Do NOT skip anything - all journal fields are required for proper analysis.",
     "Journal completeness doctrine.", "protect"),
334: ("If limit orders add nothing or detract, stop using them - measure execution ideas.",
     "Execution-idea kill rule.", "loss-kam"),
337: ("Audit: forecasts on the updates sheet should have approximately the right scaling.",
     "Forecast-scaling audit ritual.", "direction"),
340: ("CHAPTER SIXTEEN opens: performance analysis - how do I know when a method is working?",
     "Live-performance diagnosis.", "direction"),
355: ("Expected SR 0.2 but realised -0.2 - performance diagnosis threshold.",
     "Underperformance detection framework.", "protect"),
358: ("SR confidence by history length: 3 months to 20 years.",
     "Track-record significance tables.", "protect"),
359: ("Upper bound for SR = estimate + 1.15 x SR uncertainty.",
     "Confidence-interval formula.", "protect"),
362: ("Table 52: number of years before lower bound exceeds expected SR of 0.20.",
     "Significance-horizon table - years to confirm an edge.", "protect"),
363: ("Would probably have concluded... after one year - false significance risk.",
     "Premature-conclusion warning.", "protect"),
365: ("If one instrument underperforms, the method may have a problem trading it.",
     "Instrument-level failure triage.", "protect"),
366: ("With a large pool where most instruments are profitable, judge pooled.",
     "Pooled-judgement doctrine.", "direction"),
367: ("Pattern+indicator combination worked better than the pattern alone - validate carefully.",
     "Combination-effect validation caution.", "protect"),
368: ("EPILOGUE: you now have the basic tools necessary - what next.",
     "Progression roadmap.", "direction"),
}

CHAPTERS = {
    'front': (1, 26),
    'P1-open': (27, 28),
    'CH1': (29, 51), 'CH2': (52, 73), 'CH3': (74, 94), 'CH4': (95, 126),
    'P2-open': (127, 128),
    'CH5': (129, 142), 'CH6': (143, 155), 'CH7': (156, 170), 'CH8': (171, 190),
    'P3-open': (191, 192),
    'CH9': (193, 204), 'CH10': (205, 234), 'CH11': (235, 255),
    'P4-open': (256, 258),
    'CH12': (259, 276), 'CH13': (277, 284), 'CH14': (285, 312),
    'P5-open': (313, 314),
    'CH15': (315, 339), 'CH16': (340, 367),
    'epilogue': (368, 370), 'glossary': (371, 381), 'ack': (382, 384),
    'appendices': (385, 406), 'footnotes': (407, 425),
    'index': (426, 435), 'publishing': (436, 437),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 438):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank page.', 'seekh': 'No content.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'glossary':
        entries.append({'page': p, 'kya': 'Glossary of terms.', 'seekh': 'Definitions only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'index':
        entries.append({'page': p, 'kya': 'Back-of-book index.', 'seekh': 'Navigation only.',
                        'bake_status': 'NO-BAKE', 'torch': 'none'})
        continue
    if ch in ('ack', 'publishing'):
        entries.append({'page': p, 'kya': 'Acknowledgements / publishing details.', 'seekh': 'Context only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch in ('appendices', 'footnotes'):
        if p in CUR:
            kya, seekh, torch = CUR[p]
        elif p == 385:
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
        if not isinstance(seekh, str) or not seekh:
            seekh = distill(kya)
        if torch not in ('loss-kam', 'protect', 'direction', 'none'):
            torch = 'direction'
    else:
        h = head(p)
        if ch in ('front', 'P1-open', 'P2-open', 'P3-open', 'P4-open', 'P5-open', 'epilogue'):
            kya = 'Front/part-divider/reviews/preface: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
    entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book11_cas',
    'book': "BOOK#11 The Art and Science of Trading: How to combine intuition and rules when trading globally in equities, ETFs and crypto - Robert Carver (2026)",
    'created': '2026-12-08',
    'exp': 'exp312 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
    'pages_total': 437,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'note': 'PDF page = fulltext ===PAGE n=== (books/carver_art_science_fulltext.txt, extracted this round from carver_art_science.pdf); 16 chapters, 5 parts + appendices A-E.',
}
counts, tc = {}, {}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 438)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
}
json.dump(pm, open('harness/data/book11_art_science/pagemap_book11_cas.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts, '| torch:', tc)

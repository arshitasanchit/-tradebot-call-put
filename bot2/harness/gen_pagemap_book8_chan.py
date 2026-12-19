import json
import re

D = json.load(open('/tmp/chan_pages.json'))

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
    t = re.sub(r'^CHAPTER\s+\d+\s+', '', t, flags=re.I)
    parts = re.split(r'\s*;\s*', t)
    first = parts[0].strip()
    if len(first) < 25 and len(parts) > 1:
        first = (first + ' - ' + parts[1].strip()).strip()
    if len(first) > 150:
        first = first[:147].rstrip() + '...'
    return first

CUR = {
19: ("CHAPTER 1 Backtesting and Automated Execution opens: specific strategy categories need a correct backtest before anything else.",
     "Backtest correctness precedes strategy cleverness.", "direction"),
22: ("Look-ahead bias: the backtest program uses information not available at trading time.",
     "KEY: look-ahead = the cardinal backtest sin; every signal must be point-in-time.", "protect"),
23: ("Use many different subsets of the data for training and tweaking your model.",
     "Train/test on multiple subsets; never tune on the evaluation set.", "protect"),
24: ("Mean-reversion price model: next-period change proportional to difference between mean price and current price (OU form).",
     "OU process = the mathematical skeleton of mean reversion.", "direction"),
25: ("Standard deviation of one-day returns; Kahneman reference on human judgment.",
     "Volatility units anchor every threshold.", "none"),
26: ("Stock splits: own N times as many shares after split - adjusted prices handle this.",
     "Split adjustments are mandatory before any price test.", "protect"),
27: ("Historical data often exclude delisted stocks - survivorship bias inflates results.",
     "KEY: survivorship bias = silent backtest inflation.", "protect"),
28: ("Order routing details (NYSE Arca vs Nasdaq MOC).",
     "Execution venue details matter for live fills.", "none"),
29: ("Backtest realistic only with historical data extracted from the same venue(s).",
     "Venue-consistent data or the microstructure is fiction.", "protect"),
30: ("Short availability: results assume you could short when others could not - borrow constraint.",
     "KEY: hard-to-borrow names break short-leg backtests.", "protect"),
31: ("Strategy-independent buying/selling (index rebalancing) effects.",
     "Separate strategy flow from mechanical market flow.", "none"),
32: ("Back-adjustment: multiply every price on or before T by q(T+1)/p(T).",
     "Ratio back-adjustment mechanics for futures.", "direction"),
33: ("Futures settlement price exists for every day.",
     "Use settlement consistently in futures tests.", "none"),
34: ("Intermarket spread backtests: one general detail not to overlook (timestamp alignment).",
     "Spread legs must be timestamp-aligned.", "protect"),
35: ("p-value < 0.01 means reject the null hypothesis.",
     "Hypothesis-testing discipline for backtests.", "direction"),
36: ("Ideally p is small, allowing null rejection - otherwise average profits may be noise.",
     "KEY: un-rejected null = your edge may be noise.", "protect"),
37: ("Example 1.1 continued: test statistic 2.93 compared to simulated distribution.",
     "Monte Carlo significance testing in practice.", "direction"),
41: ("We observe statistic R and want P(H0|R) - but the procedure gives P(R|H0); Bayesian correction needed.",
     "KEY: p-values are P(R|H0), not P(H0|R) - the classic inversion.", "protect"),
42: ("Moral: always choose the appropriate benchmark for a strategy.",
     "Benchmark choice can create or destroy apparent edge.", "protect"),
43: ("The SEC's Regulation NMS (July 2007) changed market structure and strategy viability.",
     "Regime changes are often regulatory - date your regimes.", "protect"),
55: ("Backtesting is useless if it is not predictive of future performance.",
     "The entire book's premise in one line.", "protect"),
56: ("What does 'expected APR 10 percent and stable' even mean - quantify uncertainty of estimates.",
     "Point estimates need error bars.", "protect"),
57: ("CHAPTER 2 The Basics of Mean Reversion opens: nature is filled with mean-reverting examples.",
     "Mean reversion as natural law analog.", "direction"),
58: ("Prefabricated price series that are stationary (spreads, ratios).",
     "Construct stationarity instead of searching for it.", "direction"),
60: ("Augmented Dickey-Fuller test: mean-reverting series' current level predicts next move.",
     "ADF = the stationarity gate.", "direction"),
62: ("ADF statistic about -1.84 vs critical values - GLD-GDX example fails strict stationarity.",
     "Real pairs often fail strict ADF - thresholds matter.", "protect"),
63: ("Hurst exponent H: geometric random walk H=0.5; mean-reverting H<0.5; trending H>0.5.",
     "KEY: Hurst classifies the regime of a series.", "direction"),
64: ("Half-life of mean reversion: from OU differential form, analytical solution exists.",
     "KEY: half-life sets the natural lookback - no free parameters.", "direction"),
66: ("A linear mean-reverting trading strategy on a stationary series.",
     "Stationarity -> position proportional to z-score.", "direction"),
68: ("Using in-sample data to find the half-life (and therefore lookback) - acknowledge the fit.",
     "Half-life fit is in-sample information; respect it.", "protect"),
69: ("Cointegration: a stationary linear combination of several nonstationary price series.",
     "Cointegration = the license to trade spreads.", "direction"),
71: ("OLS hedge ratio from regression of one series on another.",
     "Hedge ratio = regression beta.", "direction"),
72: ("CADF test: cointegrated ADF on one series against the hedged portfolio.",
     "CADF for pair selection.", "direction"),
73: ("Johansen test: eigenvalues rank the cointegration strength of multiple series.",
     "Johansen generalizes cointegration to n assets.", "direction"),
76: ("Pick the 'strongest' eigenvector - shortest half-life for mean reversion.",
     "Selection criterion inside a cointegrated basket.", "direction"),
79: ("New ETFs are created that may be marginally different from existing ones.",
     "Universe drift changes pair statistics over time.", "protect"),
80: ("Summary bullets: mean reversion = change proportional to deviation; tests and strategy templates listed.",
     "Chapter 2 toolkit summary.", "direction"),
81: ("CHAPTER 3 Implementing Mean Reversion Strategies opens: from statistical tests to live signals.",
     "Implementation chapter: tests -> tradable rules.", "direction"),
82: ("Variations of the Bollinger-band technique, pros and cons.",
     "Bollinger = the practical mean-reversion workhorse.", "direction"),
84: ("Underlying pair may not be truly cointegrating (blog reference on rolling test instability).",
     "KEY: cointegration status itself drifts - re-test rolling.", "protect"),
85: ("Trading price spread vs log price spread vs ratio - different but related objects.",
     "Choose spread construction consciously; results differ.", "direction"),
88: ("Bollinger Bands: the only non-linear mean-reversion strategy so far - entry at +/-N sd, exit at mean.",
     "Canonical BB mean-reversion rule pair.", "direction"),
91: ("Kalman filter mean-reversion strategy: dynamic hedge ratio estimation.",
     "Kalman = adaptive hedge ratio.", "direction"),
95: ("Kalman filter as market-making model - a favorite of quantitative funds.",
     "KF market-making framing.", "direction"),
102: ("More numerous opportunities for errors; reputable data vendors invest heavily.",
     "Data quality is a purchased discipline.", "protect"),
105: ("CHAPTER 4 Mean Reversion of Stocks and ETFs opens: stock market most fertile for mean reversion.",
     "Stocks = mean-reversion's home turf.", "direction"),
107: ("The difficulties of trading stock pairs - the first and most obvious approach underperforms.",
     "Naive stock pairs underperform; why is the interesting part.", "protect"),
108: ("Covering a short at a big loss while selling the long leg - forced-unwind mechanics.",
     "Buy-in risk on short legs.", "protect"),
110: ("Gold miners reduced margins -> underperformance vs gold itself - the GLD-GDX spread logic.",
     "Fundamental stories drive 'statistical' spreads.", "direction"),
112: ("Buy-on-gap model: APR 8.7%, Sharpe ~1.x on stocks.",
     "Chan's own stock mean-reversion flagship.", "direction"),
113: ("Model without rule 2 suffered diminishing returns from 2009.",
     "Edges decay; rules that survive regimes are load-bearing.", "protect"),
114: ("Buy a larger number of stocks but restrict within the same sector.",
     "Cross-sectional breadth with sector control.", "direction"),
116: ("Example 4.2: arbitrage between SPY and its component stocks.",
     "ETF-vs-components structural spread.", "direction"),
121: ("Khandani-Lo fire-sales strategy reference - systematic dislocations create the entry.",
     "Crowded unwinds = mean-reversion fuel.", "direction"),
124: ("Are you tempted to trade pairs because of the enormous number of choices? Beware multiple-testing.",
     "KEY WARNING: thousands of pairs = selection-bias factory.", "protect"),
125: ("CHAPTER 5 Mean Reversion of Currencies and Futures opens: conventional wisdom says FX/futures trend.",
     "FX/futures framing: trend camp default.", "direction"),
126: ("Currency pairs: a point move in one pair must map to another currency pair correctly.",
     "Cross-rate math must be exact or results are nonsense.", "protect"),
129: ("Running the Johansen test on currency baskets (Example 5.1).",
     "FX basket cointegration workflow.", "direction"),
132: ("Futures total return decomposes into spot return and roll return.",
     "KEY: roll return is a separate P&L stream.", "direction"),
135: ("Estimating spot and roll returns using constant-maturity contracts.",
     "Constant-maturity construction for clean decomposition.", "direction"),
140: ("Every student of finance knows volatility is mean-reverting; more so than prices.",
     "Vol = the strongest mean-reversion known.", "direction"),
141: ("Do calendar spreads mean-revert? A calendar spread is a portfolio of two maturities.",
     "Calendar spread = term-structure trade.", "direction"),
145: ("VX future itself is NOT mean-reverting even though VIX is - rely on the right object.",
     "KEY: index vs future can have opposite dynamics.", "protect"),
147: ("Supply shocks like the 2012 Iranian-oil embargo affected the oil complex.",
     "Geopolitics breaks historical spreads.", "protect"),
148: ("Market is less volatile nowadays but the range of volatilities is greater - regime spread widens.",
     "Volatility distribution is regime-dependent.", "protect"),
151: ("CHAPTER 6 Interday Momentum Strategies opens: four main causes of momentum.",
     "Momentum taxonomy: 4 causes listed up front.", "direction"),
155: ("Shifting the data forward by one day gives a slightly different set of return correlations.",
     "Alignment choice changes momentum statistics.", "protect"),
156: ("Table 6.1: correlations between TU returns of different lookbacks and holding periods.",
     "Momentum = lookback x holding grid.", "direction"),
157: ("With correlation 0.27 and p-value 0.02, pick this look-back.",
     "Significance-gated parameter selection.", "direction"),
158: ("Margin requirement ~$400 on a ~$200,000 notional - enormous leverage available.",
     "Futures leverage = both the opportunity and the risk.", "protect"),
159: ("Some futures have roll returns bigger in magnitude than spot returns.",
     "Roll can dominate spot - trade the roll deliberately.", "direction"),
161: ("GLD closes at 4:00 pm ET vs futures at 1:30 pm - asynchronicity corrupts correlations.",
     "KEY: asynchronous closes = fake relationships.", "protect"),
164: ("Simplified cross-sectional momentum: rank 12-month returns.",
     "Time-tested ranking rule.", "direction"),
165: ("Example 6.2: cross-sectional momentum for stocks, APR 37% over a short window.",
     "Short-window APRs need long-horizon confirmation.", "protect"),
166: ("Factors (except PCA) tend to change slowly, so ranking by them is stable.",
     "Slow factors = stable ranks.", "direction"),
168: ("Index funds and levered ETFs ignite similar momentum - flow-driven",
     "Flows create momentum - institutional structure as alpha source.", "direction"),
171: ("Synthetic TU futures series with no serial autocorrelation still generated apparent gains.",
     "KEY CONTROL: momentum machinery can profit on pure noise - synthetic controls mandatory.", "protect"),
173: ("CHAPTER 7 Intraday Momentum Strategies opens: intraday versions of the same forces.",
     "Intraday = same physics, faster clock.", "direction"),
175: ("Daily open/close of currencies is ambiguous - intraday FX needs explicit session definition.",
     "Session definition precedes intraday FX tests.", "protect"),
179: ("PEAD: post-earnings-announcement drift models and corporate-event models.",
     "Event drift = the classic intraday anomaly.", "direction"),
182: ("Earnings announcements per day is quite predictable - the timing bias is not grievous.",
     "Event-clustering bias is measurable and bounded.", "protect"),
183: ("Own testing suggests the PEAD drift horizon has also shortened.",
     "Anomaly decay: drift horizons shrink.", "protect"),
184: ("Simple intraday rule: buy if return before close > +2%, sell if < -2%.",
     "Momentum-on-day heuristic.", "direction"),
185: ("Microstructure and HFT (Arnuk/Saluzzi, Durbin) - the intraday arena is adversarial.",
     "Intraday edge competes with HFT.", "protect"),
186: ("Even in AAPL the NBBO sizes are often just a few hundred shares.",
     "Displayed liquidity is thin; size changes everything.", "protect"),
187: ("CHAPTER 8 Risk Management opens: risk management means different things to different people.",
     "Define risk management before applying it.", "direction"),
188: ("Optimal leverage: easy to say be prudent, hard to compute - the framework follows.",
     "Leverage should be computed, not felt.", "direction"),
189: ("If your P&L was negative last period, Kelly forces you to sell stocks.",
     "Kelly = automatic deleveraging after losses.", "direction"),
190: ("Kelly formula assumes Gaussian returns.",
     "Kelly's Gaussian assumption understates fat tails.", "protect"),
191: ("Direxion triple-leveraged ETFs BGU/BGX - compounding decay of levered ETFs.",
     "Levered ETF decay is structural, not incidental.", "protect"),
192: ("Optimal capital allocation under a maximum-leverage constraint.",
     "Constrained Kelly allocation across strategies.", "direction"),
196: ("One can just optimize the historical growth rate in the backtest with respect to f.",
     "Empirical Kelly via growth-rate maximization.", "direction"),
197: ("Maximum drawdown: for managers of other people's assets, maximizing growth is not the only objective.",
     "DD constraints are real-world mandates.", "protect"),
198: ("Decrease the unconstrained optimal f by a factor of 1.5 to reduce drawdown.",
     "Practical derating of Kelly for DD control.", "loss-kam"),
199: ("Scheme limits drawdown to a maximum allowed -D while keeping growth.",
     "DD-capped sizing scheme.", "loss-kam"),
200: ("This scheme should only be applied to an account with one strategy - multi-strategy breaks it.",
     "DD-cap math is single-strategy only.", "protect"),
201: ("Flash crash May 6, 2010: modern market structure can fail all legs simultaneously.",
     "KEY: correlations go to 1 exactly when you need them not to.", "protect"),
202: ("The scheme can still effectively prevent a black swan event from leading to ruin.",
     "Risk schemes buy survival, not returns.", "loss-kam"),
203: ("TED spread (LIBOR vs 3-month T-bill) measures systemic risk.",
     "TED spread = regime risk gauge.", "direction"),
205: ("CONCLUSION: the book contains an abundance of strategies, but the meta-lesson is the method.",
     "Meta-lesson: method over strategy list.", "direction"),
207: ("If live trading diverges from backtest, first exclude the standard pitfalls - then accept edge decay.",
     "Divergence triage: pitfalls first, decay second.", "protect"),
}

CHAPTERS = {
    'front': (1, 18), 'CH1': (19, 56), 'CH2': (57, 80), 'CH3': (81, 104),
    'CH4': (105, 124), 'CH5': (125, 150), 'CH6': (151, 172), 'CH7': (173, 186),
    'CH8': (187, 204), 'conclusion': (205, 208), 'biblio': (209, 214),
    'about': (215, 218), 'index': (219, 225),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 226):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank/watermark-only page (www.MyChart.ir).',
                        'seekh': 'No content.', 'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'biblio':
        entries.append({'page': p, 'kya': 'Bibliography entries.', 'seekh': 'Citations only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'about':
        entries.append({'page': p, 'kya': 'About the author / website.', 'seekh': 'Context only.',
                        'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'index':
        entries.append({'page': p, 'kya': 'Back-of-book index.', 'seekh': 'Navigation only.',
                        'bake_status': 'NO-BAKE', 'torch': 'none'})
        continue
    if p in CUR:
        kya, seekh, torch = CUR[p]
    else:
        h = head(p)
        if ch == 'front':
            kya = 'Front matter/TOC/preface: ' + h[:100]
            seekh = 'Context only.'
            torch = 'none'
        else:
            kya = h
            seekh = distill(h)
            torch = classify_torch(h)
    entries.append({'page': p, 'kya': kya, 'seekh': seekh, 'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book8_chan',
    'book': "BOOK#8 Algorithmic Trading: Winning Strategies and Their Rationale - Ernest P. Chan (2013)",
    'created': '2026-12-08',
    'exp': 'exp312 (read-only sweep; cells/gauntlet/ILAAJ deferred to baking round)',
    'pages_total': 225,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'note': 'PDF page = fulltext ===PAGE n=== (books/chan_algotrading_winning_fulltext.txt); book page = PDF - 18.',
}
counts, tc = {}, {}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] = tc.get(e['torch'], 0) + 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 226)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in entries),
}
json.dump(pm, open('harness/data/book8_chan/pagemap_book8_chan.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts, '| torch:', tc)

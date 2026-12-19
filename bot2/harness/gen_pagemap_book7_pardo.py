import json
import re

D = json.load(open('/tmp/pardo_pages.json'))

def head(p, n=120):
    return ' '.join(D.get(str(p), '').split())[:n]

def blank(p):
    return len(' '.join(D.get(str(p), '').split())) < 5

TORCH_PROTECT = re.compile(
    r'fail|false|danger|caution|warning|trap|overfit|over-fit|risk|loss|wrong|'
    r'mislead|bias|artifact|unreliab|pitfall|avoid|never|does not|don\'t|'
    r'lag|noise|random|unrealistic|optimistic|distort|inflat|whipsaw|delusion|'
    r'devastating|toxic|grievous|deception|deceptive|error|bug|slippage', re.I)
TORCH_LOSSKAM = re.compile(
    r'fewer trad|less trad|reduce|smaller|cut |lower|improve|better perform|'
    r'protect|stop|exit|sizing|save|shrink|minimi[sz]|drawdown|capital', re.I)
TORCH_DIRECTION = re.compile(
    r'trend|signal|entry|exit|buy|sell|long|short|direction|forecast|'
    r'predict|method|system|strategy|optimi[sz]|walk-forward|robust|test|'
    r'measure|profile|window|parameter|search|objective', re.I)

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
    t = re.sub(r'^CHAPTER\s+\d+\s+[^.]*?:\s*', '', t, flags=re.I)
    t = re.sub(r'^CHAPTER\s+\d+\s+', '', t, flags=re.I)
    parts = re.split(r'\s*;\s*', t)
    first = parts[0].strip()
    if len(first) < 25 and len(parts) > 1:
        first = (first + ' - ' + parts[1].strip()).strip()
    if len(first) > 150:
        first = first[:147].rstrip() + '...'
    return first

CUR = {
39: ("CHAPTER 1 On Trading Strategies opens: trading strategies as old as organized markets; formal definition coming.",
     "Strategy = old practice; book makes it formal.", "direction"),
42: ("WHY THIS BOOK WAS WRITTEN: a clear-cut specific road map for the trader who wants to develop strategies properly.",
     "Road-map intent: idea -> test -> optimize -> walk-forward -> trade.", "direction"),
44: ("A trading strategy can be evaluated properly only when profit AND risk have been measured precisely and accurately.",
     "KEY RULE: no evaluation without precise risk measurement - profit alone is meaningless.", "protect"),
45: ("Proper testing helps identify and eliminate causes of failure: poor strategy, improper testing methodology, or incorrect research.",
     "Failure taxonomy: bad idea vs bad method vs bad research - diagnose which before blaming the market.", "protect"),
53: ("CHAPTER 2 The Systematic Trading Edge opens: edge defined as a quality or factor that gives superiority.",
     "Edge must be explicitly defined before it can be tested.", "direction"),
59: ("Track-record table (Yen $601k, Soybeans $783k, S&P $2.37M with ~20% risk fractions) - systematic trading at scale is real.",
     "Real large-scale system results exist; risk fraction ~20% of profit dollars.", "direction"),
60: ("VERIFICATION: the process of establishing the truth, accuracy of the strategy by objective testing.",
     "Verification = objective truth-finding, not marketing.", "direction"),
61: ("An objectively formulated set of trading rules can be translated into computer-executable format.",
     "Objectivity = machine-translatable rules; anything vaguer is untestable.", "direction"),
62: ("Goal: a strategy with a reasonably high likelihood of producing real-time returns consistent with its historical simulation.",
     "Target = real-time/historical consistency, not maximum backtest profit.", "direction"),
65: ("Two strategies with equal profit but different risk are NOT equal - risk-adjusted comparison required.",
     "KEY: same profit + different risk = different strategies; always risk-adjust.", "protect"),
66: ("THE PERFORMANCE PROFILE: a collection of trading performance statistics, analogous to a financial statement.",
     "Judge strategies by full stat profile, not single numbers.", "direction"),
68: ("Greed typically motivates a premature trading exit (I better grab it while I can).",
     "Emotion taxonomy: greed = premature exits; system removes it.", "protect"),
70: ("Trader interference (human overrides) degrades systematic performance in theory and practice.",
     "Overrides = edge leak; measure interference separately.", "protect"),
71: ("Without knowledge of strategy-specific risk it is impossible to properly capitalize the trading strategy.",
     "KEY: risk knowledge -> capital sizing; ignorance = mis-sized account.", "protect"),
75: ("The historical simulation is profitable or not - BUT determining if that profit is real is the hard part (overfitting, CH13).",
     "KEY WARNING: a profitable backtest proves nothing until overfitting is excluded.", "protect"),
79: ("To optimize a strategy is to make the best or most effective use of it - optimization as adaptation.",
     "Optimization = best-use adaptation, not profit maximization.", "direction"),
81: ("A primary benefit of Walk-Forward Analysis is determining the robustness of the trading strategy.",
     "WFA = robustness meter.", "direction"),
84: ("Trend-following example: driver = breakout of a volatility band; adaptivity to market type is the design goal.",
     "Strategy should state its market-type assumptions explicitly.", "direction"),
85: ("CHAPTER 3 The Trading Strategy Development Process opens: development as a complex structured process.",
     "Development = process, not inspiration.", "direction"),
86: ("Two philosophical approaches: theoretical/reason-first vs empirical/data-first development.",
     "Name your epistemology: theory-driven or data-driven.", "direction"),
87: ("Scientific method: new theories are formulated and then accepted or rejected as true or false by test.",
     "Falsification discipline: every refinement must face a rejection test.", "direction"),
89: ("The sophistication and opaqueness of machine-intelligence software can mask poor research beneath impressive output.",
     "KEY WARNING: opaque ML wrappers can hide garbage - demand transparency.", "protect"),
93: ("If formulation lacks precision, is logically inconsistent, or has errors, the whole downstream process fails.",
     "Garbage-in gate: precision of specification precedes all testing.", "protect"),
95: ("Curve-fitting is a legitimate statistical term - fitting a curve to data - distinct from overfitting abuse.",
     "Terminology discipline: curve-fit vs overfit are different things.", "protect"),
99: ("Step 7: Evaluate Real-Time Performance - continuously monitor that live trading matches simulation.",
     "Live/sim parity monitoring is a permanent duty.", "direction"),
118: ("CHAPTER 5 The Elements of Strategy Design opens with formal definitions of trading strategy.",
     "Formal definitions first: entry, exit, risk, profit, sizing.", "direction"),
119: ("Risk, if not managed well, can be very deceptive - it can be the ultimate hiding place of overfitting.",
     "KEY: RISK IS THE ULTIMATE HIDING PLACE OF OVERFITTING - parameter tricks often hide in risk stats.", "protect"),
127: ("A risk stop must be placed when the position is opened to be effective.",
     "Stops work only if placed at entry, not after.", "protect"),
128: ("Large adverse close-to-open gaps can defeat a risk stop - gap risk is separate from stop risk.",
     "KEY: gap risk > stop risk; stops do not protect through gaps.", "protect"),
131: ("Historical simulation statistics have variability; maximum drawdown included - single-sample MDD is an estimate.",
     "MDD from one sample underestimates the true tail.", "protect"),
132: ("Account-size formula example: ($40,000 x 1.5 x 2) + $15,000 = $135,000.",
     "Capitalization = MDD cushion x margin multiplier + buffer.", "direction"),
137: ("Not all systems are improved by profit targets - whether PTs help depends on the strategy profile.",
     "KEY: profit targets are strategy-dependent, not universal.", "protect"),
139: ("The sizing rule is where a rule has the most impact on strategy performance, positive or negative.",
     "Sizing = highest-leverage rule in the whole system.", "direction"),
142: ("Scaling into a position adds incrementally as the market moves profitably.",
     "Pyramiding defined: add only into profit.", "direction"),
143: ("CHAPTER 6 The Historical Simulation opens: simulation = controlled historical experiment.",
     "Simulation = experiment; treat it with lab discipline.", "direction"),
160: ("Bugs are an unpleasant fact of computing life - audit for them continuously.",
     "Assume bugs exist; build cross-checks.", "protect"),
161: ("Inclusion or omission of trades that would not trigger in actual trading is a major simulation error.",
     "KEY: phantom/missing trades = invalid simulation.", "protect"),
163: ("Entry orders based on open +/- value executed on the same bar create sequence ambiguity on daily bars.",
     "Same-bar open-offset entries need intrabar resolution or explicit convention.", "protect"),
164: ("A daily strategy may consult five-minute bars to determine the proper order sequence.",
     "Intrabar data resolves same-bar ordering conflicts.", "direction"),
165: ("Execution is not guaranteed if the order price is merely touched - limit-fill assumptions overstate results.",
     "KEY: touched != filled; optimistic limit fills inflate backtests.", "protect"),
166: ("Slippage comes in multiple forms: price and trade slippage - model each separately.",
     "Slippage taxonomy: entry, exit, size-dependent.", "protect"),
171: ("Deduct transaction costs ($25 commission + $100 slippage = $125/trade) from every simulation.",
     "KEY: costs per trade are mandatory; $125/trade example is realistic for futures.", "protect"),
172: ("Limit moves: exchanges cap daily price movement - simulation must handle locked-limit days.",
     "Locked-limit days = untradeable; model them.", "protect"),
174: ("Evaluate strategy performance with limit-move/event trades removed to see the true edge.",
     "Event-stripped view separates real edge from disaster-luck.", "direction"),
180: ("Assembling a continuous contract from the most active front price has rollover artifacts.",
     "Continuous contracts carry rollover seams; know your splice.", "protect"),
182: ("A back-adjusted continuous contract solves the three major problems for most systems.",
     "Back-adjusted continuous = standard for long backtests.", "direction"),
183: ("Test-window size must satisfy statistical soundness AND relevancy - they trade off.",
     "KEY: window sizing = statistics vs relevance tension; state your choice.", "protect"),
184: ("Standard error shrinks as winning trades cluster around the average - sample size drives estimate quality.",
     "Small samples = wide error bars on every stat.", "protect"),
187: ("Degrees of freedom = simulation sample size adjusted for the number of conditions and rules.",
     "KEY: every rule/condition spends degrees of freedom.", "direction"),
188: ("Even 100 days with 1 rule can be statistically sound; rules consume the sample.",
     "DOF math: data minus rules = real sample.", "direction"),
195: ("The Efficient Market Hypothesis (Fama) has enjoyed wide academic support; Pardo disputes its absolutes.",
     "EMH as baseline belief; Pardo positions edges against it.", "direction"),
198: ("Modeling assumption: any given set of values has a beginning, middle, end - stationarity assumption.",
     "Stationarity is an assumption, not a fact; regimes break it.", "protect"),
202: ("A strategy optimized on a steady bull market with stable volatility is fragile when those conditions end.",
     "KEY: regime-fit = fragility; test across regimes.", "protect"),
203: ("A shorter optimization window requires more frequent reoptimization - more responsive but more fragile.",
     "Window length trades responsiveness vs fragility.", "protect"),
204: ("CHAPTER 7 Formulation and Specification opens: translate idea into exact rules.",
     "Specification = the idea made executable.", "direction"),
205: ("The strategy must be specified accurately, completely, and consistently.",
     "Three properties of a valid spec: accurate, complete, consistent.", "direction"),
217: ("CHAPTER 8 Preliminary Testing opens: first round = verify calculations and trades.",
     "Preliminary testing = correctness before performance.", "direction"),
218: ("A robust trading strategy is tough and long lasting; four main features of robustness listed.",
     "Robustness = survives varied conditions, not just profits.", "direction"),
227: ("First-simulation results should be in general agreement with the strategy's theoretical profile.",
     "Theory-vs-result agreement is the first sanity gate.", "protect"),
228: ("If performance deviates dramatically from theory, determine the cause before proceeding.",
     "Dramatic surprise = stop and diagnose, never celebrate.", "protect"),
230: ("Performance is deemed acceptable if it yields a marginal gain or loss vs theory - not extremes.",
     "MARGINAL PERFORMANCE CHECK: too-good first tests are red flags.", "protect"),
232: ("Whether the strategy produces extraordinary profits or gut-wrenching losses, rejecting/accepting now is premature.",
     "Extraordinary early results = suspicious, not promising.", "protect"),
237: ("Test basket: 10 years 1997-2006 chosen for data availability and market variety.",
     "Test period must span varied conditions.", "direction"),
241: ("Test batch: 25 tests, 5 markets, 10 years, 2-year subperiods.",
     "Multi-market multi-period grid = Pardo's minimum bar.", "direction"),
243: ("CHAPTER 9 Search and Judgment opens: optimization stage with search methods.",
     "Search method choice shapes what you find.", "direction"),
248: ("Grid search drawback: speed - full grids become untenable with multiple parameters.",
     "Grid search = exhaustive but exponential.", "protect"),
253: ("Prioritized step search benefits: speed AND assessment of the relative impact of each parameter.",
     "Step search doubles as parameter-importance ranking.", "direction"),
256: ("Hill climbing from the prior example: 191,174 evaluations - still large but attainable.",
     "Directed searches cut the space but risk local optima.", "direction"),
261: ("Simulated annealing: directed search modeled on cooling of molten metals - accepts worse moves early.",
     "SA escapes local optima via temperature schedule.", "direction"),
264: ("Use mutation to reduce the likelihood of getting stuck on a local optimum (genetic algorithms).",
     "GA mutation = anti-local-optimum insurance.", "direction"),
269: ("A serious problem with direct search methods: they will not always find the true performance peak.",
     "KEY: directed search can miss the global peak - reported optimum is search-dependent.", "protect"),
270: ("Performance surfaces have multiple peaks surrounded by steep low valleys.",
     "Multi-modal surfaces: single best-found != global best.", "protect"),
271: ("A search is only as good as its objective function - the OF is the most important choice.",
     "KEY: OF choice dominates search quality.", "direction"),
272: ("Be careful of what you ask for because you just might get it - the OF literally optimizes itself into your bias.",
     "KEY RULE: the OF gives you exactly what you asked for - including the wrong thing.", "protect"),
273: ("Desirable strategy properties: relatively even distribution of trades and of trading profits.",
     "Even distribution = robustness signature.", "direction"),
274: ("Net profit is inadequate as an overall measure of performance.",
     "KEY: net profit alone is an inadequate OF.", "protect"),
277: ("PROM formula: pessimistic return on margin adjusts wins/losses by a discount factor.",
     "PROM = pessimism-adjusted ROE - built-in overfitting discount.", "direction"),
280: ("Subtract an exceptional winning run from performance - it may have been caused by unusual events.",
     "KEY: measure the strategy minus its best run before believing it.", "protect"),
282: ("CHAPTER 10 Optimization opens: optimization contra overfitting is the theme.",
     "Optimization's real job = distinguishing signal from fit.", "direction"),
283: ("Most traders performing optimization are not doing it correctly.",
     "Assume your optimization is wrong until proven otherwise.", "protect"),
285: ("With many strategies, dramatically different parameter sets produce similar performance.",
     "Performance similarity across distant parameters = plateau (good) or flat edge (bad).", "direction"),
286: ("Walk-Forward Analysis identifies the parameter set most likely to produce real-time profits.",
     "WFA = parameter selection by OOS, not IS.", "direction"),
289: ("Identify the key strategy parameters at the outset; fix the rest at reasonable values.",
     "Optimize few parameters; freeze the rest - DOF discipline.", "direction"),
290: ("A parameter is important if scanning it shows dramatic performance change.",
     "Parameter sensitivity scan = importance test.", "direction"),
292: ("Scanning at steps that are too small can inadvertently produce spurious performance peaks.",
     "KEY: fine grids manufacture fake optima.", "protect"),
293: ("Overly fine scan ranges are a contributing factor to overfitting and all its attendant danger.",
     "Scan granularity is an overfitting dial.", "protect"),
294: ("Degrees of freedom = number of data points in calculations plus number of rules.",
     "DOF ledger: calculations + rules vs sample size.", "direction"),
303: ("If only 5 percent of parameter sets are profitable, the top parameter set is likely a statistical accident.",
     "KEY RULE: low profitable-fraction profiles make the top pick a lottery ticket.", "protect"),
306: ("Robustness measures of the optimization profile: top-parameter percentile, profitable fraction, distribution shape.",
     "Profile-level stats beat single-pick stats.", "direction"),
307: ("Positive case: smooth parameter profile with a broad high-performance plateau.",
     "Plateau = robustness; prefer plateau peaks.", "direction"),
309: ("Negative case: spiky optimization space - neighbors of the top parameter perform poorly.",
     "Spiky profile = fragile fit.", "protect"),
310: ("A performance spike is typically a statistical artifact, not a real edge.",
     "KEY: SPIKES ARE ARTIFACTS - validate against neighbors.", "protect"),
312: ("Top parameter with strong neighbors vs one whose neighbors are negative - only the former is trustworthy.",
     "Neighbor check: top pick must sit on a plateau.", "direction"),
314: ("CHAPTER 11 Walk-Forward Analysis opens: the ultimate test of robustness.",
     "WFA = sequential IS-optimize / OOS-trade.", "direction"),
315: ("The core question WFA answers: real robust strategy or curve-fit delusion?",
     "WFA exists to kill curve-fit delusions.", "protect"),
316: ("Walk-Forward Efficiency (WFE) = out-of-sample / in-sample performance ratio - robustness measure.",
     "KEY METRIC: WFE = OOS/IS; <100% = degradation, quantify it.", "direction"),
318: ("WFA viewed as an idiot-proof way of optimizing - extensive experience supports it.",
     "Pardo's strongest claim: WFA makes optimization foolproof.", "direction"),
327: ("Walk-forward = out-of-sample testing = double-blind testing on unseen data.",
     "OOS must be truly unseen - no peeking, ever.", "protect"),
329: ("WFA design factors: data availability, strategy style, pace, relevancy, shelf-life.",
     "WFA parameters must match strategy pace and data reality.", "direction"),
343: ("WFE example: IS annualized $10,000 with WFE 135% predicts ~$13,500 real-time.",
     "KEY: WFE converts backtest into a real-time EXPECTATION with error bars.", "direction"),
345: ("A WFA clearly profitable over the full basket of markets is a very sound and robust strategy.",
     "Basket-level WFA profitability = the actual bar.", "direction"),
346: ("CHAPTER 12 The Evaluation of Performance opens: judging a proven-robust strategy as an investment.",
     "Evaluation = investment-lens: return, risk, consistency.", "direction"),
351: ("Mandelbrot: fractal geometry - market returns have fat tails; normal assumptions understate risk.",
     "Fat tails are measurement-relevant, not academic.", "protect"),
352: ("Understand the market conditions under which the maximum drawdown occurred.",
     "MDD context > MDD number.", "direction"),
355: ("Maximum drawdown is the maximum risk the account must absorb; capital must survive it and keep trading.",
     "KEY: capitalize to survive MDD and continue.", "protect"),
359: ("Return/Retracement Ratio = annualized profit / maximum drawdown.",
     "RRR = the core risk-adjusted OF candidate.", "direction"),
362: ("Consistency is one of the most fundamental characteristics of a good strategy.",
     "Consistency bar: year-by-year, not aggregate.", "direction"),
363: ("Quick consistency check: remove the maximum value from each category and recalculate.",
     "Max-stripped stats = overfitting-resistant summary.", "direction"),
369: ("CHAPTER 13 The Many Faces of Overfitting opens: terminology confusion masks a serious confusion of ideas.",
     "Overfitting chapter = the book's core.", "direction"),
371: ("An overfit strategy is by definition unsuitable for producing real-time trading profits.",
     "KEY DEFINITION: overfit = unsuitable for real-time, regardless of backtest.", "protect"),
374: ("Profit went up 50 percent because the risk doubled - the strategist does not notice.",
     "KEY EXAMPLE: profit gains from risk increases are illusions.", "protect"),
376: ("The statistician's forecasting model: abandoning sound statistical theory = exercise in overfitting.",
     "Abandoning theory for fit = classic overfit path.", "protect"),
380: ("Adding a second variable boosted performance 150 percent - so the trader adds two more.",
     "Variable-adding spiral: each addition needs OOS proof.", "protect"),
381: ("Real-time symptoms of an overfit model: devastating losses - the backtest gives nothing back.",
     "Overfit = guaranteed real-time disappointment.", "protect"),
383: ("Causes of overfitting: incorrect optimization methods, big win in small trade sample, absence of WFA.",
     "KEY CAUSE LIST: bad optimization + small samples + no WFA.", "protect"),
384: ("Degrees-of-freedom count example: 62 DOF consumed by rules on a modest sample.",
     "Count your DOF explicitly - 62 spent on rules is a burden.", "protect"),
386: ("A moving-average strategy consuming 102 degrees of freedom heavily burdens the data sample.",
     "KEY: simple-seeming strategies can eat 100+ DOF.", "protect"),
388: ("Standard error of 100 trades = 1/sqrt(100) = 10 percent.",
     "SE formula: 1/sqrt(n) - 100 trades = 10% error bar.", "direction"),
390: ("Difference between a 91- and 90-period moving average is insignificant (1.1 percent) - fine steps chase noise.",
     "KEY: adjacent-parameter differences < noise = fake precision.", "protect"),
391: ("Optimizing 30 to 100 days in steps of 5 is more appropriate than steps of 1.",
     "PRACTICAL RULE: step size ~5 for MA ranges 30-100.", "direction"),
392: ("The Walk-Forward Test as the cure for overfitting, hindsight abuse, and statistical causes.",
     "WFA = the overfitting cure, formally.", "direction"),
394: ("CHAPTER 14 Trading the Strategy opens: idea -> real-time trading is a long path.",
     "Trading live = final exam with new failure modes.", "direction"),
396: ("Many who attempt to trade fail because they do not master their own emotional and mental horizons.",
     "Psychology kills systems as often as statistics.", "protect"),
399: ("MAXIMUM RISK: evaluating the risk of catastrophic loss in real time.",
     "Catastrophic-risk assessment is a standing duty.", "protect"),
401: ("System stop-loss: $10,000 - analogous to a stop on an open position, at strategy level.",
     "Strategy-level stop = kill-switch before account damage.", "protect"),
402: ("A structural shift in market conditions can be toxic to the strategy.",
     "Regime toxicity monitoring = survival skill.", "protect"),
403: ("Required Capital = drawdown / fraction: $18,000/40% = $45,000.",
     "Capital formula: DD / allowed-DD-fraction.", "direction"),
404: ("Without real-time vs historical evaluation, the trader cannot know whether live performance is acceptable.",
     "Continuous live/sim comparison is non-negotiable.", "direction"),
407: ("Know the profile of wins and their volatility; an unusually large profit often has a specific cause.",
     "Decompose big wins: luck or design?", "protect"),
410: ("The windfall profit: nobody complains, but windfalls are not skill.",
     "Windfalls must be stripped from skill assessment.", "protect"),
412: ("A good trader knows the difference between luck and skill; skill keeps you trading in bad times.",
     "Luck/skill separation = the final doctrine.", "protect"),
413: ("Flat production: a run of uneventful wins and losses may signal a dead edge.",
     "Flat equity = possible edge decay; investigate.", "protect"),
}

CHAPTERS = {
    'front': (1, 38), 'CH1': (39, 52), 'CH2': (53, 84), 'CH3': (85, 100),
    'CH4': (101, 117), 'CH5': (118, 142), 'CH6': (143, 203), 'CH7': (204, 216),
    'CH8': (217, 242), 'CH9': (243, 281), 'CH10': (282, 313), 'CH11': (314, 345),
    'CH12': (346, 368), 'CH13': (369, 393), 'CH14': (394, 414),
    'notes': (415, 424), 'index': (425, 450),
}

def chapter_of(p):
    for name, (a, b) in CHAPTERS.items():
        if a <= p <= b:
            return name
    return '?'

entries = []
for p in range(1, 451):
    ch = chapter_of(p)
    if blank(p):
        entries.append({'page': p, 'kya': 'Blank/figure-only page (no extractable text).',
                        'seekh': 'No content.', 'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'notes':
        entries.append({'page': p, 'kya': 'Endnotes/citation notes for the chapters.',
                        'seekh': 'Citations only.', 'bake_status': 'DATA-NA', 'torch': 'none'})
        continue
    if ch == 'index':
        entries.append({'page': p, 'kya': 'Back-of-book index entries.',
                        'seekh': 'Navigation only.', 'bake_status': 'NO-BAKE', 'torch': 'none'})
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
    entries.append({'page': p, 'kya': kya, 'seekh': seekh,
                    'bake_status': 'NO-BAKE', 'torch': torch})

pm = {
    'artifact': 'pagemap_book7_pardo',
    'book': 'BOOK#7 The Evaluation and Optimization of Trading Strategies - Robert Pardo (2nd ed, 2008)',
    'created': '2026-12-08',
    'exp': 'exp311',
    'pages_total': 450,
    'chapter_map': {k: f'p{v[0]}-{v[1]}' for k, v in CHAPTERS.items()},
    'entries': entries,
    'zero_miss_check': {},
    'note': 'PDF page numbers = fulltext ===PAGE n=== markers (books/pardo_evaluation_fulltext.txt, 450 pages).',
}
counts = {'NO-BAKE': 0, 'TESTED': 0, 'DATA-NA': 0, 'NOISE-CLASS': 0, 'MONITOR': 0}
tc = {'loss-kam': 0, 'protect': 0, 'direction': 0, 'none': 0}
for e in entries:
    counts[e['bake_status']] = counts.get(e['bake_status'], 0) + 1
    tc[e['torch']] += 1
pm['counters'] = {'bake_status': counts, 'torch': tc}
pm['zero_miss_check'] = {
    'total': len(entries),
    'contiguous': [e['page'] for e in entries] == list(range(1, 451)),
    'all_have_seekh': all(e.get('seekh') for e in entries),
    'all_have_torch': all(e.get('torch') in tc for e in entries),
}
json.dump(pm, open('harness/data/book7_pardo/pagemap_book7_pardo.json', 'w'), indent=1, ensure_ascii=False)
print('entries:', len(entries), '| contiguous:', pm['zero_miss_check']['contiguous'])
print('bake_status:', counts)
print('torch:', tc)

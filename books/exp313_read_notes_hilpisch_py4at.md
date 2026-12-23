# EXP313 READ NOTES — BOOK 45: hilpisch_python_algotrading_fulltext.txt
Yves Hilpisch, "Python for Algorithmic Trading" (O'Reilly 2020/2021), 616pp, 15,038 lines. READ_COMPLETE zero-miss (lines 1-2850 prev session + 2851-15038 this session).

## Book map
- Preface: Dataism; 5 meta-topics (data, backtesting, real-time, platforms, automation); layer architecture P-1.
- Ch1 Python & algotrading: origins, vectorization 8x, trading motives, Harvey 2016 alpha stats, 4 canonical strategies.
- Ch2 Infrastructure: conda/Miniconda, Docker, DigitalOcean Droplet, Jupyter Lab SSL setup, install/setup scripts.
- Ch3 Financial data: CSV/Excel/JSON I/O, Quandl, Eikon API (historical + news), HDFStore/TsTables/SQLite3 storage, sample_data GBM script.
- Ch4 Vectorized backtesting: NumPy/pandas vectorization, SMA crossover, time-series momentum, mean reversion, transaction costs, data snooping & overfitting, 3 backtester classes (SMA/Mom/MR).
- Ch5 ML prediction: linear regression (levels=fake/returns=coin-flip/sign-target=52%), logistic regression, Keras DNN, feature engineering (momentum/vol/distance), in-sample vs OOS honesty.
- Ch6 Event-based backtesting: BacktestBase/LongOnly/LongShort classes, third side of performance (trade count), CFD margin call mechanics.
- Ch7 Real-time: ZeroMQ PUB-SUB tick server/client, online momentum algorithm (iloc[-2] rule), Plotly streaming.
- Ch8 Oanda: tpqoa, historical minute bars, leverage/margin math, streaming, MomentumTrader live class, account info.
- Ch9 FXCM: fxcmpy, tick data reader (4.5M rows/wk), candles, orders, hedge vs net accounts.
- Ch10 Automation: Kelly criterion (binomial f*=p-q; stocks f*=(mu-r)/sigma^2, half-Kelly), AdaBoost ML strategy on Oanda M10, optimal leverage, VaR/drawdown risk analysis, model persistence (pickle model+mu+std), online MLTrader, infrastructure, logging+ZeroMQ monitoring, step-by-step deployment.
- Appendix A: Python/NumPy/matplotlib/pandas crash course + SPX-VIX case study (corr negative, MDD 19.78%, 417d longest drawdown).
- Index + author bio.

## Torch entries (from scratch)
#45-1 Preface: Dataism quote (Harari) — data as new oil/religion of data science.
#45-2 5 meta-topics: data, backtesting, real-time, platforms, automation.
#45-3 Layers Fig P-1: infra → data → vectorized backtest → event-based backtest → sockets → platform APIs → automation.
#45-4 Ch1: Python origins 1991, finance adoption ~2011.
#45-5 Pseudo-code = Python: Euler GBM discretization readable as executable pseudo-code.
#45-6 NumPy 2006: vectorization 8× speedup — 1M MC simulations 1.15s → 160ms.
#45-7 pandas 2008: Wes McKinney at AQR; DataFrame = central object.
#45-8 Trading motives: beta trading, alpha generation, static/dynamic hedging, ALM, market making.
#45-9 Goldman 600→2 traders — automation displacement of manual traders.
#45-10 Delta hedging = oldest algorithmic trading strategy.
#45-11 Alpha = strategy return − benchmark return, unadjusted (no risk adjustment).
#45-12 Harvey et al 2016 (Man Group): systematic macro best alpha 4.85%/yr, appraisal ratio 0.44 vs discretionary 0.31.
#45-13 Systematic equity only beats discretionary risk-adjusted: 0.35 vs 0.25.
#45-14 Active fund underperformance: 66% (1yr), 84% (5yr), 82% (10yr) — 2015 SPIVA data.
#45-15 4 canonical strategies: SMA crossover, momentum, mean reversion, ML/DL.
#45-16 Ch2 infra: Python deployment pain = deps/versions; solution conda/Miniconda.
#45-17 conda envs: create/activate/export --no-builds/remove — reproducible environments.
#45-18 mkl auto-installed on Intel — 10-100× faster math libs.
#45-19 Docker: image=class, container=instance; Dockerfile + install.sh → pyalgo:basic 1.79GB.
#45-20 DigitalOcean Droplet $5/mo or $0.007/hr hourly billing — cheap production testing.
#45-21 Jupyter Lab SSL: self-signed OpenSSL cert 365 days, rsa:2048 + passwd() hash in jupyter_notebook_config.py (ip 0.0.0.0, allow_root).
#45-22 install.sh stack: numpy/pytables/pandas/scipy/matplotlib/seaborn/quandl/sklearn + pip plotly/tensorflow/keras/tpqoa.
#45-23 setup.sh orchestrator: scp files + ssh bash install.sh — scripted infra deployment.
#45-24 Ch3: Table 3-1 data types = structured/unstructured × historical/real-time.
#45-25 AAPL.csv April 2020: Date,HIGH,CLOSE,LOW,OPEN,COUNT,VOLUME — Eikon export format.
#45-26 Pure-Python csv mean close 272.386 awkward vs pandas data['CLOSE'].mean() one-liner.
#45-27 pandas read_csv(index_col=0, parse_dates=True) → DatetimeIndex DataFrame — the standard entry idiom.
#45-28 One-line exports: data.to_excel / to_json; xlwings for intelligent Python-Excel interaction.
#45-29 Open data sources shrinking (Yahoo/Google killed by licensing) — Quandl the exception; unified API, default returns DataFrame.
#45-30 Quandl BCHAIN/MKPRU BTC/USD 2009-2020, resample('A').last() yearly.
#45-31 Quandl FSE/SAP_X: 579 rows but only 257 non-null Open — data quality gaps are normal; inspect non-null counts.
#45-32 Quandl VOL/MSFT: option implied vols Hv10..Hv180/IvMean30/60/90 — premium data with free samples.
#45-33 Eikon = Refinitiv terminal (Bloomberg competitor); eikon pip package; requires local Workspace desktop app for API session.
#45-34 Eikon get_timeseries: tick/minute/hour/daily/weekly/monthly/quarterly/yearly intervals; multi-index DataFrame per symbol.
#45-35 Minute-bar retrieval 3 symbols 2s wall time; tick retrieval 47,346 ticks for 30 min AAPL.
#45-36 Tick data heterogeneous intervals — resample('30s', label='right').agg({'VALUE':'last','VOLUME':'sum'}) to bars.
#45-37 Eikon unstructured data: get_news_headlines(query='R:AAPL.O macbook') + get_news_story(storyId) → HTML — NLP-ready news pipeline.
#45-38 Storage principle: "retrieve once, use multiple times" / "write once, read multiple times".
#45-39 HDFStore: 5M×10 DataFrame 420MB written in ~1s, read in 0.8s — near hardware max; CSV much slower.
#45-40 to_hdf(format='table'): slower but appendable + searchable on disk via PyTables.
#45-41 TsTables: hierarchical y/m/d storage; 2.5M one-second rows appended 739ms; read_range() 12-46ms — optimized for "write once, retrieve multiple times".
#45-42 TsTables chunks 86,400 rows/day (1s freq); date-range retrieval milliseconds.
#45-43 SQLite3 to_sql: 1M rows 5s write, 105MB disk (2×+ overhead vs HDF5) — but SQL queries out-of-memory; SELECT WHERE analytics.
#45-44 SQLAlchemy abstraction for MySQL backends via pandas.
#45-45 sample_data.py: GBM generate_sample_data(rows, cols, freq) — r=0.05, sigma=0.5, normalize to 100.
#45-46 Ch4 vectorized backtesting: SMA/momentum/mean-reversion + data snooping warnings.
#45-47 Vectorized BT use-cases: simple strategies, interactive exploration, visualization, comprehensive parameter scans (speed).
#45-48 Python list * int replicates ([1,2,3]*2 → 6 elements) — why pure Python has no vectorization.
#45-49 np.where() = vectorized conditional: position = np.where(SMA1 > SMA2, 1, -1) — one line trading rule.
#45-50 EUR/USD SMA 42/252 2010-2019: passive −17.7% log, strategy +25.3% log (gross 0.838 vs 1.288).
#45-51 Strategy returns = position.shift(1) * returns — the shift(1) prevents look-ahead; sacred idiom.
#45-52 Log returns additive → cumsum().apply(np.exp) = gross performance; sum().apply(np.exp) = final.
#45-53 Annualization: mean*252, std*√252 (log space); exp(mean*252)−1 in regular space.
#45-54 Max drawdown = max(cummax − cumret); EUR/USD SMA strategy MDD 17.78pp.
#45-55 Longest drawdown period: temp = drawdown[drawdown==0]; periods = diff of new-high dates; max 596 days — psychologically brutal.
#45-56 SMAVectorBacktester class: get_data/set_parameters/run_strategy/plot_results/update_and_run/optimize_parameters.
#45-57 scipy brute force optimization: brute(update_and_run, ranges, finish=None) — returns (48, 238) optimal, perf 1.5 vs 1.29.
#45-58 Optimized params barely moved from 42/252 → robustness signal (42→48, 252→238 neighborhood).
#45-59 Two momentum types: cross-sectional (buy relative winners vs peers, Jegadeesh-Titman 1993: 3-12mo holding positive) vs time-series (own past returns, Moskowitz 2012: momentum in virtually every instrument, challenges random walk).
#45-60 Gold XAU= momentum(1): sign of last return — underperforms passive.
#45-61 Momentum(3): rolling 3-day mean sign — beats both momentum(1) and passive.
#45-62 Momentum(2): much worse — performance hyper-sensitive to window parameter (overfitting smell).
#45-63 Intraday momentum: AAPL 1-min bars May 5 2020, m=1,3,5,7,9 — all beat stock intraday; expected stronger intraday than interday.
#45-64 SPX 1-min same: all 5 momentum configs positive (before costs).
#45-65 MomVectorBacktester adds amount + tc (proportional transaction costs).
#45-66 THE cost bomb: XAU= momentum(3) 10000→20797 no costs; with tc=0.1% → 10749, outperformance −2652 — "even small transaction costs deteriorate performance significantly" via high trade frequency.
#45-67 Mean reversion = negative autocorrelation assumption; momentum = positive. Opposite bets on same data.
#45-68 Mean reversion machinery: distance = price − SMA(25); threshold 3.5; short above, long below, flat on sign-cross, ffill positions.
#45-69 np.where chaining + ffill().fillna(0) — stateful position column in 4 vectorized lines.
#45-70 GDX MR SMA25/thr3.5: long flat periods visible as flat strategy curve — neutral position = no P&L but no risk.
#45-71 MRVectorBacktester inherits MomVectorBacktester, replaces run_strategy only — OOP reuse.
#45-72 GLD MR SMA43/thr7.5 with tc=0.1%: 13542 vs 10000 (outperf 646) — MR trades less, survives costs better than momentum.
#45-73 Data snooping (White 2000): same data used more than once for inference/model selection = intellectually dishonest results.
#45-74 Overfitting (Man Institute): model describes noise rather than signal; good on tested data, no predictive power on new data; there is a cost — overfitted strategy underperforms.
#45-75 Bailey et al 2015: trivial to test millions of strategies on finite data; weak signal-to-noise → calibration profits from past noise, not future signal → overfit backtest.
#45-76 Ioannidis 2005: most published research findings are false; truth probability depends on prior, power, significance — applies to trading research too.
#45-77 Hilpisch disclaimer: book examples chosen for good results deliberately; "proper and diligent strategy research is what markets compensate for, not brute-force data snooping."
#45-78 Full SMA class code: data prep with rolling SMAs; set_parameters recomputes columns; update_and_run returns NEGATIVE perf for minimizer.
#45-79 Full Mom class: trades = position.diff().fillna(0) != 0; data['strategy'][trades] -= tc — costs charged only on position changes.
#45-80 Full MR class inherits everything; only run_strategy replaced with threshold logic.
#45-81 Ch5 ML prediction: Terminator quote opener; linear/logistic regression + DNNs for direction prediction.
#45-82 Direction prediction = classification (up/down), not estimation (magnitude) — simplification that unlocks ML tools.
#45-83 Core assumption: efficient market hypothesis does not hold universally; patterns repeat and can be mined.
#45-84 polyfit/polyval OLS basics; extrapolation beyond data domain via enlarged xn grid.
#45-85 Time-series ordering matters for prediction: lags = number of past values as inputs (3 lags → A·x=b matrix).
#45-86 np.linalg.lstsq generalizes polyfit to multi-feature: lstsq(m[:lags].T, m[lags])[0].
#45-87 EUR/USD 5-lag level regression: coeffs [0.986, 0.023, −0.048, 0.050, −0.012] — today's price ≈ tomorrow's = random walk hypothesis confirmed in least-squares sense.
#45-88 Prediction plot = original shifted right 1 day — level prediction is visually deceptive.
#45-89 Return prediction: coeffs tiny (±0.03), no magnitude predictability — regression cannot predict return sizes.
#45-90 Hit ratio trick: hits = np.sign(return * prediction).value_counts(); 1250 vs 1242 = 49.9% ≈ coin flip for raw regression.
#45-91 Regressing on sign(returns) instead of returns: hit ratio 51.9% — sign-target regression beats value-target by 2pp.
#45-92 In-sample sign-regression strategy: 0.784 → 1.654 gross — but in-sample, no costs.
#45-93 KEY insight box: hit ratio is only one side; market timing (getting the rare big moves right) is the other. Sub-50% hit ratio can still outperform if big days are caught; >50% can underperform if big days missed.
#45-94 LRVectorBacktester: in-sample fit + out-of-sample evaluation split — the honest structure.
#45-95 EUR= LR OOS (2018-19): 10160 vs 9442 outperf — survives OOS before costs.
#45-96 GDX LR lags=7 OOS after costs: 28513 vs 13624 — rare case surviving costs OOS.
#45-97 scikit-learn 3-step API: model selection → fit → predict; unified across all models.
#45-98 LogisticRegression(C=1e7, solver='lbfgs'): C large = less regularization weight.
#45-99 GLD logistic 3 lags: hit 53.3-54.5% but performance WORSE than linear regression despite higher hit — hit ratio ≠ performance (again).
#45-100 5 lags logistic: hit drops to 53.1%, performance rises to 2.657 — more evidence hit-ratio/performance decoupling.
#45-101 EUR= logistic 15 lags OOS 2019: 10580 vs 9851 — small outperformance, no costs.
#45-102 GDX logistic 10 lags OOS 2018: outperf 4033 no costs; with tc=0.0025 → outperf 934 — costs ate 80% of edge.
#45-103 Box: stellar in-sample ML results usually = simplifying assumptions + overfitting; OOS + costs often flips to net loss.
#45-104 Keras/TensorFlow DNN: Sequential → Dense(64, relu) → Dense(64, relu) → Dense(1, sigmoid); binary_crossentropy; Adam(learning_rate=0.0001).
#45-105 DNN hygiene: set_seeds (random/np/tf); cutoff='2017-12-31' train/test split; Gaussian normalization (x−mu)/std with TRAIN mu/std applied to test — no leakage.
#45-106 DNN validation_split=0.2, shuffle=False for time series.
#45-107 DNN EUR= results: train accuracy 51.5%, test 50.5% — barely above coin flip, yet strategy beat passive OOS (1.109 vs 0.934) via timing of big moves.
#45-108 Feature engineering beyond lags: momentum = rolling(5).mean().shift(1); volatility = rolling(20).std().shift(1); distance = price − SMA(50), all shift(1).
#45-109 Enriched features: train accuracy 56.5%, test 55.1%; OOS strategy 1.144 vs 0.934 — features helped more than architecture.
#45-110 "Predicting future market movements is the holy grail... This chapter does not claim to have found it."
#45-111 Ch6 event-based backtesting: vectorized limits = look-ahead bias, simplification (fixed costs/non-divisible units unmodelable), non-recursiveness (no path-dependent state).
#45-112 Event = arrival of new data (new bar/tick/rate change/stop-loss hit); bar = one unit of new data.
#45-113 Event-based advantages: incremental (like reality), realistic modeling, path dependency (max/min so far), reusability (OOP), close to trading (code reusable live).
#45-114 BacktestBase design: initial_amount private + running amount; ftc/ptc costs; units/position/trades state; verbose flag.
#45-115 place_buy_order: amount −= units*price*(1+ptc) + ftc; place_sell_order: amount += units*price*(1−ptc) − ftc — costs on both sides.
#45-116 No liquidity check in base class — economic simplification (assumes unlimited credit); technical simplification: no both-params-missing guard.
#45-117 close_out: amount += units*price; final balance, net performance %, trades executed printed.
#45-118 BacktestLongOnly loop skeleton: for bar in range(SMA2, len(data)): if position==0 → buy signal check; elif position==1 → sell check; close_out at end.
#45-119 THE trades-count insight (third side of performance coin): hit ratio + market timing + NUMBER OF TRADES. AAPL long-only no costs: momentum 1267% beats SMA 462%; with $10 fixed + 1% proportional: SMA 420% vs momentum 281% — momentum's trade frequency ate its edge.
#45-120 Long-only MR 50/5: 439% no costs → 54% with costs — worst cost sensitivity (most trades).
#45-121 BacktestLongShort go_long/go_short: close opposite position first (units=-self.units), then open new.
#45-122 Long-short reality check: ALL strategies worse than long-only, some pile up debt: AAPL MR long-short with costs = −5111 final (−151% net) — debt position possible without margin checks.
#45-123 CFD margin call mechanics: 100k position, 5% margin 5k; 10% adverse move → equity wiped, +5k more required; margin stop-outs close at 0 equity if configured.
#45-124 Optional backtesting frameworks: bt, Backtrader, PyAlgoTrade, Zipline (Quantopian) — but self-contained code teaches the mechanics.
#45-125 Ch7 real-time: socket terms (network socket, socket address, protocol, socket pair, API).
#45-126 ZeroMQ PUB-SUB pattern = radio broadcast: one publisher, thousands of simultaneous subscribers — perfect for tick data distribution.
#45-127 Tick server: zmq.Context, socket(zmq.PUB), bind tcp://0.0.0.0:5555; GBM simulate_value with randomized sleep(0-2s) = random tick arrival.
#45-128 dt scaling ×500 to make intraday movements visible in simulation.
#45-129 Tick client: socket(zmq.SUB), connect, setsockopt_string(zmq.SUBSCRIBE, 'SYMBOL') — channel subscription mandatory even with one symbol.
#45-130 String-based messages preferred over pickle/pyobj for cross-language platform compatibility (JSON standard).
#45-131 Online vs offline algorithms: online = incremental data, only current+past state, no foresight — realistic for trading; offline = complete dataset from start.
#45-132 Online momentum algorithm: collect ticks → resample('5s', label='right').last() → log returns → rolling(mom).mean() sign → signal.
#45-133 CRITICAL online detail: use momentum.iloc[-2] not [-1] — last resampled bar incomplete (label='right'); acting on [-1] = acting on partial data.
#45-134 min_length counter increments per signal — bars must accumulate before first trade; min_length = mom + 1 initially.
#45-135 Plotly FigureWidget streaming: fig.data[0].x = times, fig.data[0].y = prices updated in receive loop — live plots in Jupyter.
#45-136 Three streams: price + SMA1(5) + SMA2(10) in one widget; three sub-plots: price/returns/momentum via make_subplots.
#45-137 Streaming bar plots: 8-float messages → add_bar with fixed x, changing y.
#45-138 Ch7 milestone: "work with both historical structured data AND real-time streaming data — major milestone toward automated operation."
#45-139 Ch8 Oanda: platform choice factors = instruments, strategies (shorting?), costs, technology (APIs), jurisdiction.
#45-140 CFDs: leveraged (10:1-50:1), margin-traded, losses can exceed capital; Swiss Franc event → broker insolvencies; CFD ≠ underlying (issued by provider).
#45-141 Oanda strengths: RESTful + streaming APIs, free paper trading accounts with FULL tech access, easy paper→live transition.
#45-142 Credentials via configparser pyalgo.cfg [oanda] account_id/access_token/account_type — plain text = security risk; encrypt in production.
#45-143 tpqoa wrapper (pip git+https://github.com/yhilpisch/tpqoa.git) over v20 package.
#45-144 get_history(instrument, start, end, granularity, price): S5/M1/D intervals, price='A'/'B'/'M' (ask/bid/middle).
#45-145 Oanda M1 backtest EUR_USD: momentum 15/30/60/120 bars on 2 days of minute data.
#45-146 Leverage math: 10k EUR at 1.1, +0.005 → +50 (0.5% unlevered); 20:1 leverage margin 500 → 10% return. Downside: to 1.08 → −200 = −40% of margin.
#45-147 Warning box: 10:1 leverage → 10% adverse move = 100% margin loss. "Make sure to apply appropriate risk measures, such as stop loss orders."
#45-148 api.stream_data(instrument, stop=10) — bid/ask tick stream via callback.
#45-149 create_order full signature: units(+long/−short), price (limit), sl_distance (mandatory in Germany), tsl_distance, tp_price, touch (market-if-touched).
#45-150 MomentumTrader(tpqoa.tpqoa) class: on_success collects ticks → resample bar_length → mid → returns → rolling momentum sign → orders (units*2 flip logic).
#45-151 Flip logic: neutral→long = +units; short→long = +2*units (close short + open long in one order).
#45-152 get_account_summary: balance/NAV/marginUsed/marginAvailable/unrealizedPL/marginCallPercent; get_transactions(tid) + print_transactions history.
#45-153 Position closeout: create_order(instrument, units=−position*units) — the universal flatten idiom.
#45-154 Ch9 FXCM: fxcmpy wrapper, tick data reader (4.5M rows/week EURUSD, 103MB), candles reader (bid+ask OHLC ×8 cols + tickqty), get_candles m1..M1 periods.
#45-155 FXCM order methods: create_market_buy_order/close_all_for_symbol/close_all; demo accounts default HEDGE accounts (long+short coexist) vs Oanda NET accounts; quantities in 1,000s (amountK).
#45-156 Ch10 automation: Domingos quote — "computers are too stupid and they've already taken over the world."
#45-157 Kelly binomial: f* = p − q; p=0.55 → f*=0.1 (bet 10% per round); long-term wealth = maximize geometric growth rate G(f) = p·log(1+f) + q·log(1−f).
#45-88b Bet-everything maximizes expected value but guarantees ruin in repeated game — expectation is a one-shot concept, wealth is a path.
#45-159 Kelly simulation: 50 series × 100 tosses; f=0.05 lower growth, f=0.25 higher avg but higher vol, f=0.5 sometimes LOWER avg (overbetting destroys compounding).
#45-160 Kelly stocks: f* = (μ − r)/σ² — S&P 500 2010-2019: μ=9.99%, σ=14.76% → f*=4.59 = optimal LEVERAGE 4.59×.
#45-161 Practitioners use half Kelly (2.3) — full Kelly equity path erratic; leverage 4.6 gives ~14× equity over 10y but wild drawdowns.
#45-162 Kelly intuition: higher leverage when μ higher, σ lower; f* similar to Sharpe ratio but different (mean/variance not mean/std).
#45-163 ML strategy Oanda M10 bars: features return/vol/mom/sma/min/max × 6 lags = 36 features; direction label ±1.
#45-164 AdaBoost(DecisionTree max_depth=2, n_estimators=15, min_samples_leaf=15): train accuracy 80.5%, test 56.7% — big in-sample/OOS gap normal.
#45-165 Test set: 77 position changes; strategy_tc = np.where(diff != 0, strategy − ptc, strategy) — cost only on trade days.
#45-166 EUR_USD week result: passive 0.990, strategy 1.016, after costs 1.008 — tiny edge, one big down-move caught correctly (footnote 2: getting largest movements right is paramount).
#45-167 Optimal leverage on strategy: mean/var → full Kelly 114.7×, half Kelly 57.3× — theoretically feasible with FX CFDs but insane practically; jurisdiction caps apply (Germany).
#45-168 Risk analysis at leverage 30: initial equity 3333 → position 100k; MDD 511 EUR; longest drawdown period 7.3 hours.
#45-169 VaR via scs.scoreatpercentile on log returns × equity: 10-min horizon 99% VaR=132; resampled 1H horizon VaR jumps to 245 — horizon scales risk.
#45-170 Model persistence: pickle.dump({'model': model, 'mu': mu, 'std': std}) — normalization params are PART of the algorithm; must persist with model.
#45-171 Online MLTrader: same features/lags/window as training; prepare_features normalizes with persisted mu/std; predict on iloc[-1] features; order on signal.
#45-172 Deployment parameter rule: live parameters (bar length, window, lags) MUST match training/backtest parameters — "could also be persisted on disk and read with the algorithm."
#45-173 Infrastructure requirements: reliability (99.9%+, backups, redundancy), performance (CPU/RAM/SSD/connections), security (passwords, SSL, disk encryption, physical).
#45-174 Never deploy from local machine: web/power loss → dead algorithm + unintended open positions + corrupted data → wrong signals → wrong trades. Cloud only.
#45-175 DigitalOcean smallest Droplet enough for dev/test; $5/mo, hourly billing, created in minutes, destroyed in seconds.
#45-176 logger_monitor(message): writes to log file AND sends via ZeroMQ PUB socket — logging and monitoring in one function.
#45-177 Monitoring subscriber on local machine: zmq.SUB connect to server IP:5555, SUBSCRIBE '' (all messages), recv_string loop — remote real-time observability.
#45-178 Footnote: socket communication plain text unencrypted = production security risk.
#45-179 Footnote: simple text log fine to start; HDF5/database better for financial data persistence.
#45-180 Deployment steps visual: configure Oanda leverage (Kelly) → create Droplet → install Python env → upload scripts + credentials → run strategy → monitor locally via socket.
#45-181 Appendix A Python: dynamic typing; big ints arbitrary precision (10^100, bit_length 333).
#45-182 f-strings (3.6+): f'{name:s}, {age:d}, {height:4.2f}' — modern replacement idiom.
#45-183 tuple immutable/list mutable/dict key-value — core structures with nesting.
#45-184 Idioms: list comprehension, lambda, map, *args, if-elif-else returns.
#45-185 NumPy ndarray: homogeneous dtype → contiguous memory → speed; reshape multi-dim; slicing/boolean selection.
#45-186 Vectorization trade-off: np.sin on 1M ndarray 24.6ms vs list-of-math.sin 239ms vs np.sin-in-list-comp 1.24s — BUT 8MB memory footprint; Numba/Cython alternatives.
#45-187 np.sin on Python floats in list comp is 5× SLOWER than math.sin — vectorize only on ndarrays, not scalars.
#45-188 Random: standard_normal, poisson, seed for reproducibility; mean/std correction to exactly 0/1.
#45-189 matplotlib: style seaborn, dpi 300, serif; line/hist/bar; polyfit degrees 1/3/9 comparison.
#45-190 pandas DataFrame: head/tail/info/describe; iloc (position) vs loc (label); boolean masks & |; .query('no2 > @a') with local vars.
#45-191 pandas I/O: to_csv/read_csv(index_col=0, parse_dates=True); HDFStore write/read ~instant.
#45-192 SPX-VIX case study: join/merge/constructor-dict 3 ways to combine; log returns vectorized over both columns.
#45-193 SPX-VIX correlation strongly negative (scatter + polyfit regression line) — VIX hedges equity.
#45-194 SPX stats 2010-2019: ret 10.5%, vol 14.8%, Sharpe 0.64 (r=1%); VIX vol 122.9% — vol-of-vol extreme.
#45-195 SPX MDD: absolute 579.65 points, relative 19.78%, longest drawdown period 417 days.
#45-196 Hilpisch author bio: Python Quants/AI Machine CEO, DX Analytics, CQF lecturer; books AI in Finance, Python for Finance, Derivatives Analytics, Listed Vol Derivatives.
#45-197 Index confirms coverage: no risk-parity, no portfolio construction — book is execution/automation-focused, complements Carver (portfolio) and Kissell (execution) perspectives.

## Trade2 takeaways (10)
#T1 shift(1) discipline: strategy returns ALWAYS = position.shift(1) * returns — look-ahead prevention is one character (shift) and the whole difference between fake and honest backtests.
#T2 Three sides of performance: hit ratio + market timing + number of trades. Momentum 1267%→281% with 1% costs on AAPL proves trade frequency is a first-class strategy parameter.
#T3 Costs kill high-frequency edges: XAU= momentum 3d: +107% no costs → −26.5% outperformance with 0.1% tc. Model tc from trade count: costs charged only where position.diff() != 0.
#T4 Kelly sizing: f* = (μ−r)/σ²; use half-Kelly in practice. It converts backtest μ/σ directly into leverage — Trade2 can compute its own optimal leverage from baseline stats (carefully, μ is estimated with huge CI per Carver #44).
#T5 Level prediction is fake (random walk: today ≈ tomorrow); direction classification (sign target) is the honest, learnable formulation. Hit ratio ~52-56% OOS is realistic; 80% train accuracy = overfitting signature.
#T6 Feature engineering beats architecture: momentum/vol/distance features moved DNN test accuracy 50.5%→55.1% more than any hyperparameter. Persist mu/std WITH the model (pickle dict) — normalization is part of the algorithm.
#T7 Online algorithm rules: resample(label='right') → act on iloc[-2] (last complete bar), never [-1]; live params (bar/window/lags) must match training params exactly; min_length gating before first trade.
#T8 Event-based backtester skeleton (BacktestBase: state amount/units/position/trades + ftc/ptc + close_out) is directly portable to Trade2's event loop; vectorized BT can't do fixed costs, unit non-divisibility, or path-dependent state.
#T9 Deploy never from local: power/net loss = dead algo + orphan positions. Cloud + logging AND socket monitoring (logger_monitor writes file + PUB socket); flatten with units=−position*units at session end.
#T10 Data snooping self-check: if examples were selected because they "show good results" (Hilpisch admits his book does this), the result is noise. Honest structure = in-sample fit → out-of-sample eval → costs → THEN belief; most published findings are false (Ioannidis).

---
Ledger entry 39 of 50. Books 1-45 complete. Next: kissell_science_algotrading (22,134 lines).

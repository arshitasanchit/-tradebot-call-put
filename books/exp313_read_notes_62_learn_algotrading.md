# BOOK 62 — learn_algotrading_python = Donadio & Ghosh, "Learn Algorithmic Trading: Build and deploy algorithmic trading systems and strategies using Python and advanced data analysis" (Packt, 2019)

- Source: books/learn_algotrading_python.pdf → learn_algotrading_python_fulltext.txt (12,092 lines, 10 chapters)
- Status: READ_COMPLETE_EXP313 — zero-miss stride read (coverage chunks: 1-500, 500-1300, 1300-2300, 2300-3400, 3400-4600, 4600-5800, 5800-7000, 7000-8300, 8300-9600, 9600-10900, 10900-12092 + index tail)

## Structure
Ch1 Algo Trading Fundamentals; Ch2 Technical Analysis (SMA/EMA, RSI, STDEV, momentum, Bollinger, APO); Ch3 Basic ML (SVM, supervised learning); Ch4 Classical Strategies (momentum, mean reversion); Ch5 Sophisticated Strategies (vol-adjusted mean reversion, pairs trading, stat arb); Ch6 Risk Management (types of risk, VaR, regulatory violations); Ch7 Building a Trading System (gateways, book builder, order manager); Ch8 Connecting to Exchanges (FIX protocol); Ch9 Backtester in Python (event-driven, simulated clock); Ch10 Adapting to Market Participants and Conditions (profit decay, signal dictionaries).

## TORCH entries

#62-1 [T] Historical speculation bubbles (tulips, Mississippi Company, railroads) all ended badly — the book's opening lesson: profitability is ephemeral, risk is inherent. Trading is zero-sum: less-informed/less-sophisticated participants lose to more-informed (data/signal/analytics edge) and more-sophisticated (C/C++ microsecond, FPGA sub-microsecond) participants.

#62-2 [T] Signal → position → orders pipeline in pandas: signal from price diff (np.where on daily diff), positions = signal.diff() to prevent consecutive same-side orders; adjusted close used so splits/dividends are pre-handled. Data caching pattern: load pickle if exists else DataReader + to_pickle (resume-safe design principle — identical to exp313's stage-caching rule).

#62-3 [T] Technical indicator zoo implemented from scratch: SMA/EMA (smoothing factors K_FAST/K_SLOW), RSI (avg gain/loss over 20 days, RS = gain/loss, RSI = 100−100/(1+RS)), STDEV (volatility measure feeding risk adjustments), momentum (price − price n periods ago, MAs of MOM detect sustained trends), Bollinger bands (SMA ± k·STDEV), APO (absolute price oscillator = fast EMA − slow EMA).

#62-4 [T] Classical momentum strategies: moving average crossover (single MA → too many whipsaws), dual MA crossover (20/100: short>long = long position; signal.diff() = orders), turtle trading (N-day highs/lows, no MAs), naive consecutive-day momentum (5 consecutive up days → buy). Mean reversion family: Bollinger-band reversion, RSI-based, APO-gated reversion with vwap-tracked open PnL and profit-taking thresholds.

#62-5 [T] VOLATILITY-ADJUSTED STRATEGY CORE (Ch5, the book's best practical idea): compute stdev_factor = stdev/average_stdev (0→low vol, 1→normal, >1→high); then (a) EMA smoothing factors scale by K·stdev_factor (more reactive in high vol), (b) APO entry thresholds scale UP by stdev_factor (less aggressive entries in high vol), (c) MIN_PROFIT_TO_CLOSE scales DOWN by 1/stdev_factor (more aggressive profit-taking in high vol — holding is riskier). One scalar adjusts signal reactivity, entry aggressiveness, and exit aggressiveness coherently.

#62-6 [T] Pairs trading / statistical arbitrage workflow: compute correlation matrix, pick highly-correlated pairs, z-score the spread, trade the reversion with dynamic hedge ratios; demonstrated on CAD/USD with major pairs as leading signals. Relationships break down — stat arb dies when the underlying correlation structure changes.

#62-7 [T] Risk taxonomy: (1) trading-loss risk (zero-sum competition), (2) REGULATORY violation risk (astronomical fines, bans — multi-year businesses die from one violation). Top algo violations: SPOOFING (non-bona-fide orders to fake liquidity depth, then trade the induced move — illegal, exchange surveillance detects it, first conviction = 3 years prison), QUOTE STUFFING (mass order/cancel floods to slow competitors' market-data processing — now infeasible due to message limits), BANGING THE CLOSE (disruptive closing-auction trading), plus layering, wash trading, front-running.

#62-8 [T] Market risk quantification: VaR and expected shortfall, position limits, stop-losses, drawdown-based kill switches; operational risk includes software bugs (the fat-finger class) — hence compliance checks between order generation and gateway dispatch.

#62-9 [T] Trading system architecture (Ch7): design inputs = asset class (equities 6,000 symbols 2 exchanges vs FX ~100 pairs but hundreds of LPs), strategy type (HFT microseconds → C++/Java; multi-day → Python fine), number of users/strategies (more orders → sequential validation → faster system needed). Components: gateway (network I/O, authentication, subscriptions — most critical), book builder (merge + sort multi-venue books), trading strategy (signal + execution parts), order manager, market simulator.

#62-10 [T] Naive limit order book: O(N) insertion, O(N log N) sort — production books need ordered tree structures for O(log N) insert and O(1) best-price lookup. Book events fire only on top-of-book changes (bid/ask price+quantity snapshots); unit tests cover new/amend/delete/event generation.

#62-11 [T] FIX protocol (Ch8): initiator/acceptor sessions, message types (35=A logon, admin vs app messages), callbacks onLogon/onLogout/toApp/fromApp; network media tradeoffs — wire (reliable, slow), fiber, microwave (fastest point-to-point, used for Chicago-NJersey routes).

#62-12 [T] Event-driven backtester (Ch9): all components run in a loop fed by simulated tick stream — LP → gateway → book builder → strategy → order manager → market simulator. Advantages: look-ahead bias elimination (events arrive in order, cannot peek ahead), code encapsulation (swap MarketSimulator for production gateway), risk-management insertion points. Disadvantages: threads must be made deterministic, slow execution, heavy plumbing (logging, unit tests, version control).

#62-13 [T] Market simulator realism parameters: ack latency, fill latency, filling conditions, volatility-dependent fills, market-making estimates. THE SIMULATED CLOCK: a SimulatedRealClock class returns either real datetime.now() or the timestamp of the last processed tick — every component must call getTime() instead of reading the wall clock, so timeout threads (order ack 5s timeouts) behave identically in backtest and production. This is the clean solution to deterministic backtesting of latency-sensitive logic.

#62-14 [T] Profit decay taxonomy (Ch10): (1) signal predictive-power decay (discovery by other participants, competition eroding edge — XR Trading example), (2) parameter non-optimality (static 20/40-day windows go stale), (3) information leak (your flow reveals your strategy — countermeasures: GTC orders for queue priority, icebergs to hide size, stop orders pre-positioned, IOC/Fill-and-Kill to mask liquidity; taken too far = spoofing, illegal), (4) broken underlying assumptions (relationship decay kills pairs/stat-arb), (5) seasonal profit decay (predictable seasonal behavior shifts require seasonal signal variants).

#62-15 [T] THE TRADING SIGNALS DICTIONARY: a large database with one entry per <signal, input instruments, parameters, prediction horizon, time period> tuple over years of data — statistics capturing predictive ability (signal-price correlation, consistency/variance of predictive power over days). Uses: detect regime change by comparing live signal performance vs historical expectations; query which OTHER signals would have worked; test same signal with different parameters. The institutional memory that makes adaptation possible.

#62-16 [T] Signal optimization system: automated generation of huge signal/parameter permutations (grid search → linear/stochastic/convex/genetic optimization), evaluation pipeline, summary statistics — bridging the gap between researcher intuition and what is actually optimal, surfacing combinations no human would propose. Components: permutation generator, signal evaluator, predictive-ability metrics, performance summaries, visualization.

#62-17 [T] Diversity doctrine: the only defense against assumption breakdown is (a) ability to DETECT that assumptions no longer hold, and (b) a DIVERSE set of signals/strategies with non-overlapping underlying assumptions — otherwise a single regime shift can shut down the whole algo business permanently.

## 10 takeaways
1. Every strategy is built on assumptions; when they break, profit dies — detection + diversity is the only systemic defense.
2. The volatility-adjusted triple scaling (smoothing factor ↑, entry threshold ↑, profit-taking threshold ↓ in high vol) is a complete adaptive-trading pattern in one scalar.
3. Event-driven backtesting with a simulated clock eliminates look-ahead bias and makes latency logic testable — the MarketSimulator's fill/latency assumptions are where honesty lives.
4. Signals decay from discovery, parameter staleness, information leak, broken relationships, and seasonality — plan for decay at design time, not after P&L fades.
5. A trading signals dictionary (signal × params × horizon × time statistics) is the institutional memory enabling regime-change detection and adaptation.
6. Zero-sum truth: your edge must come from information, analytics, or technology — someone is on the other side of every fill.
7. Regulatory risk is a first-class risk: spoofing/quote-stuffing patterns are easy to implement accidentally and fatal to the business.
8. Architecture follows strategy: HFT needs C++/trees/O(log N) books; multi-day strategies tolerate Python; user count forces sequential-validation performance.
9. Positions = signal.diff() discipline (no consecutive same-side orders) and pickle-cache data pipelines are the small patterns that make research reproducible.
10. The book's codebase (signal → strategy → order manager → gateway → simulator, all deques) is a minimal viable reference architecture for a retail algo system.

## Duplicates / cross-refs
- Ch7-9 system architecture parallels ghosh_low_latency_cpp (BOOK 63, same co-author Sourav Ghosh) — that book is the C++/low-latency sequel.
- Signal-dictionary concept maps directly to exp313's CHECKPOINT/ledger discipline (staged results + resume-safe design).
- VaR/risk material parallels Springer energy book (BOOK 59) and Bacon (BOOK 35).

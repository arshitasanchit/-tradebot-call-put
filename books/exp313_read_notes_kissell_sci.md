# exp313 READ notes — kissell_science_algotrading ("The Science of Algorithmic Trading and Portfolio Management", Robert Kissell, Elsevier 2014, 473p)

Status: READ COMPLETE (22,134-line fulltext, all 13 chapters + references + index, 2026-12 sessions)

## Book structure
Ch1-2 algo trading environment + market microstructure (venues, pricing models, order priority, HFT classes, intraday/event profiles, flash crash). Ch3 TCA measurement (10 cost components, IS/expanded-IS, benchmarks incl. PWP/RPM, z-score, non-parametric algo comparison). Ch4 market impact models (temporary vs permanent, decay, 10 properties, AC bottom-up vs I-Star top-down). Ch5 parameter estimation (scientific method, S&P1500 2010 calibration, I*=708*Size^0.55*sigma^0.71). Ch6 volatility (log returns, EWMA/GARCH/HMA-VIX, covariance degrees-of-freedom problem, 4 factor model types). Ch7 forecasting (3 strategy representations, 1/3 factor, MDV/ARMA volume, covariance forecast, ETF). Ch8 decision framework (benchmarks, 5 closed-form trading goals, Kt adaptation, Target/AIM/PIM). Ch9 portfolio algorithms (constraints, QP/exponential approximations, developer's dilemma, yk/zk, block decomposition). Ch10 portfolio construction (cost-adjusted frontier, lambda=Sharpe, best execution frontier, multi-period unification). Ch11 quant PM (vendor critique, pre-trade of pre-trades, MI factor scores, alpha capture). Ch12 cost index + multi-asset (normalization, real-time imbalance index, MI simulation, beta allocation, multi-asset I-Star params). Ch13 HFT black box (Hanif: stat arb/cointegration, triangular arb, scalping, market-neutral, index arb, merger arb, back-test evaluation). Then references + index.

## Key content (TORCH) — full #46-1..#46-230 + #46-T1..T10 in exp313_scratch_kissell_sci.md

## TORCH entries (from scratch file)

#46-1 Algorithmic trading = automated execution of orders to minimize cost/risk; investors shift from trade execution as commodity to alpha-capture discipline.
#46-2 Investment cycle phases: idea -> stock selection -> portfolio construction -> implementation -> attribution; TCA enters every phase.
#46-3 Market structure changed: 2 exclusive exchanges (NYSE/NASDAQ) -> 10-12+ displayed venues + dark/grey pools; fragmentation is the base condition of all modern execution.
#46-4 Reg NMS order protection rule = displayed quotes must be respected; NBBO is the reference but not the full liquidity picture.
#46-5 HFT classes: auto market making (AMM), opportunistic AMM, quantitative/stat-arb trading, rebate-liquidity trading; each has distinct market-impact signature.
#46-6 Venue classification: displayed markets (lit), dark pools (no pre-trade transparency, post-trade reporting), grey pools (internalized/hidden); dark pool controversy = information leakage of intentions.
#46-7 Pricing models: maker-taker (liquidity provider paid, taker pays — most common), taker-maker/inverted (taker paid), commission-based (no rebates).
#46-8 Order priority: price-time vs price-size; venue choice depends on which queue discipline your algo exploits.
#46-9 Order types: market, marketable limit, limit; passive limit orders earn spread+rebate but bear adverse selection & non-fill risk.
#46-10 NYSE DMM (designated market maker) has affirmative obligations; SLPs (supplemental liquidity providers) are voluntary high-volume quoters — post-2006 new NYSE model.
#46-11 Direct market access (DMA): buy-side controls its own orders; advantage = speed/control, disadvantage = self-managed cost/risk with no broker oversight.
#46-12 Trading floor roles: cash trading desk, program trading desk, electronic trading desk, research function, sales function; buy-side quant managers increasingly bypass sales entirely.
#46-13 Algorithm families: single-stock (arrival price, TWAP, VWAP, POV, liquidity-seeking, dark pool, market-on-close) vs basket/portfolio algos; aggressive/passive/normal naming varies by broker ("catchy names" problem).
#46-14 Macro-level execution decision rules: select implementation benchmark (arrival/historical/future), select optimal strategy, specify adaptation tactic.
#46-15 Micro-level decisions: limit-order models (passive fill probability), smart order router (SOR) logic across venues.
#46-16 Empirical volume evidence: large cap ~11x small cap share volume, ~30x dollar turnover (2012 data); market share statistics track the electronic shift.
#46-17 Intraday U-shaped volume profile shifted to J-shape with algorithms (heavier open, lighter midday); vol profile similar shape.
#46-18 Coefficient of variation of intraday volume = intraday trading stability metric; special event days distort all profiles.
#46-19 Special event day volume multiples of normal day: index change small-cap close 110.7%, earnings ~189%, FOMC/quarter-end/triple-witching each have own profile (table 2.x).
#46-20 Flash crash 6-May-2010: SPX intraday -9.7%, close-to-close only -3.2%; large-cap high-low -10.7% = 6.1 sigma = 1-in-7.5M-year event; sample stocks high-low -35.3% = -22.6 sigma.
#46-21 Flash crash volume: SPY traded 3.3x normal; DJIA crash recoveries differ by regime: 1yr after 1929 -30%, after 1987 -20%, after flash crash +15%.
#46-22 Microstructure literature cost estimates (tables 2.2-2.5): Perold Value Line 17.5%/yr, Loeb blocks 1.1-25.4%, liquidity demanders +5.78%/suppliers -21.31%/yr (i.e., suppliers earn via providing).
#46-23 Full flash-crash analysis shows: crash = liquidity evaporation + fragmented venue interaction, not single cause; recovery patterns are regime-dependent.
#46-24 Ten unbundled transaction cost components: commissions, fees, taxes, rebates, spreads, delay, price appreciation, market impact, timing risk, opportunity cost.
#46-25 Cost taxonomy: fixed (commissions/fees/taxes) vs variable (spread/impact/opportunity); visible vs hidden; trading-related vs investment-related.
#46-26 Convention trap: Cost positive = underperformance vs benchmark; PnL negative = underperformance — opposite signs, never mix in one report.
#46-27 Implementation shortfall (Perold): IS = paper return - actual return; decomposition = execution cost + opportunity cost + fees.
#46-28 Wagner expanded IS: delay + trading + opportunity + fees; worked example $3,080 total on the trade — delay is its own line item, not just "bad fills".
#46-29 Arrival cost = Side * (P_avg - P_0)/P_0 * 10^4 bp; the canonical pre/post comparison.
#46-30 Benchmark menu: current open, previous close, next-day open, next-day close, interval VWAP, full-day VWAP, VWAP-to-EOD, PWP (VWAP of first Shares/POV shares), arrival.
#46-31 PWP benchmark = participation-weighted price; RPM (relative performance measure, revised) ~50% = fair execution, 0-20 poor, 80-100 excellent.
#46-32 Index-adjusted cost: subtract beta_hat * IndexCost to separate market drift from true execution cost.
#46-33 Z-score evaluation: Z = (PreTradeEstimate - Actual)/TimingRisk must be ~N(0,1); test by size bucket and strategy — else the cost model is biased.
#46-34 Market-cost-adjusted z-score divides by adjusted tracking error to account for market movement during execution.
#46-35 Non-parametric algo comparison: paired tests (Sign, Wilcoxon signed-rank) for static algos (VWAP/POV); independent tests (Mann-Whitney U, Median/chi-square, KS goodness-of-fit crit 0.04301) for dynamic IS algos.
#46-36 NEVER split one order across adaptive algorithms — they compete for the same liquidity and miscalculate imbalance; n>100 samples required.
#46-37 Simpson's paradox risk on unbalanced datasets: aggregate conclusion can reverse within subgroups — balance your buckets.
#46-38 Experimental design 5 concerns: sample size, data ties, proper categorization, proper statistical tests, balanced data sets.
#46-39 Cost of trading (broker) != cost of trading (manager): same order, different benchmarks/purposes — always state benchmark explicitly.
#46-40 Market impact = "Heisenberg uncertainty principle of finance": can only observe price trajectory WITH the order or WITHOUT — never both; pure impact is unobservable.
#46-41 Temporary impact (liquidity consumption, decays) vs permanent impact (information, persists); price reverts to new fair value, e.g., $30.25 -> $30.05 example.
#46-42 Exponential decay of temporary impact: d(t)=e^(-gamma*t); cumulative price Pk = P0 + sum_j f(xj)*e^(-gamma(k-j)).
#46-43 Fast vs slow decay worked example: identical orders, trade prices 30.25/30.30/30.35 (avg 30.30) vs 30.25/30.38/30.46 (avg 30.37) — decay speed changes realized cost.
#46-44 Temporary impact disguised as permanent when decay too slow — use next-day open/close to separate the two.
#46-45 Ten essential impact properties P1-P10: proportional to size, proportional to volatility (price-elasticity proxy), strategy-dependent (trader's dilemma), market-conditions-dependent, temporary+permanent mix, inversely proportional to mktcap, proportional to spreads, trading-stability related, idiosyncratic risk correlates estimation error, spreads proxy instability.
#46-46 AC (Almgren-Chriss) bottom-up path-dependent model: random walk + f(x)=side*a1*x^a2 (permanent), g(x)=side*b1*x^b2 (temporary), decay e^(-gamma*t); 5 params.
#46-47 Counterintuitive AC finding: a2<0 implies arbitrage — impact must grow with size on net or prices are exploitable.
#46-48 I-Star (Kissell-Malamut 1998) top-down cost-allocation model, inspired by utility cost-of-service studies: I* = a1*(Q/ADV)^a2 * sigma^a3.
#46-49 I-Star MI = b1*I*POV^a4 + (1-b1)*I: temporary = b1-weighted fraction scaled by POV rate; permanent = remainder. POV allocation of temporary impact is the core trick.
#46-50 Timing risk TR = sigma*sqrt(1/250 * 1/3 * Size * (1-POV)/POV)*10^4; temporary impact allocated by trade proportion Q/(Q+V) = POV.
#46-51 a4 sensitivity: 1 = linear in POV, 1/2 = sqrt (fast rise at low POV), 2 = squared; the shape parameter decides front-loading behavior.
#46-52 Criticism answered: fixing a2=1/2 a priori is wrong — parameters should be ESTIMATED, not assumed.
#46-53 Sensitivity vs shape: a1*sigma^a3 is stock-specific sensitivity, (Q/ADV)^a2 is universal shape; both models (AC, I-Star) converge to same trajectory (Malamut simulation).
#46-54 Underlying data: order data, customer data, Lee-Ready/modified tick rule (uptic=buy) to infer side, pre-trade-of-pre-trades consensus.
#46-55 Imbalance biases: misidentification, survivorship, small-order skew, incomplete data, overfitting.
#46-56 Two-step estimation: b1 = alpha1/(alpha0+alpha1) from POV-bucket regression, then MI' = MI/(b1*POV+(1-b1)) = I*, log-transform ln(MI')=ln(a1)+a2*ln(Size)+a3*ln(sigma), OLS, bias-correct a1 = exp(alpha1 + 0.5*SE^2).
#46-57 Guesstimate fallback when data poor: b1 in [0.80,1.00] iterate, a4 in [0,2].
#46-58 Nonlinear LS pitfall: composite k1=b1*a1 is unidentifiable in the full model — estimate structure separately.
#46-59 Verify model 4 ways: scatter plot, regression slope=1/intercept=0, z-score N(0,1), error regression on mktcap/spread/beta/TE.
#46-60 Impact estimation is impossible to perfect; the goal is a stable, verifiable, strategy-consistent approximation.
#46-61 Scientific method 6 steps: question, research, hypothesis, test, analyze, communicate; applied to cost models exactly as to alpha signals.
#46-62 Data: S&P1500, Jan-Mar 2010, 292,500 tic points; filters Volume<=3*ADV, |dlnP|<=4*sigma*sqrt(250).
#46-63 R^2 single-factor: LC — size 0.44 strongest, vol 0.40, POV 0.36, price 0.24 (negative); SC — vol 0.71 strongest, size 0.40, POV 0.39, price 0.12.
#46-64 lnMktCap R^2=0.70 (negative), spreads R^2=0.13 (positive): size+volatility dominate cost; spreads matter least once impact modeled.
#46-65 Factor correlation kept -0.05/+0.08 via sampling design — orthogonal buckets beat naive regression on collinear factors.
#46-66 Bucket definitions: size 0.5-30%, vol 10-80%, POV 1-65%, min 25 observations per bucket.
#46-67 Feasible parameter ranges: 100<=a1<=1000, 0.1<=a2,a3,a4<=1, 0.70<=b1<=1 — outside these the model is overfit or data is broken.
#46-68 Sensitivity analysis: hold one parameter fixed, scan others — parameter stability = model robustness.
#46-69 RESULT (S&P1500 2010): I*=708*Size^0.55*sigma^0.71, MI = 0.98*I*POV^0.50 + (1-0.98)*I, non-linear R^2=0.42.
#46-70 By category: LC a2=0.70, SC a2=0.47; buys and sells statistically similar once vol/strategy held constant.
#46-71 Sell costs are higher in PRACTICE not in MODEL: cancel asymmetry, urgency, deteriorating fundamentals — conditions differ, not the sensitivity.
#46-72 LC cheaper than SC due to volatility + analyst coverage (less information asymmetry per trade).
#46-73 Example cost curve (10% ADV, sigma=25%): VWAP 23.2bp, POV20% 30.9bp, POV5% 17.2bp — strategy choice moves cost 14bp.
#46-74 Error analysis: model overestimates cost >15% ADV — survivorship + opportunistic (cancel-and-wait) trading.
#46-75 Z-scores within +/-0.25 sigma = model well calibrated across all buckets.
#46-76 Error^2 regression for stock-specific adjustment: -99.65*lnMktCap, -158.3*lnPrice, +5.72*spread, +267*beta, +131.7*TE.
#46-77 Use LOG returns: symmetric and additive; pct-return asymmetry absurdity 100->80->100 = -20%/+25%.
#46-78 Volatility definitions menu: historical/realized, implied (Black-Scholes inversion), covariance, correlation, dispersion (cross-sectional std, inverse to correlation), VaR, beta.
#46-79 Market observations 2000-2012: LC avg vol 36%, SC 54%; LC correlation 32% > SC 23%; dispersion LC 36%, SC 58%.
#46-80 Volatility clustering motivates ARCH/GARCH/EWMA; HMA (historical moving average) adapts too slowly around events.
#46-81 EWMA lambda=0.88 (both indexes); GARCH(1,1): beta=0.84/0.82, alpha~0.15 — persistence dominates.
#46-82 HMA-VIX model: sigma_hat = sigma_{t-1} * (VIX/sigma_SPX_{t-1})^AdjFactor — extends index implied vol to ALL stocks in real time.
#46-83 VIX trades at 1.31 premium to SPX realized vol; HMA-VIX reacts BEFORE events hit individual prices.
#46-84 Performance: RMSE best = HMA-VIX (SP500); RMZSE best = GARCH; fewest outliers: GARCH 4, HMA-VIX+EWMA 5, HMA 11. No single winner — pick per use.
#46-85 MLE estimation: minimize sum[ln sigma_hat^2 + y^2/sigma_hat^2] — proper likelihood, not ad-hoc squared-error.
#46-86 FALSE relationships in historical covariance: two stocks in same trend can measure rho=-0.71 (errors on opposite sides of trend); opposite trends can measure +0.90.
#46-87 Degrees of freedom math: n stocks need n(n-1)/2 unique covariances; 20 obs/param means 500 stocks need 5,010 days ~ 20 years — impossible.
#46-88 Factor model fix: r = alpha + F*beta + e; C = beta'cov(F)beta + Lambda (systematic + idiosyncratic).
#46-89 Seven regression properties required: E[e]=0, Var[e]=sigma_e^2, factor variances, E[e*f]=0, factors independent, no serial correlation, errors cross-sectionally uncorrelated. Correlated residuals = MISSING FACTOR.
#46-90 Factor independence via sequential orthogonalization: regress G on F, take residual G_hat; H on F+G_hat; use residuals as new factors.
#46-91 Four model types: index (single=CAPM; multi with sector+industry after orthogonalization), macro (Ross-Roll-Chen 4: unanticipated inflation, unanticipated industrial production, bond-grade yield spread, term slope), cross-sectional/fundamental (Fama-French mkt/size/book-to-market; loadings known, factors OLS-estimated cross-sectionally), statistical/PCA (both estimated from data).
#46-92 PCA: C = V*D*V'; keep top-k eigenvalues explaining target variance; Lambda = diag(C - beta'beta).
#46-93 Factor count rules: pre-specified variance %, breakpoint in eigenvalue scree, or lambda > 1/n.
#46-94 Three strategy representations: POV=X/(X+Vt) [intuitive], alpha=X/Vt [fast optimization], trade schedule xk [front/back-loading]; POV = alpha/(1+alpha); volume-time t*=Vt/ADV.
#46-95 Timing risk has 3 components: price volatility, volume variance, parameter estimation error — default models only price vol; MC simulation for full TR.
#46-96 Reformulated MI per strategy incl. schedule: MI(xk) = sum b1*I*(xk^2/(X*vk)) + (1-b1)*I; TR(xk) = sqrt(sum rk' C rk).
#46-97 The 1/3 factor derivation: continuous constant-rate limit of sum(1-(j-1)/n)^2 -> 1/3 — why TR formula contains one-third.
#46-98 TR(alpha) = sigma*sqrt(1/250 * 1/3 * (X/ADV) * (1/alpha))*10^4 — passive (low alpha) = high risk, hence trader's dilemma.
#46-99 POV vs trade-rate parameterization nearly identical (non-R^2 0.41); trade schedule variant: a2=0.48, a3=0.45, a4=1, b1=0.90, R^2=0.38.
#46-100 Basket MI is additive in $ units; portfolio TR is NOT additive (covariance), only sqrt of sum.
#46-101 Daily volume model: V_hat(t) = V_bar(n)*DOW(t) + beta*e(t-1) — ARMA with day-of-week + autoregressive error.
#46-102 MDV beats ADV: positive volume skew inflates ADV — ADV > actual 65% of days -> cost forecasts biased high. Use median.
#46-103 Optimal lookback = 10 days (LC min error 5-10d, SC ~10d).
#46-104 DOW effects: Monday lowest; LC Friday decreases, SC Friday increases (weekend risk aversion); exclude month-end from DOW calc (3 of 7 month-ends fall on Friday = false Friday effect).
#46-105 ARMA beta (persistence of high-volume days, multi-day order effects): LC 0.452, SC 0.284.
#46-106 Final volume models: V_hat(t) = MDV(10)*DOW(t) + 0.450*e(t-1) LC, 0.283 SC; ARMA cuts forecast error 17% LC / 21% SC vs ADV30.
#46-107 Monthly volume model dV(t)=b0+b1*dV(t-1)+b2*dV(t-12)+b3*dSigma+b4*dSPX: LC R^2=0.79, SC R^2=0.39.
#46-108 Monthly findings: volume trend-reverts (b1<0), positive seasonal (Dec/Aug lowest, Oct/Jan highest), volume proportional to volatility (b3>0), SPX relation SC positive (sentiment) but LC turned negative post-crisis.
#46-109 Covariance forecasting: combine risk-model correlation with HMA-VIX forecasted vols: C_tilde = (1/n)*P*D_hat*D^-1*C*D^-1*D_hat*P (convert to ($/share)^2, scale to period).
#46-110 Side-adjusted covariance c'_ij = side(i)*side(j)*c_ij for one-sided optimization — buys and sells hedge, signs matter.
#46-111 Efficient trading frontier = Min Cost + lambda*Risk over all lambda>0; a strategy NOT on the ETF is dominated/irrational.
#46-112 With adverse alpha (price drifts against you), cost curve has INTERIOR minimum X1 — trading too passively ALSO increases cost via alpha decay. Naive "trade slow to save cost" fails.
#46-113 Single-stock and portfolio objective functions given explicitly; lambda conventions vary wildly across brokers (variance vs std dev, 0-1 vs 1-3 vs 1-10 mappings) — no cross-broker comparability.
#46-114 Benchmark selection by objective: arrival (fundamental/quantimental), historical prev-close (quant optimizers — overnight gap = sunk cost/saving), future close (indexers — benchmark includes own permanent impact, so cost looks better by construction).
#46-115 ETF cost curves stacked: prev-close highest, arrival middle, future-close lowest — choose future-close benchmark if given the choice.
#46-116 Five trading goals with closed-form solutions: (1) Min MI+alpha: alpha* = sqrt(X*mu/(b1*I*ADV)) — interior min when adverse alpha.
#46-117 Goal 2 Min cost s.t. TR=R*: alpha* = X*sigma^2*P0^2/(3*250*ADV*R*^2).
#46-118 Goal 3 Min TR s.t. cost=C*: alpha* = (C* - (1-b1)*I)/(b1*I).
#46-119 Goal 4 Min cost+lambda*risk: alpha* = [b1*I/(lambda*sigma*P*sqrt(1/3*1/250*X/ADV))]^(2/3).
#46-120 Goal 5 Price improvement Max P(cost<=C*): alpha* = (C*-K)/(3*b1*I); probability curve peaks at tangent point A5 (62.1% for $0.30 target), decreases SLOWER on passive side -> trade passively-biased when trying to beat a price.
#46-121 Kt = unavoidable cost at time t = theta*(Pt-P0)*Side + (1-theta)*(Pt-P0)*Side + (1-theta)*(1-b1)*I [realized + momentum + permanent].
#46-122 Projected cost = Kt + (1-theta)*b1*I*alphat; adaptation = re-solve target with Kt.
#46-123 TARGET tactic: Min (E0-Et)^2, alphat = (C*-Kt)/((1-theta)*b1*I) — tracks target cost.
#46-124 AIM tactic: Max Sharpe of trade = Max (E0-Et)/TR, alphat = (C*-Kt)/(3*(1-theta)*b1*I) — EXACTLY 1/3 of target rate: lower expected cost, fatter bad tail.
#46-125 PIM tactic (mirror): Min (Et-E0)/TR, alphat = (Kt-C*)/(3*(1-theta)*b1*I) — SPEEDS UP in adverse moves; higher mean cost but protects the bad tail. Origin: Tom Kane's CRRA.
#46-126 Modified tactics (ignore the past, reset to plan) are criticized as inconsistent with any stated goal.
#46-127 Re-optimization gating: Z = (E0-Et)/(Et*TR); revise only when |Z|>1 (or >1/2 conservative) — never re-optimize for the sake of it.
#46-128 Z-score gating also disguises intentions: at $30.00 rate, traders could be targeting 15/20/25% — observers cannot reverse-engineer the goal.
#46-129 Hyper-aggressive "get-me-done" sweeping except final 100 shares to avoid NBBO signal leakage.
#46-130 DARK POOL FALLACY: impact is caused by the imbalance side, not the venue — dark fills on the imbalance side don't avoid impact at all.
#46-131 Real cost of an algo = trajectory through MI-TR space; "VWAP beat" is meaningless without the strategy context.
#46-132 Trader's dilemma generalizes to baskets: trade schedule x (m x n) + residual r (m x n), rij = sum_{k>=j} xik.
#46-133 Basket cost math: C scaled to ($/share)^2 side-adjusted; MI$_j(xk) = sum b1*I_i * x^2_it/(Xi*vit) + (1-b1)*I_i; TR = sqrt(sum rk' C rk); PA side-adjusted.
#46-134 Ten portfolio constraints: completion, no short sales, shrinking portfolio, residual/schedule definitions, trade-rate bounds, trade-size bounds, residual bounds, self-financing (cash from executed shares), risk-management (cash from unexecuted shares — weak: ignores beta mismatch).
#46-135 Permanent impact omitted from basket objective (strategy-invariant) but added back to estimates.
#46-136 Problem size: m*n decision variables — 500 stocks x 26 periods = 13,000 vars; full NLP takes 55 min.
#46-137 Approximation 1 QP: variance instead of stddev, lambda' = variance aversion, Min 1/2 r'Qr — 98% accurate, 4.4 min for 500 stocks.
#46-138 Approximation 2 trade-schedule exponential: xij = Xi*e^(-j*thetai)/sum(e^(-k*thetai)) — 1 param/stock, 93% accurate, 14 sec.
#46-139 Approximation 3 residual-schedule exponential: rij = Xi*e^(-j*omega_i) — 91% accurate, 10 sec.
#46-140 Approximation 4 trading-rate parameter with residual approx rij = Xi*e^(-j*gamma_i), gamma = 2.74*T^-1.22 + 0.01 — 84% accurate, 5 sec, adapts to real-time volume (least accurate).
#46-141 Developer's dilemma = inverse time-accuracy tradeoff: accuracy costs compute time in exactly the wrong direction for intraday re-optimization.
#46-142 Portfolio AIM = Max (Et-E0)/(Et*TR); PIM = Max (E0-Et)/(Et*TR); re-optimize only on |Z|>threshold OR uncovered intentions.
#46-143 Hedged-position illustration: buys $150K / sells $100K net-risk -> accelerate buys until hedge completes, then uniform pace.
#46-144 Single-stock deviation tactics from residual risk curve convexity: minimum-risk quantity yk = (1/sigma_k^2)*sum_j rj*sigma_ij (interior min of risk curve).
#46-145 Maximum trading opportunity zk = 2*yk (symmetric quadratic roots 0 and -(1/sigma^2)*sum rj*sigma_ij); risk unchanged after trading zk.
#46-146 Execution rule: accelerate up to zk in favorable liquidity, decelerate to yk in illiquidity — deviation bounds are derived, not guessed.
#46-147 Program-block decomposition (min-max): block subset = shares whose execution can never increase risk (e.g., $50K net imbalance of perfectly correlated $150K buy/$100K sell).
#46-148 Program subset = hedged pairs that must trade together; a one-sided dark fill INCREASES residual risk.
#46-149 "Free block order" S1 = max shares enterable into dark pool with worst-case residual risk <= initial risk.
#46-150 Optimizer constraint reasons: fund mandates, max names, future views, risk mgmt (type-II false-positive protection -> position caps), transaction cost mgmt (liquidation cost > acquisition cost — managers buy favorable, sell stressed; cap positions ~10% ADV).
#46-151 Cost drag evidence: Loeb 1-2% LC / 17-25% SC small caps; Wagner-Edwards ~3% adverse; Chan-Lakonishok >1.5% hidden; Kissell-Malamut: inefficient execution adds 10-25bp TE for indexers, 50bp for active.
#46-152 Investing-trading misalignment: value manager + VWAP execution = alpha gone before completion, TE even when "beating VWAP". Best execution = consistency of trading goal with investment objective.
#46-153 Optimal portfolio on EIF x optimal trade on ETF != aligned utility unless goals consistent — Treynor 1981 underperformance result.
#46-154 Transaction-cost optimization waves: 1st = spread proxy (wrong — ignores order size); 2nd = static size-based MI (wrong — ignores trade list composition and strategy); 3rd = MI(size, list composition, strategy) — Engle-Ferstenberg, Kissell-Malamut.
#46-155 Same 500k-share RLK order has 3 different costs depending on list: alone (2 risk sources, aggressive, expensive), +100 buys (diversified idio, moderate), +100 buys/+100 sells (two-sided, passive, cheapest) — impact depends on BASKET composition.
#46-156 Multiple cost-adjusted frontiers exist; only ONE efficient trading frontier and ONE optimal trading strategy per portfolio.
#46-157 The Sharpe ratio determines appropriate risk aversion: lambda ~= S = dCost/dRisk = dReturn/dRisk at the optimal portfolio — trader sets lambda = portfolio Sharpe for consistency.
#46-158 Indifference-curve method: passive VWAP strategy y and very aggressive strategy z can have IDENTICAL investor utility (both inefficient!); strategy x = single best execution.
#46-159 Cost-adjusted frontier = highest envelope of cost-adjusted portfolios across ETFs of every EIF portfolio; VWAP frontier lies BELOW it.
#46-160 Best execution frontier: ex-ante SUBOPTIMAL Markowitz portfolio with better trading stats (liquidity, vol sensitivity) can beat the optimal portfolio after costs — quest for BEF = "next generation of portfolio research" (Wagner: maximize the investment idea).
#46-161 Multi-period formulation: trading horizon (acquisition) + holding period; only decision variable is xij; S = sum x links PM and trader.
#46-162 Full objective: Max sum(Si*Pit - Si*Pi0 - sum xij*MI(xij)) - lambda*(sum rj'C'rj + (t-n)*S'C'S); risk sub-additive: adjusted risk = sqrt(PR^2 + SR^2).
#46-163 Key implications: single lambda shared PM/trader; trader's dilemma independent of any benchmark; multi-period required; PM and trader decisions NOT separable.
#46-164 MI dominates ex-post performance far more than TR: 300bp day of timing risk added only 22.4bp to annual portfolio risk; 200bp impact cut return 2.0% directly.
#46-165 Even perfect VWAP cannot achieve expected portfolio return — permanent impact is unavoidable; a VWAP strategy sets lambda=0 and mathematically cannot maximize utility.
#46-166 Forward-looking portfolio construction: start from CURRENT holdings, trade efficiently forward, let end portfolio emerge — current process (target first, then execute) is backwards.
#46-167 TCA as stock-selection alpha source: quantitative overlays (cost filter on universe), MI factor scores, cost curves, alpha capture, investment capacity, portfolio optimization, back-testing, liquidation cost, sensitivity analysis.
#46-168 Vendor model critique: black boxes, no functional form, calc on vendor server (information leakage / reverse engineering), vendor's market views imposed, no what-if, no proprietary alpha.
#46-169 Ask a broker to write their MI formula, inputs, parameters — then try to replicate results; refusal is itself data.
#46-170 Pre-trade of pre-trades: solicit cost estimates from brokers/vendors, calibrate your OWN I-Star form to those estimates — transparent, local, no leakage.
#46-171 Worked calibration: ln(MIbp) = 6.66 + 0.57*lnSize + 0.78*lnSigma + 0.52*lnPOV, R^2=0.93, F=513 -> MIbp = 793*Size^0.57*sigma^0.78*POV^0.52 (simplified I-Star).
#46-172 Negative cost estimate from a broker = time to find a different broker.
#46-173 Broker models can be client-base biased: indexer-broker vs momentum-broker calibrations differ out-of-sample; aggregate of 3 brokers ~= own calibrated model (26.3 vs 24.5bp avg on example).
#46-174 What-if power: sigma 20%->40% moves cost 26.3->45.2bp with own model — impossible without leaking views to vendor.
#46-175 Stress-liquidation formula: normal MI = a1*Size^a2*sigma^a3*(Size/(1+Size))^a4; stressed (vol x2, liquidity /2): MI_stressed; CostPremium = 2^a3 * 2^a4.
#46-176 Worked premium: 2^0.69 * 2^0.55 = 2.36 — $100M 100-stock SC portfolio: acquisition 106bp -> liquidation 215bp stressed; round trip ~321bp vs naive 200-220 plan = alpha destroyed.
#46-177 %ADV cost dispersion at fixed size: LC 10% ADV ranges 3-48bp (avg 20), SC 6-160bp (avg 37) — a fixed 10% ADV cap is arbitrary; reverse-engineer the size from a cost budget instead (solve MI=20bp for size; LC sizes 4-76% ADV).
#46-178 MI Factor Score: K(Shares) = a1*(1/ADV)^a2*sigma^a3 (factor out Shares^a2 from I*); K($)=a1*(1/Price)*(1/ADV)^a2*sigma^a3; rank stocks 1:1 with cost, no numeric solver.
#46-179 MI factor score reality: SP500 avg K=0.001 vs R2000 K=0.42 (420x); SC tail of last 100 stocks extremely sensitive — exclude or size down unless alpha covers it.
#46-180 Alpha capture program: manager's answer to cost curve — Max profit = alpha - alpha-cost - MI; alpha cost (linear drift) = 1/2*mu/d*Shares/ADV*(1/alpha).
#46-181 Alpha capture example: 3%/3d stock, 10% ADV — ultra-aggressive nets 168bp, full-passive nets 127bp, but optimal t=0.45 days nets 223bp (MI 54 + alpha 23 = 77bp total); convex total cost curve, interior minimum again.
#46-182 Investment capacity: solve MI=alpha for max size (91% ADV before loss); optimal size = until net profit < next-best idea (15% ADV nets 201bp vs 200bp alternative).
#46-183 Alpha capture curves table: max profit by size x alpha forecast; e.g., 1%/3d alpha dies above 25% ADV (net +2bp), 30% ADV loses 10bp.
#46-184 Short-horizon in-out trades must include LIQUIDATION cost; same-conditions shortcut = double the buy cost.
#46-185 Cost index = trading-cost time series at actual market conditions + point-in-time impact parameters; purposes: attribution, slippage/TE explanation, algorithm critique, back-testing, real-time broker accountability.
#46-186 Cost bases: %ADV (comparable), dollar value (price-level dependent), shares (single stock); strategy must be held constant (VWAP vs POV20 differ hugely).
#46-187 I-Star index (no strategy) vs optimized cost index (MI + lambda*TR): former overstates (instantaneous), latter overstates (adds risk term); both need NORMALIZATION: Cost(t) = I*(t)/I*(Jan2012), base=100.
#46-188 Backwards propagation: TradeCost(t-k; Size, POV) = CurrentCost(t) * NormIndex(t-k)/NormIndex(t) — recreate historical costs for any size/strategy from today's model + normalized index.
#46-189 1991-2012 US LC back-test index: gradual decline in 90s, Latam-crisis + tech-boom spike, low through 2003, spikes in 2008 crisis, flash crash, 2011 debt crisis — constant 20bp assumption is badly wrong across regimes.
#46-190 Real-time cost index: derived from AGGREGATED buy-sell imbalance (modified Lee-Ready on tick data), not from your order size: 5% ADV order + 30% ADV aggregate buyers = 35% ADV impact pricing.
#46-191 Real-time index use: intraday broker accountability ("vol is up" is not an excuse — compute what cost SHOULD be at these conditions), critique VWAP prints, detect order-imbalance persistence = temporary-impact-as-permanent mispricing signals.
#46-192 Index reconstitution (Russell): needs event-specific impact parameters, NOT normal-day parameters; overtraded reconstitution shows adds falling, deletes rising.
#46-193 Back-testing cost principle: use TODAY'S market structure on historical market conditions (1/8ths era spreads overstate costs; decimalization/algorithms/RegNMS changed the game) — don't kill a strategy with fossil costs.
#46-194 Quant crowding: "all quants find the same opportunities at the same time" — your 5% ADV order + everyone's = 50-75% ADV pressure; back-tests must model aggregate flow, not solo orders.
#46-195 MI simulation exercise (self-test): simulate known impact process (P_t = P_{t-1} + MI(t)*Side(t) - 0.95*MI(t-1)*Side(t-1) + beta*Rm + xi), then try to recover the true parameters from customer order data; single stock: recovered NEGATIVE relation (cost-size slope -668, R^2=0.13!) — stock-specific impact estimation is nearly impossible from one stock; 100-500 stocks shows the pattern.
#46-196 95% immediate dissipation of temporary impact consistent with Ch5 findings.
#46-197 Multi-asset "investing in beta": exposure identical across stocks/ETF/futures — only implementation cost + fees differ; minimize cost of exposure, not instrument choice per se.
#46-198 Cost curves by vehicle: equities cheapest small (fastest growth), ETFs mid (shadow liquidity flattens curve), futures cheapest large (roll cost fixed but high intercept) — breakpoints e.g. $250M/$667M; and allocation across all three beats any single vehicle ($167M eq / $333M ETF / rest futures).
#46-199 ETF shadow liquidity: create/redeem mechanism = second liquidity source; analysts raise ETF volume estimate ~1.5x; ETF a1 must be HIGHER than stock model (a1_ETF = a1_stock*(w'sigma/sigma_p)^a3) to avoid arbitrage between stock-portfolio cost and ETF cost.
#46-200 ETFs carry less information content (macro vs company signal) -> lower permanent impact.
#46-201 Multi-asset I-Star parameters (1H2011): equities stable across markets (a2~0.38-0.65); $10M trade costs: LC 14.1bp, SC 65.1bp (4.6x), liquid ETF 3.0bp, illiquid ETF 10.0bp, futures 2.7bp, govt bond 1.9bp, corporate bond 88.2bp (6.3x LC!), commodity 6.8bp, FX 5.3bp.
#46-202 Cost variance across asset classes explained by: investment objective, trading liquidity (trade/shadow/mispricing/factor-exposure), competition (venues/dealers).
#46-203 Corporate bonds: pay FULL spread (dealer inventory model), cost insensitive to size, sensitive to dealer competition; FX and commodities similar full-spread structure.
#46-204 Frontier markets 4x+ US-LC costs (hyper order-flow sensitivity); emerging/LatAm 2.5x — information content drives permanent impact.
#46-205 Per-asset-class parameter estimation beats bounded shared parameters; equity params relatively universal, other instruments specific.
#46-206 HFT = enhanced turnover, smaller gains per trade, horizon orders of magnitude smaller; close-flat-daily rationale: 24h risk, transparent accounting, overnight carry (LIBOR+) avoidance.
#46-207 HFT contribution claim: liquidity added, costs reduced, information impounded faster; BUT during dislocations liquidity evaporates exactly when needed.
#46-208 Black box anatomy (Narang): alpha model + risk model + transaction cost model -> portfolio construction -> execution; data/research underneath. Transparency of structure, not of signal.
#46-209 HF data: one liquid day ~ 30 years of daily data (Dacorogna); irregular spacing breaks standard time-series tools; homogeneous series are post-processing artifacts.
#46-210 Data hygiene: define price precisely (bid-ask pair? trade print? mid?); trivial request errors poison everything downstream.
#46-211 Scientific method for HF research (Dacorogna): (1) stylized facts, (2) robust models from empirical analysis, (3) test models reproduce stylized facts.
#46-212 Deterministic arbitrage formalized: |payoff(St) - R(St)| > TransactionCost; fleeting — competition erodes it.
#46-213 Stat arb = mean-reverting/relative value generalization; fair-value assumptions can be relaxed — statistical regularities suffice.
#46-214 Pairs trading full pipeline: ADF unit root test (order q lags) -> Engle-Granger OLS cointegrating regression -> ECM/VECM for adjustment dynamics; position = cointegrating vector (1, -beta2, ..., -betaN).
#46-215 VECM interpretation: gamma = speed of adjustment; gamma1=-0.027 per 5-min = 2.7%/period => ~3h mean reversion; significant lagged GBM term => GBM LEADS GBL (lead-lag from ECM, not eyeballing).
#46-216 EUREX GBL/GBM worked example: both non-stationary, spread weakly stationary, VECM fitted general-to-specific from 5 lags.
#46-217 Triangular arbitrage: rate product gamma(t) = prod ri(t); gamma>1 = opportunity; worked JPY/GBP/USD example: GBP1,000,000 -> GBP1,107,497 (+7.75%) via quote inconsistency; realized profit requires ALL legs fill at decision prices (IS minimization is the real constraint).
#46-218 Liquidity trading/scalping: make the spread, maximize NUMBER of winners not size; volume scalping vs 1:1 R/R exit scalping; decimalization eroded margins -> architecture/data quality is the edge.
#46-219 Scalper needs: calibrated directional model (neural nets, time-series, sequential Monte Carlo), microstructure tools, robust risk management to cap losing streaks; adviser scalping = front-running, illegal (SEC).
#46-220 Market-neutral arbitrage: CAPM foundation E[Ri]=Rf+betai(E[RM]-Rf); pair selection via t-tests on alpha/beta differences: t_beta in +/-1 sigma band (statistically similar betas) AND |alpha difference| > TC AND t_alpha > 1.96; long higher alpha, short lower.
#46-221 Index/ETF arbitrage: Law of One Price; long replicating portfolio vs index when RP_TC < I_TC; basis trading = spot vs futures; Alexander 1999 cointegration-based EAFE beat via 8-country basket.
#46-222 Merger arbitrage: buy target, short acquirer, capture offer premium = payment for deal-completion risk; Verizon-MCI worked example: correct call 62.3% ROI vs wrong call 28.06% — prediction of completion is the whole game.
#46-223 Market-implied completion probability (Brown-Raymond): x = (1 - PF/Pm)/((PT/Pm) - (PF/Pm)) from tender and failure premiums — tradeable probability from price alone.
#46-224 Merger arb returns are deal-driven, not market-driven — uncorrelated to general market (relative value at execution).
#46-225 Back-testing doctrine: in-sample calibration vs out-of-sample validation; balance over-/under-fitting; three purposes = statistical validity, diagnostics, model ranking.
#46-226 Back-test P/L must isolate MARKET-RISK P/L (exclude fees, unrealized, dividends, yield) — accounting P/L poisons strategy evaluation.
#46-227 Forecast accuracy metrics: MAE, MAPE, RMSE, Theil-U (in [0,1], 0=perfect), CDC (correct directional change — the trading-critical one).
#46-228 Trading performance metrics: annualized return, Sharpe, max drawdown, gain/loss ratio, % winners, PoL (probability of loss), profits t-stat; financial performance > statistical fit (Dunis) — models should be selected on trading metrics.
#46-229 Reference base spans Perold 1988, Wagner 1975/1990/1993, Almgren-Chriss 2000, Engle-Ferstenberg 2006/07, Kyle 1985, Lee-Ready 1991, Fama-French 1992/93, Cont 2001, Dacorogna 2001, Narang 2009 — full lineage of execution research.
#46-230 Index confirms chapter map: 1-2 environment/microstructure, 3 TCA, 4 MI models, 5 parameters, 6 volatility, 7 forecasting, 8 decision framework, 9 portfolio algos, 10 construction, 11 quant PM, 12 cost index/multi-asset, 13 HFT.

## 10 Trade2 takeaways

#46-T1 I-Star impact model structure (I*=a1*Size^a2*sigma^a3; MI=b1*I*POV^a4+(1-b1)*I) is THE template for modeling our own execution cost if Trade2 ever scales order size — sensitivity (a1*sigma^a3) vs shape ((Q/ADV)^a2) separation is the reusable idea.
#46-T2 TR = sigma*sqrt(1/250*1/3*Size/alpha): the 1/3 constant-rate factor and the alpha in denominator formalize "passive = risky" — any Trade2 entry pacing logic should trade off MI vs this TR, not just minimize spread cost.
#46-T3 MDV(10) > ADV for volume normalization (ADV biased high 65% of days) — directly applicable to any of our volume-relative filters (rel-volume, volume-spike features): use median of last 10.
#46-T4 Z-score calibration test (PreTradeEst-Actual)/TR ~ N(0,1): we can adopt this pattern to validate ANY of our predictors — bucket-wise N(0,1) check = principled calibration gate, matches our bake-bar philosophy.
#46-T5 Cost-size-power-law + error regression on lnMktCap/lnPrice/beta/spread: if we ever add position-size awareness, cost should scale with size^~0.5 and error with fundamentals — never linear size.
#46-T6 Optimal execution has an INTERIOR minimum when alpha is adverse — "trade slower to save cost" is mathematically wrong under drift; same convexity logic applies to our entry batching/DCA-style logic.
#46-T7 Adaptation tactics Target/AIM/PIM are a clean decision framework: AIM trades at exactly 1/3 of target rate (lower mean cost, fatter tail), PIM is the tail-protecting mirror; re-optimize only when |Z|>1 — event-driven gating, not continuous tinkering, matches our no-overtrading rules.
#46-T8 Dark pool fallacy + real-time cost index from AGGREGATE imbalance: cost/impact depends on total market pressure, not your order or venue — for Trade2, features should include aggregate imbalance proxies, and fills should be evaluated vs a conditions-adjusted expected cost, not raw VWAP.
#46-T9 Back-testing with cost series built on TODAY'S structure over historical conditions + normalized index propagation (Cost(t-k)=Cost(t)*Norm(t-k)/Norm(t)) — a concrete method to add realistic, regime-aware cost estimates to our backtests instead of constant bp.
#46-T10 Back-test evaluation must use trading metrics (Sharpe, max DD, gain/loss ratio, CDC directional accuracy) on isolated risk P/L, and validate models out-of-sample — mirrors our own zero-miss/bake protocol; also the MI simulation exercise is a template: simulate known truth, try to recover it, and only trust estimators that pass.

## Relevance to bot
- Execution-side book (not alpha): value = cost/risk math, calibration discipline, back-test cost realism.
- MDV(10), z-score N(0,1) calibration, interior-minimum cost curves, Target/AIM/PIM gating, cost-index back-propagation = directly borrowable patterns.
- Portfolio/basket chapters (9-10) are ahead of Trade2's needs (single-instrument bot) but the residual-risk yk/zk and side-adjusted covariance ideas transfer to hedged option-leg execution.

Verdict: no bake candidate (reference/execution theory); 10 TORCH-worthy disciplines captured, esp. MDV>ADV and z-score calibration gates.

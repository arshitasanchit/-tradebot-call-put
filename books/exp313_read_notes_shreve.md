# BOOK 40 READ NOTES — Steven Shreve, "Stochastic Calculus for Finance II: Continuous-Time Models" (Springer 2004)
# 570 pages / 1,140 ===PAGE=== lines FULLY READ, zero miss. EXP313 Phase 2, book 40 of 50.
# 69 TORCH entries (#40-1..#40-69) in exp313_scratch_shreve.md.

## Book map
- Ch1-2: Measure-theoretic probability, Radon-Nikodym, conditioning, Independence Lemma
- Ch3: Brownian motion from scaled random walk, qv, reflection principle, GBM vol identification
- Ch4: Ito integral/isometry, Ito-Doeblin, product rule, Levy theorems, BSM PDE + formula, local time, stop-loss start-gain paradox
- Ch5: Girsanov, risk-neutral pricing, martingale representation, FTAP 1st/2nd, dividends, forward-futures spread
- Ch6: SDEs, Feynman-Kac, Hull-White/CIR, affine-yield ODEs, Euler method, Asian state augmentation
- Ch7: Exotics — up-and-out call (barrier blow-up), lookback, Asian via Vecer change of numeraire
- Ch8: American options — optimal stopping, perpetual put L*=2rK/(2r+sigma^2), linear complementarity, smooth pasting, discrete-dividend recursion
- Ch9: Change of numeraire — vol vectors subtract, FX/RN measures, Siegel paradox, T-forward measure, BSM with random rates
- Ch10: Term structure — affine 2-factor canonicals, HJM no-arb condition alpha=sigma[sigma*+theta], PCA calibration, forward LIBOR/BGM + Black caplet, swap rate
- Ch11: Jump processes — Poisson/compound Poisson, jump Ito-Doeblin, Doleans-Dade, measure change for intensities, jump-model call pricing, incompleteness (M+1 unknowns vs 1 equation)

## TORCH entries

#40-1 LEACESGUE FOUNDATION: Probability built on measure theory — sigma-algebras, Lebesgue integral, Monotone/Dominated Convergence. A random variable is measurable w.r.t. a sigma-algebra = "resolved by information". Filtration = growing information flow; adapted process = no peeking ahead.
#40-2 RADON-NIKODYM: To change probability measure you need a positive Z with EZ=1: P~(A)=∫_A Z dP. Under P~, E~[X]=E[XZ]. ALL risk-neutral pricing is one application of this single machine.
#40-3 MOMENT-GENERATING DEVICE: MGF of standard normal exp{u²t/2}; joint MGF factoring ⇒ independence. Workhorse for every distributional claim in the book (Ch11 jump independence included).
#40-4 CONDITIONING AXIOMS: Partial averaging E[X|F]=E[X] for F-measurable X; iterated conditioning; taking-out-what-is-known; Jensen on conditional expectation. Independence Lemma 2.3.4: E[g(X)h(Y)|F] = f(X) with f(x)=E[g(x)h(Y)] when Y independent of F — the engine behind every "price = function of state" formula.
#40-5 JOINTLY NORMAL FACT: Two jointly normal uncorrelated random variables ARE independent — but Example 2.2.10 shows uncorrelated non-normal variables can be dependent. Uncorrelated ≠ independent in general; for Gaussian factors it is safe.
#40-6 SCALED RANDOM WALK: Y_k/√n → N(0,t) by CLT; the binomial asset model converges to GBM with σ identified by matching per-step variance: σ√(t/n) steps. The binomial tree IS the discrete skeleton of every continuous model in the book.
#40-7 LOG-NORMAL LIMIT: S_n = S_0 exp{σ√(t/n)·sum + (r − σ²/2)t} — the −σ²/2 drift correction comes from log-normal expectation E[e^{σZ}]=e^{σ²/2}. Volatility enters through log-returns' qv, not through mean returns.
#40-8 QUADRATIC VARIATION (CORE TRADE2 ANALOGY): [W,W](T)=T path-by-path, deterministic — NOT an expectation. For GBM, (log S)'s qv accumulates σ²T. Realized variance estimated from tick data = empirical quadratic variation; expectation-based variance is a different object. Vol forecasting must respect this split (realized = path statistic, forecast = conditional expectation).
#40-9 VOL IDENTIFICATION: Estimate σ from log-price qv over a window: σ² ≈ Σ(Δlog S)²/T. This is the theoretical justification of the project's realized-vol/ATR-style estimators from price series.
#40-10 FIRST VS SECOND VARIATION: Brownian motion has infinite first variation, finite quadratic variation — price paths with a diffusive component cannot be traded against "total move" intuitions; only qv-based (variance) statements are stable.
#40-11 REFLECTION PRINCIPLE: P(max W ≤ m and W(T)=w) via symmetry ⇒ first-passage distribution P(τ_m ≤ T) = 2(1−N(m/√T)). Underpins up-and-out barrier pricing formulas.
#40-12 GBM VOL FROM QV: For S(t)=S(0)exp{σW(t)+(α−σ²/2)t}, (log S, log S)(t)=σ²t exactly — σ is measurable from any single path's high-frequency log-returns. Foundation of all vol estimation.
#40-13 ITÔ INTEGRAL CONSTRUCTION: simple processes → Itô isometry E(∫Γ dW)² = E∫Γ² ds → general adapted square-integrable integrands. The integral is an L²-limit, defined by isometry, not pathwise.
#40-14 QV OF ITÔ INTEGRAL: [∫Γ dW](t)=∫Γ² ds. Risk accumulated by a strategy = ∫(position)²σ² — portfolio variance is position-squared-weighted, the formal basis of why position sizing is squared in risk math.
#40-15 ITÔ-DOEBLIN: dX = Θdt+ΦdW ⇒ df = f_t dt + f_x dX + ½f_xx (dX)². Itô correction term is the price of curvature — convexity/gamma. Every option PDE falls out of this one rule.
#40-16 PRODUCT RULE: d(XY)=X dY+Y dX + d[X,Y]. Cross-variation terms are where portfolio covariance lives.
#40-17 LÉVY THEOREMS: (1) continuous martingale with qv t is Brownian; (2) with cross-qv vector — multidimensional characterization. Verification tool: to prove something is a Brownian motion under a new measure, show martingale + right qv (used in every Girsanov/numeraire proof).
#40-18 GBM SOLUTION: dS=αS dt+σS dW ⇒ S(t)=S(0)exp{σW(t)+(α−σ²/2)t}. Mean return α enters drift of S, but log-drift is α−σ²/2. Compounding vs log compounding distinction.
#40-19 VASICEK/CIR MEAN-VARIANCE LINK: dR=(a−bR)dt+σdW ⇒ Var(R)=σ²(1−e^{−2bt})/2b — mean reversion speed b pins the stationary variance. Calibration read: faster mean reversion ⇒ lower long-run vol of the rate.
#40-20 BSM DERIVATION BY DELTA HEDGING: Short option + Δ shares, choose Δ=c_x, set dt-term zero ⇒ BSM PDE c_t+rx c_x+½σ²x²c_xx = rc. No measure change needed — the hedge itself manufactures the risk-neutral argument. Hedging rule Δ=∂c/∂x is the heart.
#40-21 BSM FORMULA + GREEKS: c = xN(d+)−Ke^{−rτ}N(d−); delta N(d+), gamma N'(d+)/xσ√τ, theta, vega x√τN'(d+). Vega ∝ x√τ — longer-dated, higher-priced options carry more vol risk per unit.
#40-22 PUT-CALL PARITY: c−p = x−Ke^{−rτ} — pure no-arbitrage, model-free. Any pricing inconsistency between calls and puts at same strike = parity violation trade.
#40-23 FORWARDS/FUTURES: forward price Fors=S/B (e^{rτ}S in constant r); futures Futs=E[S(T)|F(t)] under RN. Forward−futures spread = Cov(D,S)/B — if the asset correlates positively with rates, futures > forward. Interest-rate correlation has a direct price tag.
#40-24 STOP-LOSS START-GAIN PARADOX: Naive barrier hedge (hold nothing below barrier, hold asset above) FAILS: replicating cost = local time at barrier, NOT the option price. Discontinuous replicating strategies cost extra — delta must be adjusted BEFORE the barrier, not at it.
#40-25 LOCAL TIME: L^a(T) measures time Brownian spends AT level a; dS² local-time terms. The paradox in #40-24 is priced by local time — practical rule: hedge continuously through barriers with smoothed deltas.
#40-26 BROWNIAN BRIDGE: W(t) conditioned on endpoints — distribution of max of bridge used for barrier-hit probabilities inside intervals. Conditional path statistics between known endpoints.
#40-27 GIRSANOV 1-D: Under P~ with dP~/dP=exp{−ΘW−½Θ²T}, W~(t)=W(t)+∫Θ ds is Brownian. Girsanov changes DRIFT ONLY — paths are the same, their probabilities shift. Risk-neutral world = same paths, risk-premium removed from drift.
#40-28 MARKET PRICE OF RISK: θ=(α−r)/σ must be the SAME for every traded asset driven by W — else arbitrage. One Brownian motion, one theta. Multi-asset: volatility vectors must span the same space as excess returns (Second FTAP machinery).
#40-29 RISK-NEUTRAL PRICING FORMULA: V(t)=E_Q[e^{−r(T−t)}V(T)|F(t)] — discounted payoff conditional expectation under RN measure. The single formula behind every price in the book.
#40-30 MARTINGALE REPRESENTATION: Any adapted martingale (under BM filtration) = ∫Γ dW — every hedge is an Itô integral against the underlying's noise. Completeness: one BM ⇒ every claim hedgeable with one instrument.
#40-31 FTAP: First FTAP — no arbitrage ⇔ exists RN measure (discounted prices martingales). Second FTAP — complete ⇔ RN measure unique. 3-case classification: no RN measure ⇒ arbitrage; multiple ⇒ incomplete; unique ⇒ complete.
#40-32 DIVIDENDS: continuous yield a ⇒ dS=(α−a)S dt under P; RN pricing E[e^{−rτ}...]; forward S e^{(r−a)τ}. Cash-flow valuation: each dividend discounted separately — V(t)=E∫e^{−r(u−t)}C(u)du.
#40-33 FEYNMAN-KAC: PDE solutions = conditional expectations of e^{−∫R}g(X(T)) — bridges PDE world and expectation world. Discounted-FK version prices any payoff by solving the associated PDE or simulating the expectation, whichever is cheaper.
#40-34 HULL-WHITE EXPLICIT + OBJECTION: HW has closed-form bond prices but Gaussian rates go negative — Shreve flags negative rates as a real defect (prescient post-2015). Model choice: analytic tractability vs positivity constraints.
#40-35 CIR: dR=(a−bR)dt+σ√R dW — square-root diffusion keeps rates ≥0; bond prices via sinh/cosh formulas. Feller boundary behavior at zero depends on 2a vs σ².
#40-36 AFFINE-YIELD STRUCTURE: B(t,T)=e^{−C₁(t,T)Y₁−C₂(t,T)Y₂−A(t,T)}; C's and A solve ODEs, not PDEs — calibration collapses to ODE integration. Canonical 2-factor forms (Vasicek/CIR/mixed) are parsimonious: no two parameter sets give the same model statistics.
#40-37 ONE-FACTOR CURVE FLAW: In one-factor Vasicek, long-rate changes and short-rate changes are PERFECTLY correlated — the whole curve moves in lockstep. This degeneracy is why multi-factor models exist (Ex 10.5/10.6).
#40-38 EULER METHOD: SDE simulation via X_{k+1}=X_k+(a−bX_k)h+σ√h·Z — discretization bias controlled by step size; exact GBM sampling preferred when available (sample log, not level).
#40-39 MARKOV PROPERTY: Solutions of SDEs are Markov in their state — option prices are functions f(t,x), not path functionals, whenever the payoff is path-independent. State augmentation (below) recovers this for path-dependent payoffs.
#40-40 ASIAN STATE AUGMENTATION: Add running average A(t) as a second state variable; price V(t,s,a) solves 2-D PDE. Path-dependence converts to higher-dimensional Markov state — the standard trick for path-dependent derivatives.
#40-41 VECER ASIAN PRICING: Change of numeraire to a portfolio holding a fixed fraction of the asset reduces the Asian PDE to ONE state variable with stable (non-degenerate) boundary conditions — works for continuous AND discrete sampling. Numerically far better than naive 2-D PDEs. (Vecer 2001/2002 refs.)
#40-42 UP-AND-OUT CALL: Explicit formula via reflection principle; delta/gamma BLOW UP near the barrier as t→T — hedging cost explodes. Industry practice: price/contract with the barrier set slightly ABOVE the contractual level to keep hedge ratios finite.
#40-43 LOOKBACK OPTIONS: Floating-strike lookback priced with dY(t) where Y is singularly-continuous (dY·dY=dY·dS=0) — running-max state has finite variation, so no second-derivative term. Dimension reduction again.
#40-44 AMERICAN PERPETUAL PUT: L*=2rK/(2r+σ²); value K(L*/x)^{2r/σ²} below L* — explicit free boundary from maximizing e^{−rt}E[(K−S(τ))+] over stopping times. Smooth pasting at the boundary (value AND delta continuous).
#40-45 OPTIMAL STOPPING MACHINERY: Stopped process e^{−r(t∧τ)}V is a supermartingale for ANY τ, martingale for optimal τ. American price = smallest supermartingale dominating payoff; exercise region = where price = payoff (linear complementarity).
#40-46 AMERICAN CALL = EUROPEAN (no dividends): via convex-submartingale lemma — never exercise early when there is no cash flow. Dividends are the ONLY reason for early exercise of calls.
#40-47 DISCRETE-DIVIDEND RECURSION: h_j(x)=max{x−K, C_j(t_j,(1−a_j)x)} — backward induction across ex-dividend dates, European pricing between dates. Practical American-with-dividends algorithm.
#40-48 CHANGING NUMERAIRE THEORY: Theorem 9.2.1 — price = numeraire × conditional expectation of payoff/numeraire under the numeraire's measure. Theorem 9.2.2 — switching numeraire SUBTRACTS volatility vectors: drift adjustment = vol difference dot product. Each traded asset defines its own RN measure.
#40-49 FX NUMERAIRE PAIR: Domestic and foreign RN measures linked by exchange rate S=Z/B_f; exchange-rate drift under domestic RN = r−r_f. Siegel's paradox: E[1/S]>1/E[S] because reciprocal of a positive mean-random variable is convex — ~5.26% effect in symmetric-vol example; FX forward rates are NOT unbiased predictors.
#40-50 T-FORWARD MEASURE: P^T with numeraire B(t,T): V(t)=B(t,T)E^T[V(T)/1]. Caps, bond options and LIBOR claims price naturally under forward measures because payoffs align with bond maturities.
#40-51 BSM WITH RANDOM RATES: Theorem 9.4.2 — hedge with the T-maturity bond (numeraire B(t,T)); delta includes dK*/dS term from stochastic strike K*=K/B. When rates are random, hedge ratio ≠ simple BSM delta.
#40-52 HJM NO-ARBITRAGE CONDITION: d f(t,T)=α(t,T)dt+σ(t,T)dW must satisfy α(t,T)=σ(t,T)[σ*(t,T)+θ(t)] with θ independent of T — drift is DETERMINED by vol structure, not free. One equation, no free drift: the term-structure analog of market-price-of-risk consistency.
#40-53 HJM BOND DYNAMICS: dB=R B dt−σ* B dW with σ*(t,T)=∫σ(t,v)dv; RN measure exists iff theta(T)-free. Forward-rate explosion problem in log-normal f(t,T) models (infinite E[B(0,T)⁻¹]) — motivates simple-rate LIBOR models.
#40-54 PCA CALIBRATION OF HJM: Eigen-decompose forward-rate covariance → factor volatilities λe vectors; calibrate σ(t,T)=Σλ_j e_j(T) — dimension reduction of the curve to 2-3 factors explaining most curve variance. Direct template: yield-curve factor models from covariance matrices.
#40-55 FORWARD LIBOR MODEL (BGM): L(t,T) log-normal under T+δ-forward measure ⇒ Black caplet formula rigorously justified (Miltersen-Sandmann-Sondermann; Brace-Gatarek-Musiela). Model constructed by CHAINING forward measures: L(t,T_n) driftless under P^{T_n+1}; bond vols built recursively from LIBOR vols (constraint σ*(T_j,T_j)=0).
#40-56 LIBOR MODEL COMPLETENESS CAVEAT: Choices of bond vols between tenor dates are FREE — arbitrary choices are "not a reliable vehicle for pricing instruments that depend on them" (Remark 10.4.5). Interpolation assumptions carry real pricing risk.
#40-57 SWAP RATE FORMULA: swap rate = ΣδB(0,T_j)L(0,T_{j−1}) / ΣδB(0,T_j) — weighted average of forward LIBORs with bond-price weights (Remark 10.7.1). Swap = portfolio of caplets logic underlying swaptions.
#40-58 POISSON/COMPOUND POISSON: N(t) intensity λ; interarrival times exponential (memoryless); compensated M=N−λt is a martingale. Compound Poisson Q=ΣY_i; decomposition into independent per-jump-size Poisson processes N_m with intensities λp(y_m).
#40-59 JUMP ITÔ-DOEBLIN: df(X) = continuous part + Σ[f(X(s))−f(X(s−))] over jumps — jump terms are EXACT differences, no Taylor expansion. Geometric Poisson example: jump multiplies S by (1+σ).
#40-60 DOLEAN-DADE EXPONENTIAL: Z^X = exp{X_c−½[X_c,X_c]}·Π(1+ΔX) solves dZ=Z(t−)dX — stochastic exponential with jumps; the RN-derivative machine for jump measures.
#40-61 JUMP MEASURE CHANGE: Change of Poisson intensity (λ→λ̃) and compound jump distribution — Z built from per-size factors Π(Z_m). Risk-neutral condition for pure-jump stock: (α−r)/σ̃ > 0 constraint (11.6.8) else arbitrage by leveraged long/short.
#40-62 JOINT BM+POISSON INDEPENDENCE: W and N independent under both measures even when Θ(t) DEPENDS on Q(t) (Thm 11.6.9 proof) — measure change decouples Brownian drift from jump intensities cleanly.
#40-63 JUMP-DIFFUSION CALL PRICE: Pure-Poisson stock ⇒ V(t)=E_λ̃[e^{−rτ}(S(t)e^{(r−λ̃σ)(T−t)}(1+σ)^{N(T)−N(t)}−K)+] (11.7.3) — discrete Poisson sum of Black-Scholes-like terms. Differential-difference equation involves c at TWO points, x and (1+σ)x — not a PDE.
#40-64 PURE-POISSON COMPLETENESS: One Poisson source ⇒ unique RN measure, every European claim hedgeable (Γ=−σ_c/(σS(t−)) jumps-only hedge works path-by-path). Single-jump-source models are complete.
#40-65 JUMP-DIFFUSION INCOMPLETENESS: BM + M Poisson sources, ONE stock ⇒ M+1 unknowns (θ,λ̃_m), 1 equation ⇒ INFINITELY many risk-neutral measures. Prices depend on CHOSEN λ̃_m — calibrate to market. Extra stocks (M+1 total) restore uniqueness (Example 11.7.4: 3 stocks, 2 Poisson processes).
#40-66 MERTON-TYPE CALL UNDER JUMPS: V(t)=Σ_j e^{−λ̃τ}(λ̃τ)^j/j! E[k(τ, xe^{−λ̃β̃τ}Π(Y_i+1))] — mixture of BSM prices over jump counts with shifted volatility input (Theorem 11.7.5). Jump risk enters as a Poisson-weighted average of diffusive prices.
#40-67 DELTA HEDGE "ON AVERAGE" WITH JUMPS: With jumps you cannot match the option path-by-path (stock jumps, option jumps differently); hedge works only in expectation/compensated-martingale sense. Continuous hedging guarantees DIE when jumps exist — position sizing must carry jump gap-risk explicitly.
#40-68 DOEBLIN HISTORY: Itô-Doeblin formula — W. Doeblin derived Itô's formula (and more) in a 1940 sealed envelope opened 2000; died 1940 at Verdun destroying his manuscript. Credit now shared: "Itô-Doeblin".
#40-69 BOOK-WIDE META: Every pricing result = (i) specify dynamics under P, (ii) find/choose RN measure via Girsanov/numeraire, (iii) discounted conditional expectation, (iv) hedge = martingale representation. Completeness of the SOURCE COUNT (BM dims + jump dims vs traded assets) decides uniqueness.

## Trade2 takeaways
1. Realized vol from tick data = quadratic variation of log price (#40-8, #40-9, #40-12) — theoretical base for vol/ATR estimators.
2. Position risk accumulates as integral of (position)^2 * sigma^2 (#40-14) — sizing is squared in risk math.
3. Delta hedge = partial derivative; hedging itself derives the pricing PDE (#40-20). Barrier hedges fail at the barrier — adjust delta BEFORE the level (#40-24, #40-42).
4. Girsanov changes drift, not paths; risk-neutral pricing = discounted conditional expectation (#40-27, #40-29).
5. Change of numeraire: vol vectors subtract; T-forward measure natural for rate-linked claims (#40-48, #40-50).
6. HJM: drift fully determined by vol structure (#40-52); PCA on curve covariance gives 2-3 factors (#40-54).
7. Jumps => incomplete markets, multiple RN measures, price depends on calibrated jump intensities; delta hedging works only on average (#40-65, #40-67).
8. American call = European without dividends; dividends drive all early exercise (#40-46, #40-47).
9. One-factor rate models force perfect long/short-rate correlation — factor count matters (#40-37).
10. Vecer 1-D Asian PDE via numeraire change — numerically superior state reduction template (#40-41).

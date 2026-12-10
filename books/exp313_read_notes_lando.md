# EXP313 READ NOTES — BOOK 41: David Lando, "Credit Risk Modeling" (Princeton University Press, 2004)
Source: books/lando_credit_risk_fulltext.txt (14,041 lines, fully read, zero-miss reconciliation)

## Book map
- Ch1-2: Merton model, risk structure, short spreads, jumps, stochastic rates, discrete coupons, asset sales, Black-Cox, Leland/Leland-Toft/EBIT, strategic debt service, (V,sigmaV) estimation, KMV/DD
- Ch4: empirical estimation — logistic/discriminant, hazard + Cox, Nelson-Aalen, Markov chain estimation (generator MLE, mover-stayer), Markov violations, CAP curves
- Ch5: intensity modeling — Cox processes, RMV/face/treasury recovery, affine correlation limits, interacting intensities, Duffie-Lando incomplete information, Kusuoka risk premiums, Kalman filter
- Ch6: rating-based models — JLT calibration, fractional-RMV as modified generator, generalized Markovian PDEs, triggers, EDF vs ratings
- Ch7: swaps — par-rate identity, comparative advantage debunked, counterparty risk (Duffie-Huang, Huge-Lando), swap-vs-AA curve, repo/specialness
- Ch8: CDS decomposition, CDS pricing, CDO/CLN/synthetic CDO, first-to-default, m-of-n recursion
- Ch9: dependent defaults — mixed binomial, Vasicek large-portfolio, contagion (Davis-Lo), intensity factor models, copulas, Eisenberg-Noe networks
- App A-E: trees, Brownian first-passage, Markov chains (embedding problem), jump-diffusion semimartingale calculus + measure changes, affine closed forms (Christensen)

## Torch entries (86)

#41-1: Merton model core: equity = call on firm assets (strike = debt face value), risky debt = riskless bond − put. This identification lets any option intuition transfer to credit.
#41-2: Asset substitution: shareholders raise asset volatility to transfer wealth from bondholders (bond value falls, equity rises). Volatility is a wealth-transfer lever between claims, not just "risk".
#41-3: Promised yield ≠ expected return: spread over riskless includes expected default loss AND risk premium; confusing the two overstates credit returns.
#41-4: Credit spread decomposition: spread = expected loss + risk premium; empirical spreads larger than models predict (models explain only part — later Huang-Huang question).
#41-5: Merton diffusion short-end: P(default ≤ h)/h → 0 as h→0, so spread → 0 at short maturities for pure diffusion; jumps give s(h) → λ·E[loss] — short spreads measure jump intensity × expected loss.
#41-6: qv (realized variance) source problem: diffusion vol and jump vol are indistinguishable from quadratic variation at fixed horizon; jump component only shows up as t→∞. Realized-vol estimation cannot separate them at short horizons.
#41-7: Asset-sale assumptions flip implied yield-curve slope for speculative issuers (Tables 2.4/2.5): whether firm can sell assets to pay coupons changes whether spreads invert. Liquidity assumptions are first-class model inputs, not details.
#41-8: Black-Cox barrier model: safety covenant (default before asset < debt) lowers spread vs Merton — covenant protects bondholder via favorable recovery timing.
#41-9: Continuous-coupon/perpetual debt closed forms exist via Brownian ODE machinery (Appendix B): perpetual claim value solves ½σ²x²F″ + µxF′ + (a+bx) = rF, solution A x^(−γ) + B x^δ + a/r + bx/(r−µ).
#41-10: Exponent γ = (−µ+½σ² + √((µ−½σ²)²+2σ²r))/σ² controls all barrier/perpetual pricing; (ξ_L/ξ_0)^γ is the discount factor for boundary hitting.
#41-11: Stochastic interest rates: rate-level uncertainty moves spreads little; rate–asset CORRELATION matters more (correlation sign shifts spread level meaningfully).
#41-12: Jump-diffusion Merton: jumps in asset value create nonzero short spreads and fatter default-loss tails; model risk premium under incomplete markets ambiguous.
#41-13: Leland endogenous default: default boundary chosen by equity holders maximizing equity value; V*B(C) = γ(1−τ)C/(r(1+γ)) with γ from App B; smooth-pasting determines optimal boundary.
#41-14: Leland-Toft: finite-maturity debt with endogenous default gives upward-sloping spread term structure for investment grade; debt capacity = max total debt value.
#41-15: EBIT-based models: scaling argument maps EBIT processes to debt capacity; dynamic capital structure refinances at new optimal levels.
#41-16: Anderson-Sundaresan strategic debt service: binomial with equilibrium bargaining — absolute priority violations are priced; strategic underpayment raises spreads.
#41-17: Structural model empirical tests (Eom-Helwege-Huang): simple models misprice in both directions — Merton overprices safe/underprices risky; complexity helps but calibration dominates.
#41-18: Vassalou-Xing iteration: invert equity Black-Scholes for V and σV iteratively (equity vol unknown too); two-equation fixed point, converges fast.
#41-19: MLE for (V, σV) with Jacobian: likelihood of equity prices requires Jacobian ∂V/∂S; without it likelihood is wrong. Classic estimation trap.
#41-20: KMV distance-to-default DD = (V−D)/(σV·V); drift dropped because drift estimate has huge standard deviation (annualized return est. is noise-dominated) — estimation error >> signal.
#41-21: KMV maps DD → empirical default frequency (nonparametric lookup); works better than theory because it bypasses risk-neutral vs real-world drift entirely.
#41-22: Generator MLE λ̂ij = Nij / ∫ Yi dt beats cohort method for rare transitions: zeros become small nonzeros, timing information used, no annualization distortion.
#41-23: Mover-stayer (Frydman): mixture model separating stayers from movers; pure Markov underfits rating data.
#41-24: Markov violation evidence: downgraded-into firms have ~6× lower upgrade intensity than same-rating firms that got there otherwise (momentum/downgrade-into-state effect). Rating path matters, state alone insufficient.
#41-25: Hidden excited states: unobserved sub-states within a rating dilute generator-based default estimates (Tables 4.5-4.11); observed Markov chain can hide strong non-Markov dynamics.
#41-26: Bootstrap confidence sets for transition probabilities: cohort estimates have wide bands; conclusions about spread calibration must survive these bands.
#41-27: CAP curves (cumulative accuracy profiles) depend on the score dispersion of the population — comparing CAPs across different populations is invalid.
#41-28: Cox process construction: τ = inf{t : ∫λ ds ≥ E}, E ~ Exp(1); default time = first passage of integrated intensity past exponential shock. All pricing follows from E[exp(−∫(r+λ))f].
#41-29: Recovery-of-market-value (RMV): V(t) = E[exp(−∫(r+(1−δ)λ))f] — recovery δ enters as reduced discount rate. Three proofs: discrete (Duffie-Singleton), repeated fractional recovery (Schönbucher), thinning.
#41-30: Recovery assumption taxonomy: recovery of face value / market value / treasury give same prices only with matching default-probability convention; implied PDs differ by convention — invertibility caveats.
#41-31: Affine correlation dead-end: CIR factors with ρ≠0 break affinity; quadratic-Gaussian gives only partial negative correlation. Tractable correlated intensities are hard.
#41-32: Interacting intensities: in 4-state Markov example, marginal default probability Q(τA≤t) is independent of the feedback parameter b2 — market data cannot identify contagion feedback from marginals.
#41-33: Duffie-Lando incomplete information: intensity model emerges from structural model + noisy/lagged asset observation; at boundary λ = ½σ²f′(v). Structural + incomplete info = intensity model.
#41-34: Risk premium decomposition (Kusuoka): excess return = interest-rate premium + intensity-variation premium + event-risk premium (µ−1)λ; event-risk premium shifts whole spread curve, intensity-variation premium affects long end only.
#41-35: Diversifiable default risk: if default events are diversifiable (idiosyncratic), event-risk premium → 0 and market spreads reflect only expected loss — a testable implication.
#41-36: Kalman filter estimation of intensity models: state = intensity (unobserved), observation = bond prices; full recursion given; extended KF for nonlinear link.
#41-37: JLT calibration: empirical transition matrices give too-small spreads; fix by row-scaling qij = θi·pij; calibration can be unstable (multiple local optima).
#41-38: Fractional-RMV ≡ modified generator: class-dependent recovery of market value is equivalent to adjusting generator's default column — single Λδ, one proof.
#41-39: Generalized Markovian model: aX(s) = Λµ(Xs) eigenvector method prices rating-dependent claims via PDE system Df̄ + Λf̄ − rf̄ = 0.
#41-40: Rating triggers pervasive: 675 of 771 sampled issuers had rating triggers in debt contracts — triggers are a first-order feature, not a footnote.
#41-41: EDF (market-implied default probability) far more volatile than actual ratings; rating agencies smooth, markets don't. Deutsche Telekom example shows divergence.
#41-42: Swap rate = par bond yield, model-free: cT = (1−p(0,T))/Σp(0,i) from discount factors alone; no default model needed for the idealized swap rate.
#41-43: Comparative-advantage spread story: in an arbitrage-free model the floating-fixed spread Δ ≈ 1.4bp — textbook 1%+ comparative advantage stories are friction/cross-currency illusions.
#41-44: Swap curve sits between treasury and AA curves, spread to AA increasing with maturity (theory + Figures 7.3-7.6 empirical confirmation, 1996-2003 data).
#41-45: Counterparty risk in swaps: Duffie-Huang discount-rate adjustment R = r + sA·1{v<0} + sB·1{v>0}; Huge-Lando two-sided default with ratings — near-linear in yield spread; netting creates nonlinearity (Table 7.5).
#41-46: Credit triggers on swaps transfer commitment on downgrade; model via rating-dependent discount rate R^(s)(t) = r + Λ(η,D)(1−φ) — artificial bond B(0,T) = E[exp(−∫R)].
#41-47: Repo/GC rate as riskless proxy: on-the-run treasuries are "special" (convenience yield lowers their rate below true riskless); Grinblatt: swap-treasury spread = PV of convenience yield; He: = GC-LIBOR financing spread.
#41-48: CDS decomposition: protection seller ≈ long c-FRN + short default-free floater; premium ≈ par floater spread (Tables 8.1-8.2), up to repo-cost and settlement-timing corrections.
#41-49: CDS premium formula (RMV, independence): cds(T) = (1−δ)∫λ̂(t)S(0,t)p(0,t)dt / Σp(0,i)S(0,i); discrete settlement version uses Q̂(τ=i) = S(i−1)−S(i).
#41-50: CDS vs bond spread differences: ISDA restructuring-as-credit-event + delivery (wildcard) option + cheapest-to-deliver raise CDS spread; unfunded demand from hedge funds lowers it.
#41-51: First-to-default intensity = sum of individual intensities (conditionally independent Cox); P(K=i | τ*=t) given by λi-weighted Bayes formula (8.1)/(8.2) — simulation-ready.
#41-52: First-to-default identity: min of independent exponentials is exponential with λ* = Σλi; simultaneous-jump exponential sharing would break this (intensity < sum) — assume no simultaneous defaults.
#41-53: m-of-n-to-default recursion: Um,n = (1/(m−1))(ΣK U^{K}_{m−1,n−1} − (n−m)U_{m−1,n}) — decomposes into first-to-default swaps; infeasible for n=50, m=10 → Monte Carlo.
#41-54: CDO mechanics: tranching reallocates pool losses (equity 5 / junior 35 / senior 10 example); bank holding equity tranche = monitoring incentive (moral hazard fix), also the regulatory-capital-arbitrage engine.
#41-55: Regulatory capital arbitrage: bank replaces 50 face with 5 equity retention, capital drops 10×, but loss distribution of equity ≈ loss distribution of whole pool (difference only in >5 defaults). Capital ≠ risk.
#41-56: Path dependence in CDOs: default timing + prioritization schemes (locks, overcollateralization tests) make tranche valuation heavily path-dependent — simulation mandatory.
#41-57: Synthetic CDO: SPV sells protection via CDS, funds with CLNs invested in treasuries; CLN = funded protection — no counterparty risk for protection buyer.
#41-58: Mixed binomial: Cov(Xi,Xj) = E[p̃²]−p̄² ≥ 0 (Jensen); default correlation determined only by first two moments of mixture — same moments, same correlation, DIFFERENT loss distribution.
#41-59: Large-portfolio limit: Dn/n → p̃ a.s.; loss distribution = mixture distribution F(θ) = P(p̃≤θ). For large n, only the factor distribution matters — idiosyncratic risk vanishes.
#41-60: Merton-mixture F(θ) = N((√(1−ρ²)N⁻¹(θ) − N⁻¹(p̄))/ρ): Vasicek's large-portfolio formula, basis of Basel II IRB capital.
#41-61: Correlation moves probability mass to BOTH tails: higher ρ raises P(very few defaults) and P(many defaults); equity tranche value can RISE with correlation while senior falls (Table 9.1).
#41-62: Contagion model (Davis-Lo): direct default p + infection q; to hold marginal PD fixed, raise q and lower p — contagion fattens tails at same mean and same correlation as beta mixture but different distribution (Fig 9.6-9.7).
#41-63: Correlation estimator from frequency variation: ρ̂ = Var(Dt/n)/(p̄(1−p̄)) — clustering shows up as year-to-year default frequency variance.
#41-64: Diversity score: replace n correlated loans with D independent ones matching mean and variance; D solves moment equations (9.7)-(9.9). Crude: same moments ≠ same tails.
#41-65: Double-binomial buckets: heterogeneous pools (1% and 5% PDs) give bimodal loss distributions single binomial can never capture; bucket by credit quality.
#41-66: Moment-generating function trick: MGF of sum = product of MGFs; conditionally independent models: invert E[Π MXi|k(ai s)] over latent variable states — avoids enumerating all default configurations.
#41-67: Pure death process: n firms, intensity nλ from state n; P(k alive at t) = C(N,k)e^{−kλt}(1−e^{−λt})^{N−k}; conditional-independence version via affine functionals E[e^{−k∫λ}].
#41-68: Markov-modulated generator: states (n,z) with default intensity λz and environment transitions αij — upper triangular generator, matrix exponential fast (1000-state feasible).
#41-69: Contagion through intensities: after a default, intensity λ+µ for exponentially-distributed duration (rate ν) — weak contagion, no direct triggering.
#41-70: Intensity factor models need LARGE variation/long horizons: common CIR+exp-jumps intensity factor gives limited 1-year correlation effect; 5-year with jumps moves small-probability threshold by ~30 defaults out of 100.
#41-71: Duffie-Gârleanu basic affine processes: split λi = νc + νi with matching (κ, σ, µ) sums — vary jump-share ρ = lc/l while keeping marginal intensity fixed; clean correlation experiment design.
#41-72: Multivariate exponential distributions: shared exponentials E12, E123 trigger simultaneous defaults; marginals stay exponential; memoryless; can't model "partial" contagion without thinning parameters.
#41-73: Latent-variable updating (Arjas/Norros): observing another firm's default updates posterior πt(dz) of common factor Z, jumping survivor's intensity — information contagion, not causal contagion. Intensity depends on WHAT you observe.
#41-74: Copula approach: Sklar's theorem — every joint distribution with marginals F1..FN is C(F1,...,FN); copula density >1 at (0.7,0.7) means joint quantile clustering; Gaussian copula via Φ⁻¹ of MVN.
#41-75: Copula calibration is ad hoc: asset-correlation-as-copula-correlation has no mathematical backing; matching pairwise default-event correlation is horizon-dependent; Cox rewrite τi = inf{exp(∫λ) > Ui} lets copula act on the uniforms directly.
#41-76: Eisenberg-Noe clearing network: clearing payment vector p* satisfies limited liability + proportional payments; exists and unique; computable as max f(p) s.t. p ≤ Πᵀp + e or fictitious-default algorithm (≤ n iterations).
#41-77: Bilateral netting can INCREASE defaults (Flamgaard counterexample): firm 2 benefits from receiving a fraction of a huge gross flow; netting removes it. "Less connectedness destabilizes" intuition (Allen-Gale) is not general.
#41-78: Appendix A tree implementation: default intensity independent of short rate → combine two lattices + default node; q̄(i,j) = 1 − exp(−λ(j)Δt); RMV calibration done on loss-adjusted intensity (1−δ)λ.
#41-79: Appendix B first-passage: P(τ>t) = Φ((x0+µt)/(σ√t)) − exp(−2µx0/σ²)Φ((−x0+µt)/(σ√t)); defective density when drift > 0 (never-hit probability positive); zero drift → hit a.s. but infinite expected time.
#41-80: Discounted boundary payment via drift change trick: V(b,T) = exp(µb)·P^{√(µ²+2α)}(τb≤T) — Girsanov folds discounting into a new drift, back to first-passage CDF.
#41-81: Markov chain embedding problem: generator Λ with P = exp(Λ) may not exist (zero entries in accessible pairs, det(P)≤0, det(P)>Πpii); rating matrices with structural zeros usually have NO generator — continuous-time estimation avoids the problem entirely.
#41-82: Matrix exponential via uniformization: exp(Λ) = exp(−λ)·exp(λI+Λ) with λ = max|λii| makes all entries positive — truncated power series stable even at 1000×1000.
#41-83: Poisson martingale Mt = Nt − λt; jump integral ∫h dN is just a finite sum Σh(τi); Itô for jumps: dF = (∂tF + µ∂xF)dt + (F(x+h,t) − F(x,t))dN.
#41-84: Measure change for jump-diffusions: characteristics (a, β, ν) transform as Ã = A + z·β + x(Y−1)∗ν, β̃ = β (variance INVARIANT under equivalent measures), ν̃ = Yν; martingale condition A + z·β + x(Y−1)∗ν = 0. Incomplete markets: many (Y,z) pairs solve it — intensity vs jump-size risk premium not separately identified.
#41-85: Back's excess-return theorem: αi − r = −c where c = d⟨m, ℓ⟩/dt, ℓ = stochastic logarithm of the EMM density process. Risk premium = quadratic covariation with the pricing-kernel log-density. For jump models: premium includes jump-intensity and jump-size covariation terms (Merton jump-diffusion example: κ = −(µ+λκ̃−r−λ̃κ̃... )/σ split across Brownian and jump parts).
#41-86: Appendix E workhorse: closed-form Π(T,X0,ρ,ū) = exp(α+βX0) for dX = κ(µ−X)dt + √(σ0²+σ1²X)dW + dJ (exp jumps) — covers Vasicek, CIR, DG affine intensity; threshold functional G via single Fourier integral (E.2) with fully explicit Imag part (Christensen 2002) — no ODE solver needed.
## Trade2 takeaways (book 41)
1. Volatility is a wealth-transfer lever between claims (asset substitution) — in Trade2 terms, vol regime shifts move edge between strategy layers, not just risk level.
2. Promised yield ≠ expected return; decompose every "yield" signal into expected loss + risk premium before trading on it.
3. Short-horizon spreads/edges need jump assumptions: pure diffusion kills short-end signal (spread → 0); only jumps (event intensity) sustain short-dated premium. Same logic for option short-dated edges.
4. Realized variance cannot separate diffusion vs jump vol at fixed horizon — vol estimates from qv alone are source-ambiguous; only long samples identify the jump component.
5. Drift is unestimable (KMV drops it): estimation error dwarfs signal. Don't build signals on estimated drifts; use cross-sectional/nonparametric mappings instead.
6. Generator MLE beats cohort counts for rare transitions — use exposure-weighted intensity estimates over raw frequencies for rare events (mirrors our rare-event feature handling).
7. Markov violation: path (how you entered a state) carries information beyond the state — momentum/downgrade-into-state effects. State-only features miss this.
8. Correlation fattens BOTH tails: higher correlation raises P(few events) AND P(many events); tranche/edge value can rise with correlation at one end while collapsing at the other (Table 9.1).
9. Same mean + same correlation ≠ same distribution: contagion vs mixture with identical moments give different tails — moment-matching calibrations can be badly wrong in tails.
10. Capital ≠ risk (regulatory arbitrage): retaining 10% notional kept ~100% of the loss distribution. Risk measures must be distribution-based, not notional/limit-based — same for our risk caps.

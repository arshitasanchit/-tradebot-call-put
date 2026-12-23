# exp313 Read Notes — BOOK 69: Cartea, Jaimungal & Penalva — "Algorithmic and High-Frequency Trading" (Cambridge)

- Source: books/cartea_hft_fulltext.txt (360pp scanned RICOH PDF → OCR, 12,697 lines)
- Read: 15/15 chunks of 900 lines, offsets 0..12697 — ZERO-MISS COMPLETE (exp313 stride)
- OCR quality note: noisier than aronson (scanned PDF, formulas partially mangled) — factor into confidence

## TORCH #69-1 — Optimal execution reduces to a TWAP/AC skeleton + model-driven correction term
Every continuous-trading solution in Ch6-9 decomposes as v* = (AC/TWAP-like inventory term) + (correction from order flow / volume / alpha / utility). The skeleton comes from the Riccati ODE for h2(t) with terminal condition −α; corrections enter only through h1 (or ℓ1), which by Feynman-Kac is an expectation of future predictable signal (order flow imbalance, expected volume) discounted by the effective rate (h2+b)/(k+Φ). Practical rule: build the AC baseline first, then add the signal correction — never the other way round.

## TORCH #69-2 — Exponential utility ≡ running inventory penalty (Φ = ωσ²)
Ch6.6/8.3/9.5/10.3 all prove the same mapping: an agent maximizing −E[e^{−ω(X_T+…)}] posts/executes identically to a risk-neutral agent with running inventory penalty Φ = ωσ², after rescaling arrival rates (Λ' = λ/(1+ωξ/K)-type) and shifting depth by a constant (k'⁻¹ − k⁻¹). So "risk aversion" in these models is just inventory aversion — pick whichever parameterization is tractable; the optimal strategy is unchanged up to constants.

## TORCH #69-3 — Limit-order optimal depth: 1/κ + reservation-price correction
With exponential fill probability P(δ)=e^{−κδ}, the LO-only optimal posting depth is δ* = 1/κ + [h(t,q) − h(t,q−1)]/κ. 1/κ maximizes static expected revenue per fill (δe^{−κδ}); the h-difference is the dynamic reservation-price correction (urgency → smaller depth). Log transform h = (1/κ)log w linearizes the coupled ODE system into w(t,q) = Σ_n (κα(q−n)²(T−t))ⁿ/n! · e^{−κα(q−n)²(T−t)} — a Poisson-weighted sum. Depth decreases in inventory q, in time-to-maturity, and increases in MO arrival rate λ.

## TORCH #69-4 — MO+LO execution is a QVI with "face-lifting" and explicit MO trigger
Ch8.4: QVI max{LO-continuation ; MO-exit value} = 0. MO is executed when h(t,q−1) − h(t,q) = ξ (half-spread): i.e., trade market when the value gain from shedding a share equals the spread cost. Immediate-MO regime: λe^{κξ}/k > Φ (urgency beats fill probability); otherwise post LOs until critical time T_q. Terminal condition must be face-lifted (h(T⁻,q) = −qξ) because it is never optimal to wait until T — cross the spread one instant early.

## TORCH #69-5 — Dark pools: post everything remaining in the dark, slow the lit tape
Ch7.4: with zero impact in the dark pool, optimal dark post y* = full remaining inventory q (bounded by admissibility). Lit-market Riccati ODE gains a −λh2 "leakage" term (inventory drains via dark fills). Result: lit trading starts slower than AC, then accelerates if no dark fill arrives; trading curve can change convexity. λ→∞ ⇒ never trade lit; λ=0 ⇒ recover AC.

## TORCH #69-6 — Order flow into execution: trade AGAINST your own direction's flow
Ch7.3: v* = AC-term + (b·ℓ1(t)/2k)·μ_t with ℓ1(t) ≥ 0. When net order flow μ_t is buy-tilted (against a liquidating agent... i.e., pushing price up), the agent slows down to ride the appreciation; when sell-tilted (with her direction), she speeds up to sell before the crowd pushes price down — also interpretable as camouflaging in the flow. Order-flow volatility affects only the path, not the formula. ℓ1(t)→0 near maturity: flow signal is worthless at the end.

## TORCH #69-7 — Market making: quotes = 1/κ ± h-corrections, matrix-exponential solution, adverse-selection shift ε
Ch10: optimal sell depth δ+* = 1/κ⁺ − h(t,q−1)+h(t,q); buy symmetric. With symmetric fills, h = (1/κ)log w solves ẇ = −Aw, w(t)=e^{A(T−t)}z — tri-diagonal A (drift term κ(ε⁺λ⁺−ε⁻λ⁻)q − Φκq² on diagonal). Inventory mean-reverts because quotes tilt toward shrinking |q|. Adverse selection modeled as midprice jumps ε on MO arrival: quotes widen by ε (recover expected jump loss) AND h changes shape — not just a constant shift. With short-term alpha α_t (jumping with order flow, mean-reverting), the MM posts one-sided when |α_t| large — using flow-driven alpha to pick off stale quotes rather than be picked off.

## TORCH #69-8 — Pairs trading optimal bands: entry/exit triggers are asymmetric and mirror-linked
Ch11.3: OU co-integration factor dε=κ(θ−ε)dt+σdW; optimal exit solves (ε*−c)F′(ε*)=F(ε*) (perpetual-call style, Whittaker functions), entry solves a similar equation on H+ − ε − c. Key result: entry and exit bands are NOT symmetric around θ (discounting biases entry closer to the mean); and long-entry trigger = short-exit trigger exactly (table: κ=1: exit long at 1.746, enter long at −0.1815 = exit short). Naive ±1σ bands leave Sharpe on the table — optimal bands depend on κ, ρ (discount), c (cost).

## TORCH #69-9 — Co-integrated drifts: optimal investment = Merton + co-integration correction, and α is a BM under Q
Ch11.4: with α_t = a₀+a′log Y driving drifts, π* = (Ω⁻¹δ)α + (δ′Ωδ)[τ α + Tr(AΩ)τ]·a/2 — Merton term scaled by the stochastic alpha, plus a correction along the co-integration vector a that decays near T. Under the risk-neutral measure, the mean-reverting α becomes a Brownian motion (Girsanov) — the value function is −exp(−x − (δ′Ωδ)/2·E*[∫α²ds]), i.e., the whole edge is the expected integrated squared alpha weighted by impact strength. Sharpe ≈ 3.45 in the 3-asset toy.

## TORCH #69-10 — Order imbalance: 5-regime Markov chain predicts MO arrival AND price jump signs; quotes react by regime
Ch12: ρ=(Vb−Va)/(Vb+Va) at-the-touch suffices (best predictive-power/complexity tradeoff). ORCL Nov-1-2013 MLE: generator flows toward slightly-bid-heavy regime; conditional arrival rates flip hard by regime (bid-heavy: buys ≫ sells even on a sell-heavy day) — imbalance predicts flow direction. Price change 1s after an MO is regime-dependent (Table 12.1). Optimal LO depth: post DEEPER in buy-heavy regime (ride expected upward drift, avoid adverse selection), closer to mid in sell-heavy regime.

## 10 Takeaways (compressed)
1. All execution problems = DPP/HJB + linear impact + Riccati ansatz h2(t)q²; corrections via h1 = Feynman-Kac expectation of future signal.
2. TWAP emerges exactly when terminal penalty α→∞ (hard completion); any finite α leaves residual inventory at T.
3. Risk aversion (exponential utility) and inventory penalty are mathematically interchangeable (Φ=ωσ²) — one model, two coats.
4. Permanent impact b and terminal penalty α are NOT identifiable from trading speed alone (only c=α−b matters for v*), but revenue separates them: b costs ½bM² even with perfect completion.
5. Non-linear (power-law) impact: lower power a ⇒ liquidate FASTER (impact cheaper ⇒ shed inventory risk early); solve numerically via Legendre transform F*(y).
6. Fill probability exponential e^{−κδ} ⇒ optimal depth 1/κ static part; dynamic part is the reservation price h-difference; depth increases with λ.
7. Face-lifting: with MO option at maturity, terminal condition is replaced one instant before T — left-limit ≠ value at T.
8. Dark pool = free option on midprice fills: post full remaining size, lit speed becomes time-increasing if unfilled.
9. Order flow imbalance is the dominant short-horizon signal: it enters execution (speed up/down), MM quotes (ε shift), and pairs models (alpha jumps).
10. Optimal StatArb bands from OU factor beat naive σ-bands; entry/exit asymmetric; long-entry = short-exit trigger (mirror structure).

## Ledger
- BOOK 69 cartea — READ_COMPLETE_EXP313 (this file = proof)
- OCR fulltext staged: books/cartea_hft_fulltext.txt (commit 40ad3e2)

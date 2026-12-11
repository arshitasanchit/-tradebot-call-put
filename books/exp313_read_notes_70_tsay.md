# exp313 Read Notes — BOOK 70: Ruey S. Tsay — "Analysis of Financial Time Series" (2nd ed., Wiley)

- Source: books/tsay_analysis_financial_time_series_fulltext.txt (636pp PDF → OCR, 23,684 lines)
- Read: 27/27 chunks of 900 lines, offsets 0..23684 — ZERO-MISS COMPLETE (exp313 stride)
- OCR quality note: scanned PDF, formulas partially mangled (e.g. σ subscripts drop) — factor into confidence; content structure fully recoverable

## TORCH #70-1 — Local trend model = ARIMA(0,1,1) with sign-locked transform
y_t = μ_t + e_t, μ_{t+1} = μ_t + η_t (observation + state equation, Ch11.1). With measurement error, y is ARIMA(0,1,1): (1−B)y_t = (1−θB)a_t, where θ and σ²_a are determined by σ_e and σ_η via matching Var and lag-1 autocov of w = η_{t-1} + e_t − e_{t-1}. θ > 0 → state-space form valid; θ ≤ 0 → use diffuse form with σ_e = 0. This is the bridge between exponential smoothing and Kalman filtering: the "underlying level" of realized log-volatility is a random walk observed with microstructure noise (Alcoa 10-min RV example: θ̂ = 0.855 ARIMA side; σ̂_η = 0.0735, σ̂_e = 0.4803 — measurement variance ≫ state variance confirms HF returns are microstructure-dominated).

## TORCH #70-2 — Kalman filter = recursive Gaussian conditioning; gain K_t is the regression coefficient of state on innovation
From Theorem 11.1 (multivariate normal conditioning), the whole filter is 5 lines: v_t = y_t − μ_{t|t−1}, V_t = Σ_{t|t−1} + σ_e², K_t = Σ_{t|t−1}/V_t, μ_{t+1|t} = μ_{t|t−1} + K_t v_t, Σ_{t+1|t} = Σ_{t|t−1}(1−K_t) + σ_η². Gain does NOT depend on data or μ_1|0 — only on Σ_1|0 and the two variances. Smoothing is the same theorem run backward: q_{t−1} = L_t q_t + V_t⁻¹v_t with L_t = 1 − K_t, q_T = 0, giving μ_{t|T} = μ_{t|t−1} + Σ_{t|t−1} q_{t−1} and Σ_{t|T} via M-recursion. Filtered < smoothed CI width, always.

## TORCH #70-3 — Forecast errors {v_t} are mutually independent AND give a Cholesky decomposition
v = K(y − μ_1|0·1) with unit Jacobian ⇒ p(v) = p(y); the Kalman filter whitens the data. KΩK′ = diag(V_1..V_T): the gain matrix IS the Cholesky factor of Cov(y). Consequence: exact likelihood via prediction-error decomposition ln L = −½Σ[ln(2πV_t) + v_t²/V_t] (Eq 11.23) — MLE of state-space models is just one forward filter pass, handles missing values for free (v_t = 0, K_t = 0 at missing points; forecasts = filter with future treated as missing).

## TORCH #70-4 — Three ARMA→state-space transforms; the forecast updating formula is the engine
Akaike: state = vector of conditional forecasts s_t = (y_{t|t}, …, y_{t+m−1|t})′; Harvey: s_1t = y_t with companion-style T and MA coefficients entering R directly (used by SsfPack GetSsfArma); Aoki: AR-state with a_t shared between equations. Core identity (Ch11.3.2): y_{t+j|t+1} = y_{t+j|t} + ψ_{j−1} a_{t+1} — each new observation revises every forecast by its ψ-weight times the innovation. Any time-invariant state-space model with state dim m implies y follows ARMA(m,m) (Cayley-Hamilton) — state-space and ARMA are the same model class, different parameterizations.

## TORCH #70-5 — Time-varying CAPM in state-space: random-walk α and β, estimation says "don't bother" for monthly data
r_t = α_t + β_t r_{M,t} + e_t with α, β random walks (Ch11.3.1/11.7, GM 1990–2003). SsfPack index-matrix trick (J elements −1 except columns of data matrix X) handles time-varying Φ. Result: σ̂_α ≈ 1.17e−5, σ̂_β ≈ 7.4e−4 — both ≈ 0; fixed-coefficient market model (β̂ = 1.0457, adj R² = 23.3%) is adequate. Lesson: before adding time-variation, estimate the state-innovation variances; near-zero estimates are a principled rejection of the extra complexity.

## TORCH #70-6 — Gibbs sampling = EM with random draws; burn-in, then treat draws as iid from posterior
MCMC idea (Ch12.1–12.2): missing values and latent variables are "parameters" (data augmentation, Tanner-Wong 1987 generalizing Dempster's EM). Gibbs iteration: draw each θ_i from its full conditional f(θ_i|θ_{−i}, X, M); after burn-in m, draws (12.2) are approximately joint posterior samples — point estimates are sample means, tests are t-ratios on draw differences. Highly correlated parameters should be drawn JOINTLY (Liu-Wong-Kong convergence). Convergence is never guaranteed by any checker — always rerun with different starting values.

## TORCH #70-7 — Conjugate posteriors are precision-addition rules
Normal mean with normal prior (Result 1): precision n* = n_0 + n·n̄ (prior precision + data precision), posterior mean = precision-weighted average of prior mean and x̄ — prior influence dies as n grows. Gamma prior on precision → Gamma posterior (β + Σe²/2); Beta prior on Bernoulli → Beta(α + Σx, β + n − Σx); inverted-chi-squared prior on variance → IG with df + n (Result 8). These five results generate ALL the Gibbs conditionals in the chapter's applications (regression with AR errors, missing values, outliers, SV models).

## TORCH #70-8 — Missing values and additive outliers are the SAME problem under MCMC
Treat suspect point x_h as an unknown parameter (Ch12.6): for AR(p), x_h enters p+1 linear equations y_{h+j} = Φ_j x_h + b_{h+j} (j=0..p, Φ_0=1) — a regression whose LS estimate x̂_h = ΣΦ_j y_{h+j}/ΣΦ_j² has known variance; combine with normal prior via Result 1 → normal posterior. For AR(1): x̂_h = [Φ_1/(1+Φ_1²)](x_{h−1}+x_{h+1}) — symmetric two-neighbor filter (time-reversibility). Outlier model y_t = x_t + δ_t β_t with Bernoulli δ (rate ε): posterior P(δ_h = 1|·) compares contaminated vs clean likelihoods (Eq 12.19). Applied to 3y Treasury weekly changes: t=323 (May 20 1994, prob 0.83, size −0.304) and t=201 (Jan 17 1992, prob 0.58) — joint estimation avoids the spurious detections of sequential detect-then-estimate.

## TORCH #70-9 — Stochastic volatility: draw log-vol jointly via FFBS + 7-normal mixture for log χ²
SV model r_t = x′β + σ_0 exp(z_t/2)ε_t, z_{t+1} = αz_t + η_t (Ch12.7–12.8). Square the return: ln[(r−x′β)²/σ_0²] = z_t + ln ε_t² — non-Gaussian observation. Kim-Shephard-Chib: approximate ln ε_t² by mixture of 7 normals (Table 12.3, dominant component p₅ = 0.34); augment indicators I_t drawn from posterior P_i ∝ p_i q_it. Then the model is linear-Gaussian → forward filtering + backward sampling (FFBS, Carter-Kohn) draws the ENTIRE z series jointly — far more efficient than one-at-a-time Griddy-Gibbs draws. Leverage ρ (corr of ε, η) needs the nonlinear transition G(z_t) = αz_t + ρσ_η(r−x′β)exp(−z_t/2)/σ_0 with a linearized time-varying Kalman filter (Artigas-Tsay). S&P500 1962–2004: ρ̂ = −0.39, z-persistence α̂ = 0.077 per month with σ̂_η = 2.56 (implied strong vol persistence); SV fits match GARCH volatility patterns but produce more erratic (shock-driven) correlation paths (IBM/SP500 bivariate: GARCH mean corr 0.55 sd 0.11 vs SV 0.57 sd 0.17).

## TORCH #70-10 — Markov-switching GARCH-M + MCMC forecasting = predictive distribution, not point forecast
Two-state MS GARCH-M (Ch12.9, GE 1926–1999): state-dependent risk premium β_i√h_t and GARCH dynamics; transitions e_i ~ Beta posterior from switch counts; states s_j drawn from likelihood × Markov-transition posterior; nonlinear α_ij via Griddy Gibbs on a grid. GE result: β̂₂−β̂₁ = 0.135 (significant), expected state durations ≈ 11/9 months, state-1 persistence hits the 1.0 boundary often (IGARCH-like in contraction). Forecasting under MCMC (Ch12.10): simulate forward using each Gibbs draw's fitted model → full predictive distribution of returns and vol. Key economic finding: SV volatility forecasts exceed GARCH ones (19.31 vs 17.98 at h=1) because MCMC incorporates PARAMETER UNCERTAINTY — one reason GARCH underestimates vol relative to implied vol.

## 10 Takeaways (compressed)
1. State-space + ARIMA are one model class; local trend = ARIMA(0,1,1); choice of representation is a computational decision, not a modeling one.
2. Kalman filter = Gaussian conditioning done recursively; the 5-line algorithm whitens data (v_t independent) and its gains ARE the Cholesky factor of Cov(y).
3. Prediction-error decomposition gives exact likelihood in one filter pass — and handles missing values/forecasting by setting v = K = 0.
4. Smoothing ≠ filtering: smoothed states are always tighter; both come from the same forward pass plus one backward recursion (fixed-interval smoother, de Jong).
5. Estimate state-innovation variances before believing time-varying betas: near-zero σ_η is evidence FOR fixed coefficients (GM monthly: keep OLS market model).
6. Gibbs sampling generalizes EM by replacing E-steps with random draws; missing data, latent vol, outlier indicators, regime labels — all are just parameters.
7. Conjugate prior math = precision addition (normal), Beta/Gamma/IG updating; these generate every conditional in financial MCMC.
8. Outlier detection and missing-value imputation are one framework: posterior-likely ⇒ keep, posterior-impossible ⇒ additive outlier (Treasury example finds May-1994 drop).
9. SV estimation: 7-normal mixture on ln χ² + FFBS draws log-vol jointly; leverage needs nonlinear-transition time-varying Kalman; ρ ≈ −0.39 for S&P500.
10. MCMC forecasting yields predictive distributions; parameter uncertainty inflates vol forecasts vs GARCH — quantile-based VaR should prefer the MCMC/MCMC-SV path.

## Ledger
- BOOK 70 tsay — READ_COMPLETE_EXP313 (this file = proof)
- OCR fulltext staged: books/tsay_analysis_financial_time_series_fulltext.txt (commit 0827331)

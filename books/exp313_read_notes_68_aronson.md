# BOOK 68 — Aronson, "Evidence-Based Technical Analysis" (READ_COMPLETE_EXP313)

- Fulltext: books/aronson_evidence_based_fulltext.txt (544 pages, 19,491 lines, 975,200 bytes, ===PAGE 1..544=== markers)
- Read mode: BOOK CHAKRA zero-miss stride, 22 chunks of 900 lines (offset 0→19491), chunk 22 = 591 lines (bibliography + index), was_truncated=false on final read
- Source: Google Drive PDF → OCR staged in prior round

## TORCH #68 — Aronson EBTA

**T**hesis: Most TA in circulation is subjective and untestable — illusory knowledge. Only OBJECTIVE TA (programmable binary rules, ER = p(L)*ADC − p(S)*ADC) evaluated with the scientific method and statistics (hypothesis tests, data-mining-bias corrections) constitutes evidence-based technical analysis.

**O**bjections it answers: "TA is an art" / "I've seen it work on my charts" — answered via illusion-of-validity literature (overconfidence, hindsight, confirmation, illusory correlations, secondhand-information bias); "EMH says nothing works" — answered by cataloguing EMH's flawed assumptions and the behavioral/nonrandom-motion evidence (momentum, reversal, 52-week-high anchoring, trend-following hedging premium).

**R**easoning chain: Knowledge = justified true belief → beliefs must be falsifiable → Popperian testing → sampling distributions (the most important concept in statistics) → bootstrap and Monte Carlo permutation as computer-intensive generators of sampling distributions → data-mining bias quantified (best-of-N rules inflates expected return: +8.5% best-of-2 → +48% best-of-400) → solutions: OOS/walk-forward, Markowitz-Xu shrinkage, White's Reality Check, Monte Carlo permutation, Romano-Wolf.

**C**ounter-integrations: Detrending ≡ benchmarking proof (subtracting mean raw return removes position bias/market trend from long-short rule results — appendix proves equivalence); look-ahead bias eliminated by executing next day's open; EMH is a falsifiable claim, not a religion — its three assumptions (rational investors, uncorrelated errors, costless arbitrage) are each empirically flawed.

**H**ow to use: Before trusting any rule, ask — was it the BEST of many tested (data-mining bias)? Was the test detrended/benchmarked? Was significance computed against the multiple-comparison distribution (WRC/MCP), not a naive t-test? Aronson's 6,402-rule S&P 500 study: best rule +10.25% detrended yet WRC p=0.8164 — a naive test would have declared ~320 rules "significant" (fool's gold).

## 10 Takeaways

1. Discernible-difference test: if two analysts applying the same method can reach different conclusions, the method is subjective and produces no knowledge — this disqualifies most published TA (Elliott's epicycles, Darvas boxes as practiced).
2. ER = [p(L) × ADC] − [p(S) × ADC]: expected return is signal-frequency times average profit/loss per signal; any rule must be reduced to this programmable form before it can claim evidence.
3. Detrending is mandatory, not optional: raw long/short backtests on trending markets confound rule skill with position bias; log-based returns or mean-centered benchmarks fix it — and the appendix proves detrending ≡ benchmarking.
4. The sampling distribution is the single most important concept in statistics: a backtest result is one sample from a distribution of possible results; without modeling that distribution (bootstrap/MCP), no significance claim is warranted.
5. Data-mining bias grows with the number of rules tested and shrinks with sample size: best-of-400 rules on 24-month histories inflates merit ~+48%, but with 1,000 monthly observations even best-of-256 rules' bias stabilizes — more data beats fewer rules.
6. Monte Carlo permutation beats naive testing: same random pairing reused across ALL rules, no zero-centering, no CI needed — it directly answers "could this merit arise from pure randomness?" White's Reality Check is the bootstrap-based alternative with date-slip zero-centering.
7. Aronson's 6,402-rule study found the best S&P 500 rule (+10.25% detrended, E-12-28-10-30) NOT significant (WRC p=0.8164) — returns above ~15% were needed for p<0.05; published "significant" TA rules are typically selection artifacts.
8. Complex rules matter: Hsu-Kuan's 39,832-rule study found 82% of significant rules were complex and that simple linear rules (Aronson's study scope) understate what exists on NASDAQ/Russell 2000 — but complexity demands tripartite walk-forward (train/test/validation) with Ashby's requisite variety.
9. Behavioral finance gives nonrandom motion a mechanism: conservatism bias → underreaction → trends; DHS overconfidence+self-attribution → momentum then reversal; HS newswatcher/momentum-trader diffusion → overshooting; herding and information cascades are rational imitation, not madness.
10. Trend-following profits are a hedging/compensation premium (MLM index, 12-month MA crossover, Sharpe ~0.5+): TA signals are the market's Help Wanted ads — risk-transfer prices, not prophecy; the expert's proper role is indicator design and preprocessing, not discretionary forecasting (Meehl/Sawyer/Grove: models 0.64 vs experts 0.33).

## Verdict
Highest-value statistics book in the library for our engine: it supplies the exact testing methodology (detrend → benchmark → WRC/MCP against data-mining bias) that any rule we bake must survive before touching the LOCKED baseline. Cross-links: Whistler (choppiness), Chan (backtest traps), Kaufman (robustness), bulkowski-style pattern stats critique.

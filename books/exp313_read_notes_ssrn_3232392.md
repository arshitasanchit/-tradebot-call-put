# exp313 READ NOTES — ssrn_3232392 (POST-CAMPAIGN ADDENDUM BOOK 52)

**Item**: Fisher & D'Alessandro (2018, SSRN 3232392) — "Risk Adjusted Performance Attribution" (RAPA model), 20pp
**Status**: READ_COMPLETE zero-miss (837/837 lines, 20/20 pages, prior state: never text-read)

## TORCH (baking-round fuel)

- #52-1 Core flaw in practice: Brinson attribution NOMINAL returns pe chalta hai = selection "skill" me chhupa beta-risk. 4% nominal alpha beta 1.4 pe sirf 1.2% Jensen alpha nikla.
- #52-2 RAPA = risk-adjusted return ko Brinson me substitute karo. Risk-adjusted return = Rp − (RB−RF)·(β−1). Reconciles EXACTLY to Jensen alpha.
- #52-3 Sector betas OVERALL benchmark ke against measure karo, sector-benchmark ke against NAHI — warna total risk-adjustment overall beta se reconcile nahi hoga (Bacon's error).
- #52-4 Beta-risk adjustment sirf SELECTION term me jaata hai; ALLOCATION nominal hi rehta hai (allocation benchmark-returns se banta hai).
- #52-5 Example verdict flip: nominal selection +1.2% → beta-adjusted −10.3% → Fama-adjusted −13.3%. Manager "good picker" tha nominal me, risk-leverer actually.
- #52-6 Fama beta = β/correlation = σp/σb. Correlation<1 ho to diversification penalty automatic. Non-diversification premium = (βF−βP)(RB−RF).
- #52-7 Total risk premium decomposition (example): 17.0% = 7.6% market risk + 9.4% non-diversification. Fama alpha = nominal − total premium.
- #52-8 M2 vs Fama beta difference = (Rp−RF)(σB/σP) + (RB−RF)(σP/σB) — zero only when σ equal. M2 CAPM-consistent NAHI hai.
- #52-9 Interaction term interpretation: over-weight risky sector → more negative interaction; ye risk-adjustment ka impact carry karti hai.
- #52-10 Ankrim's error: CAPM expected return ko selection input banana = alpha ka hissa remove ho jata hai; risk-adjusted RETURN use karo, expected return nahi.
- #52-11 Attribution decomposition (final): risk-free + beta premium + (optional) non-diversification premium + net selection + allocation + interaction — additive, theory-consistent.
- #52-12 Beta CAPM-questionable ho tab bhi valid (regression slope); Fama beta pure total-risk — model-free.

## 10 takeaways (engine-facing)
1. Koi bhi outperformance claim risk-adjust karke hi dekho — beta aur diversification dono ke against.
2. Strategy ka "selection edge" beta-leverage ka disguise ho sakta hai — (RB−RF)(β−1) subtract karo.
3. Big sector bets = diversification premium dena padega — concentration cost quantifiable hai.
4. Sector-level beta overall-benchmark-relative rakho, sector-relative nahi.
5. Allocation verdicts risk-free hain (nominal hi sahi), selection/interaction risk-laden — inhi pe adjustment.
6. Interaction term = risk-weight-concentration ka free diagnostic.
7. σ ratio (=Fama beta) ek-ak formula me total-risk capture karta hai — cheap to compute.
8. M2 aur Fama-beta alag answers dete hain — koi bhi ek "the" risk-adjusted return nahi.
9. Nominal +risk-adjusted dono tables side-by-side report karo — flip dikhna hi sabse bada insight hai.
10. Multi-period extension trivial hai per-period linking se — single-period excuse nahi.

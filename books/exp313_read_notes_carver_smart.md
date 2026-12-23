# EXP313 READ NOTES — BOOK 44: carver_smart_portfolios (Robert Carver, "Smart Portfolios", Harriman House 2017)
Full text: books/carver_smart_portfolios_fulltext.txt — 15,522 lines, READ COMPLETE zero-miss (lines 1-15522, pp.1-582 incl. glossary + appendices A-C + reference section).
Scratch: books/exp313_scratch_carver_smart.md (TORCH #44-1..#44-190 + Trade2 takeaways #T1-#T10).

## Book map
- Part One Theory: Ch1 best portfolio (geo mean, no risk-free asset, no currency hedging) / Ch2 uncertainty (bootstrap, Thorp game) / Ch3 optimisation (SR, extreme weights, param uncertainty) / Ch4 risk appetites (4 portfolios + handcrafting + risk weighting) / Ch5 costs (rule of 20, invisible costs, limit orders, order splitting) / Ch6 diversification (birds-in-bush, AHL 2x rule, ETF vs direct breakevens).
- Part Two Creating: Ch7 top-down (nested boxes, core-satellite) / Ch8 asset classes (alternatives 10% cap, multi-asset ETFs, ladders) / Ch9 alternatives (genuine/equity-like/bond-like, gold, contango, P2P) / Ch10 equities across countries (country-first conundrum, EM 25%, region weights, account-size ladders) / Ch11 equities within countries (sectors, small/mid caps, stock selection, ethical) / Ch12 bonds (type/credit/maturity, US vs UK schemes) / Ch13 four worked examples (Sarah/David/Paul/Patricia).
- Part Three Predicting: Ch14 momentum + yield models (multipliers 0.60-1.48, magic numbers, multi-level application) / Ch15 active managers (90% test, multiple testing, Fundsmith fails) + smart beta (Fama-French, VOOV verdict) + robo advisors.
- Part Four Rebalancing: Ch16 theory (No-Trade-Zone, Minimum-Trade-Size, substitution calculus, tax) / Ch17 maintenance (annual review, Patricia full example) / Ch18 repair (6-step plan, Carver's mother case) / Epilogue (4 principles) / Glossary / Appendix A resources / Appendix B cost+σ+corr tables / Appendix C technical (EWMA, bootstrapping, shrinkage, diversification multiplier, magic-number calibration) / Reference.

## Key numbers (evidence-backed)
- geo = arith − 0.5σ²; S&P 1928-2016 arith 8.2/geo 6.2; bonds 2.2/1.8.
- SR 95% CI ±0.5 units (worthless); σ CI bonds ±2% / equities ±5%; corr −0.16..+0.36.
- Safe-asset trap: SR 0.266→0.295 but geo 2.31%→0.86%.
- 22-country optimiser: 15 zero weights, 26% Finland, −2.5%/yr.
- Cost compounding: 1%/yr fee over 60y = −50% final value; rule of 20 (annual = initial/20 + holding).
- 11-stock UK: +0.82% geo benefit vs +0.27% cost (3.03 birds-in-bush); AHL rule ≥2×.
- Min per fund £1,800/$300; equal-weight ETF needs 0.3% fee discount; sector ETF premium ≤0.04%; mid ≤0.2%, small ≤0.35%.
- Momentum/yield multipliers 0.60..1.48; US 50/50: fixed SR 1.081 → relative momentum 1.146 → norm-absolute 1.156.
- No-Trade-Zone = half average weight; min trade max(£250/$150, 0.1%); £5k UK: 4%/yr → 0.025%/yr (~160×).
- Substitution breakevens (table 73): single stock 58%, single sector 48%, single country 34%; multi-level stack 7% PV.
- Fundsmith +1.6%/yr 5y vs required 6.4% (corr 0.85) — FAILS; ~9% no-skill managers pass by luck.
- σ (App B): bonds 6.1%, equities 15.2%, large-cap stock 27%, mid 32%, small 40%, IT industry 39%.
- Corr (App B): same country+industry 0.85; industries 0.75; countries same region 0.56/0.44; regions 0.6/0.75.

## TORCH entries (verbatim)
#44-1 [MOMENT] Book's 3 questions: what to invest in, how much in each, when to change — answered via trade-offs + uncertainty.
#44-2 [FRAME] Smart ≠ technical/simplistic; integrated approach (weights + costs + rebalancing together).
#44-3 [FRAME] Lower expected future returns make costs matter MORE — cost/return ratio explodes.
#44-4 [MOMENT] Bad-forecast graveyard: Fisher 1929 permanent plateau, Dow 36,000, AIG Cassano, Bernanke no-recession.
#44-5 [FRAME] What we probably DON'T know: future average returns (18th-c medicine analogy).
#44-6 [FRAME] What we probably KNOW: similarity (correlation) + risk (σ) — both relatively predictable.
#44-7 [FRAME] What we DEFINITELY know: costs.
#44-8 [MAYBE] Might perhaps know: forecasting returns (risk factors, small-firm, 12m momentum, PE).
#44-9 [MATH] 30,30,−30%: arith mean 10% vs geometric 5.76% — geo = arith − 0.5σ².
#44-10 [MATH] 200,200,−99%: arith 100% vs geo −55.2% — variance drag is brutal.
#44-11 [DATA] S&P 1928-2016: arith 8.2%/geo 6.2%; bonds 2.2%/1.8%.
#44-12 [DECISION] Geometric mean is THE objective — it's what compounds in the account.
#44-13 [FRAME] No risk-free asset exists (inflation kills cash).
#44-14 [DECISION] Currency hedging AVOIDED: no return benefit, higher fees (HKOR 0.38 vs DBKO 0.58), carry costs, less diversification.
#44-15 [MOMENT] Ed Thorp blackjack analogy: investment game = counting cards with UNKNOWN starting deck → assume future looks like past.
#44-16 [FRAME] Uncertainty of the past = bootstrapping alternative histories from the same data.
#44-17 [MATH] 35 cards: mean 95% CI [−0.023%, +0.195%]; 94.2% chance mean > 0.
#44-18 [MATH] Same 35 cards: σ 95% CI [0.24, 0.40] — σ is FAR more certain than mean.
#44-19 [KEY] "You can make better predictions about risk than return" — the book's spine.
#44-20 [MATH] Sharpe Ratio (geometric) = geo mean ÷ std dev; bonds 0.225, S&P 0.315.
#44-21 [DANGER] High correlations + small param differences → optimiser produces EXTREME weights (zero allocations from 0.5% differences).
#44-22 [MATH] Equity weight 95% CI 8%-56% from SR uncertainty alone (SR CI width ~0.5 units).
#44-23 [MATH] Stocks-bonds correlation 95% CI −0.16 to +0.36 — "effectively worthless".
#44-24 [MATH] σ CI much tighter: bonds ±2%, equities ±5%.
#44-25 [MYTH] Optimistic institutional return expectations (5.5% bonds/10% equities surveys) mathematically inconsistent.
#44-26 [DATA] Realistic future returns (Table 9): bonds arith 1.6/geo 1.3/σ 8.27; equities 5.0/3.0/19.80; equal SR 0.15.
#44-27 [MOMENT] PE repricing added ~3.5%/yr over 36 yrs — won't repeat.
#44-28 [FRAME] Assume identical Sharpe ratios going forward — removes the worst optimiser pathology.
#44-29 [FRAME] Max diversification ≈ free: with equal SR+risk, adding assets lowers σ → raises geo + SR. "Diversification is not just a free lunch, it's the only thing on the menu!"
#44-30 [DATA] Bond-equity correlation 0.05 — bonds genuinely diversify.
#44-31 [DATA] Portfolio curves: risk minimised ~20-25% equities (NOT 0%); max SR ~60/40 bonds/equities.
#44-32 [DATA] Max SR 60/40: 4.1% geo vs 6.2% all-equity — but 60/40 loses money in only 11% of 20-yr periods vs 24.7% all-equity.
#44-33 [PORTFOLIO] Four canonical portfolios: Max GM (80/20, 3.0%/16%/0.19), Max SR (32/68, 2.3%/8.7%/0.266), Compromise (60/40, 2.9%/12.5%/0.229), Borrower (leveraged Max SR).
#44-34 [MATH] $1,000 → median $1,850 (Max GM) after 20 yrs; 5% range [$520, $5,650].
#44-35 [FRAME] Investor types: Ultra safe / Careful / Average / Brave / Borrower.
#44-36 [FRAME] Ultra safe = cash + Max SR mix (69% Max SR + 31% cash beats 72% bonds + 28% cash at 6% target).
#44-37 [MOMENT] Risky cash: T-bills σ 3.7%, corr bonds 0.49, equities 0.08 — 100% cash still σ 3.7%. No place to hide.
#44-38 [KEY] Nobody should hold 100% equities: Max GM = same geo return, less risk.
#44-39 [DANGER] THE SAFE-ASSET TRAP: swapping 10yr bond for safer bond (σ 2.07, SR 0.18>0.15) in max-SR portfolio → SR rises 0.295 but geo COLLAPSES 2.31%→0.86%.
#44-40 [RULE] Low-risk low-return assets should be avoided by Sharpe maximisers who can't leverage.
#44-41 [RULE] Avoid short-maturity bonds (duration ≥ 5 minimum); push bond σ up via corp/EM bonds, or leverage.
#44-42 [DANGER] Leveraged ETF daily reset decay: 2x S&P +5%−4.76% = −0.5%; SSO fee 0.92%; counterparty risk — avoid entirely.
#44-43 [METHOD] RISK WEIGHTING: normalise all assets to same σ, equal risk weights, cash weight = risk weight × (target σ ÷ asset σ) × normalising factor.
#44-44 [EXAMPLE] Portfolio 8: σ 8/8/12% → cash weights 37.5/37.5/25%.
#44-45 [METHOD] HANDCRAFTING: group by correlation, equal weights between groups and within groups.
#44-46 [VALIDATION] 3-asset handcrafted (25/25/50) matches optimiser: SR 0.710 vs 0.713.
#44-47 [WHY] Equal weights are max-SR when all equal: geo = arith − 0.5σ²; diversification lowers σ → raises geo.
#44-48 [KEY] Handcrafting uses NO mean estimates — no data harmed.
#44-49 [MOMENT] 22-country experiment: optimiser gave 15 zero weights + 26% Finland, underperformed by 2.5%/yr.
#44-50 [DATA] Handcrafted ≈ equal ≈ market cap within noise (geo 7.3-8.1%, SR 0.44-0.55).
#44-51 [MOMENT] Embarrassment: handcrafted lagged market cap ~15% in 12 months post-tech-boom — tolerance needed.
#44-52 [RULE] Deviate from equal weights only: (1) group-size mismatch, (2) embarrassment vs market cap, (3) cost differences, (4) "risky risk" assets (negative skew/fat tails).
#44-53 [QUOTE] Markowitz 50/50 regret-minimisation thinking.
#44-54 [COST] 5% return + 2% fee = 40% of profits eaten. Costs matter more as returns fall.
#44-55 [MATH] Compounding: 0.1% cost over 60 yrs = −6% final value; 0.5% = −25%; 1% = −50%.
#44-56 [FRAME] Visible costs: brokerage $1-15 US / £6-20 UK; UK stamp duty 0.5%; PTM levy £1; mgmt fees 0.03%-2%; perf fees 10-20%.
#44-57 [FRAME] INVISIBLE costs: execution (spread + market impact) + trading inside funds. Retail pays spread only; institutions add impact (GE: 0.05% + 0.3%).
#44-58 [STORY] Chris the Churner vs Steady Eddie fund.
#44-59 [DATA] Passive fund internal trading ~10% turnover/yr → ~0.04% US / 0.1% UK.
#44-60 [METHOD] ETF trading-cost estimation: benchmark return − ETF performance − expense ratio.
#44-61 [FRAME] Synthetic/ETN funds still bear underlying costs via swap + counterparty risk.
#44-62 [RULE] RULE OF 20: total annual cost = (initial cost ÷ 20) + holding cost. (30-yr horizon @ 3% discount; 20yr→15, 10yr→8.5, 5yr→4.5.)
#44-63 [MOMENT] Minimum-fee tyranny: UK £6 min on £500 trade = 1.2%.
#44-64 [BREAKEVEN] VWRL vs VEVE+AUEM split: below £2,000 single fund wins; above, split wins (2× minimum commission).
#44-65 [METHOD] GET PAID THE SPREAD: limit orders; worked example — unfilled 20 days with perfect 10%/yr foresight still beats paying offer; set 20¢ damage limit.
#44-66 [METHOD] TRADE MORE SLOWLY: order splitting/smoothing — 10× £1,000 orders over 2 weeks in illiquid small cap saves ~0.46%+.
#44-67 [RULE] Institutions should allow weeks-months for rebalances, not 1 day.
#44-68 [KEY] Diversification benefit by correlation: corr 0.8 same-industry >10 stocks little benefit; need new industries (corr 0.75, max ~11 GICS), then countries, then regions.
#44-69 [MATH] 11-stock UK example: 1 share geo 1.36% vs 11 shares 2.18% = +0.82% benefit vs +0.27% cost = 3.03 birds-in-bush per bird-in-hand.
#44-70 [RULE] AHL RULE: uncertain benefit must be ≥2× the certain cost.
#44-71 [MATH] Breakeven correlation 0.915-0.925 — diversification clearly worth it within equities.
#44-72 [RULE] Sharpe-vs-geo decision rule: after asset allocation, maximise GEOMETRIC mean (don't trade return for tiny SR gains).
#44-73 [BREAKEVEN] ETF vs direct shares: direct cheaper only above $325k S&P500 / £750k FTSE100 / $15k Canada TSX60.
#44-74 [QUOTE] "Crazy to think you can replicate an ETF manager more cheaply."
#44-75 [COST] Admin/opportunity cost caveat: $200/day × 2 days = 0.4%/yr on $100k.
#44-76 [METHOD] Index weighting theory: handcrafted ≥ equal ≥ market cap (margins tiny for diversified indices).
#44-77 [EXAMPLE] TSX60 Canada: 10 sectors × equal; Valeant 10% single-stock sector shows cap-weight pathology.
#44-78 [RULE] Equal-weight ETF only if ≥0.3% cheaper fee than market-cap (HOPELESS at 0.5% + 0.4% internal).
#44-79 [RULE] Capped indices (25/50, 10/40) for EM concentration only if cheaper (Brazil EWZ 0.48% < DBBR 0.6% = buy).
#44-80 [METHOD] Partial index buying: ≥1 stock per sector (11 sectors), pick LARGEST market cap per sector (min tracking error).
#44-81 [DATA] S&P500 1/sector geo 2.18% vs full 2.23% — tiny loss for massive cost saving.
#44-82 [THRESHOLD] Per-sector thresholds: $22k/$44k/$66k for 1/2/3 per sector; never < $2,000 per share.
#44-83 [RULE] Never drop countries/regions/asset classes when trimming.
#44-84 [FRAME] Below breakeven → market-cap ETF; above → handcrafted sectors + largest stocks first.
#44-85 [MATH] Minimum per FUND: $300 or £1,800 (at $1/£6 fees) — scale pro-rata with fee.
#44-86 [FRAME] Top-down vs bottom-up: bottom-up = accidental allocation; top-down forces diversification, isolated decisions, limits hubris (Japanese autos example).
#44-87 [METAPHOR] Nested boxes / Russian dolls; risk weights normal font, cash weights bold.
#44-88 [METHOD] Extra-exposure algebra: IAGG/EMAG example — solve Y×12%+Z=25%, Y+Z=70% → Y=51%, Z=19%.
#44-89 [FRAME] Core-satellite: passive core + active satellite OK only AFTER top-down allocation done.
#44-90 [TAXONOMY] Alternatives split: equity-like / bond-like / GENUINE (2008 crisis lesson — most "uncorrelated" funds were equity-like).
#44-91 [RISK APPETITE] Average = ≤30% risk in bonds; Brave = ≤10% bonds; Ultra safe/Careful = no bond limit.
#44-92 [DATA] Asset σ: bonds ~6%, equities ~15%, genuine alternatives ~15% (overestimate safer).
#44-93 [RULE] Alternatives cap 10% (range 0-25%, NEVER >25%): unpredictable risk, higher costs, smaller market, embarrassment, discomfort.
#44-94 [GENUINE] Insurance-like = negative expected return, worth it like home insurance: gold, long vol (puts overpriced), tail-protect, short-biased, insurance currencies CHF/JPY/USD (negative carry).
#44-95 [GENUINE] Standalone = positive expected return: managed futures/CTAs (AHL bias disclosed), global macro (Quantum/Paulson).
#44-96 [EQUITY-LIKE] 2008 test: "ask a hedge fund manager how they did in 2008. If they lost money they're probably running an equity-like strategy."
#44-97 [EQUITY-LIKE] PE/VC, real estate, commodities (ex-precious), most HF strategies (equity neutral, FI relative value, FX carry, vol selling — all leveraged).
#44-98 [COMMODITY] USO made 7% while WTI rose 40% in 2016 — contango drag; most markets in contango most of the time.
#44-99 [COMMODITY] Gold barely suffers contango (cheap storage + interest on cash cancels).
#44-100 [P2P] Peer-to-peer lending: UK rates 4.5% vs HYLD junk ETF >5% — Carver prefers lending to 1,000 global companies vs 100 random strangers. Need premium over junk.
#44-101 [GOLD] Max sensible gold: ~8% cash weight (10% risk × ~0.8); populist 25% is too much for an insurance-like asset.
#44-102 [MIN] Alternatives ladder: <£30k/$5k no alts; ≥£30k/$5k genuine only; ≥£130k/$22k all three subcategories.
#44-103 [SINGLE] Small account fallbacks: <$1,700 genuine → all gold IAU; <$2,000 equity-like → GQRE global property; <$1,600 bond-like → IGF infrastructure; UK: SGLN gold / CMFP commodities / XSGI infra.
#44-104 [COUNTRIES] 50,000 listed firms; MSCI ACWI = 46 countries (23 EM); GICS 11 sectors.
#44-105 [CONUNDRUM] Country vs sector grouping: country concentration more dangerous (US >50% of global index; financials largest sector only 16%) → allocate countries FIRST, sectors second.
#44-106 [WEIGHT] EM equities: 25% risk weight (cash 17%) vs market-cap 14%; NEVER above 40% EM.
#44-107 [REGIONS] Developed: equal thirds NA/EMEA/Asia-Pacific. NA = 80% US / 20% Canada.
#44-108 [REGIONS] EM: Asia 40%, Latin America 30%, EMEA 30% (compromise vs equal because China's size; market cap Asia ~71%).
#44-109 [LADDER UK] £515k+ full decomposition → £82-515k → £36-82k → £33-36k (EIMI single EM) → £11-33k (p39 + EIMI) → £1.8-11k VWRL single fund.
#44-110 [LADDER US] $86k+ full → $28-86k → $5.7-28k → $1.75-5.7k (p35) → $300-1.75k single fund VT.
#44-111 [SECTORS] Intra-sector correlations NOT equal: IT-utilities 0.19, staples-healthcare 0.91 — but herding adds little; equal risk weights across 11 sectors accepted.
#44-112 [DATA] US market cap sectors: tech 20%, financials 16%, utilities 3%; equal risk = 9.1% each.
#44-113 [DATA] Sector allocation benefit ~0.04%/yr (Canada, extreme concentration); lower in US.
#44-114 [RULE] Avoid sector ETFs unless fee premium ≤0.04% over country ETF (US Spiders 0.14% vs IVV 0.07% = 7bp too expensive).
#44-115 [MIXED] Mixed approach: individual shares in home market + country ETFs abroad; Carver owns zero overseas-listed shares.
#44-116 [SMALLCAP] Small caps: higher risk → expect higher geo return. Mid +0.2%/small +0.35% net benefit thresholds; SCHM/SCHA at 0.06% worth buying; UK Lyxor FTSE250 0.35% too high.
#44-117 [CAPS] Max 20% mid + 20% small cap, 60% large (portfolio 50); equal-weight-all = 44% small = too scary.
#44-118 [STOCKS] One stock per sector is enough (few bp loss); 11, 22, 33 stocks — never unbalanced (extra in some sectors only).
#44-119 [RULE] Minimum $2,000/£12,000 per additional stock per sector; totals 2×$2k×11=$44k / 2×£12k×11=£264k.
#44-120 [SELECTION] Minimise embarrassment: buy LARGEST market-cap stock per sector, then 2nd, 3rd...
#44-121 [ETHICS] Ethical screens: no clear performance evidence; main effect = less diversification. Table 42: removing ≤5 of 11 sectors barely moves geo (2.59→2.50%); 2 sectors left = 2.27%, 1 sector = 1.88%.
#44-122 [BONDS] Bond market larger than equity (60% vs 30% of listed assets) but <700 books vs >7,000.
#44-123 [BOND TYPE] Maturity: longer = higher yield + higher risk; assume same risk-adjusted return. Duration <4 = cause for concern. Skip maturity as allocation dimension (high corr, ETFs already diversified).
#44-124 [BOND CREDIT] Hierarchy: gov't local currency > agencies/munis > IG corporate > junk. ~90% IG / 10% junk by cash weight (risk weight higher).
#44-125 [BOND FX] EM bonds issued in USD/EUR: safer currency but can't print to repay — crisis risk.
#44-126 [BOND INDEX] Global Agg: ~40% US; duration ~6.9 in Carver's portfolio 58.
#44-127 [BOND ACCESS] Direct bond investing = fragmented venues, large minimums, maturity rebalancing hassle → ETFs for everyone but the biggest.
#44-128 [BOND ALLOC] Ideal order: EM/DM → regions → countries → type → maturity → credit → backing (theory; reality limited by fund availability).
#44-129 [BOND EM] EM bonds: 25% risk weight (cash 20.5% at σ 8 vs 6); never >40%; crisis = riskier AND more equity-correlated → own less.
#44-130 [BOND REGIONS] US investor regions: 35% Americas / 25% Asia / 40% Europe (theory); UK adds UK bucket: 33/21/25/21.
#44-131 [BOND TYPE] Developed: 90% normal / 10% inflation-linked (inflation-linked = insurance-like, negative expected return). EM: 50% normal / 40% foreign-currency / 10% inflation.
#44-132 [BOND CREDIT] Gov't 40% / corp 30% / junk 30% — compromise between equal weight and market cap, avoiding low-risk gov't over-weight.
#44-133 [BOND US] US has US-only focus; UK has wider international range but fewer niches — two different schemes.
#44-134 [EXAMPLES] 4 worked examples: Sarah ($1bn endowment, brave, 20% alts via HF skill), David (£500k, average, compromise), Paul ($40k, ultra safe: $10k savings + $30k max-SR), Patricia (£50k, brave, max GM).
#44-135 [GOVERNANCE] Sarah's conscious deviation: US raised to ~30% risk (40% of NA × 90%) — "smarter to make decisions consciously using top-down, rather than arbitrary".
#44-136 [INSTITUTION] Sarah's stock rules: min position $100k, max 5 stocks/sector, min market cap $100m → 55 US stocks (5×11 sectors).
#44-137 [PART 3] Predicting returns: backtrack from "impossible" — simple systematic models reduce uncertainty of the past; human prophecy discouraged ("teenage daughter's boyfriends" — happens anyway, do it safely).
#44-138 [STORY] Bond-bears 2010-2016: predicted rate rises for 6 years; 10yr bonds +20%; "several tons of egg on their face". Markets priced the rise in already.
#44-139 [KEY] Not enough to predict the future — must predict BETTER THAN THE MARKET.
#44-140 [MATH] Momentum conditioning: SR distribution high-momentum vs low-momentum barely overlaps → conditional adjustment helps.
#44-141 [RISK FACTORS] Extra return = compensation for extra risk; beta, momentum, value/yield factors.
#44-142 [MODEL] Momentum model: trailing 12m total return ÷ σ = trailing SR → Table 46 multipliers −1.0→0.60 ... +1.0→1.48; multiply weights, then normalise.
#44-143 [MODEL] Relative vs absolute momentum: relative always fully invested (normalise to 100%); absolute holds cash when assets falling (normalise only if >100%).
#44-144 [DATA] US 50/50 test: fixed 6.67%/SR 1.081; relative momentum 7.68%/1.146; absolute 7.25%/1.154; norm-absolute 7.75%/1.156 (needs leverage).
#44-145 [DECISION] Asset allocation: use RELATIVE momentum only; absolute cuts geo too much; yield model fails across asset classes (60 years bond-yield dominance, regime shifts 1929/1955 unpredictable).
#44-146 [MODEL] Yield model: dividend yield (or YTM) ÷ σ = yield SR; difference vs MEDIAN (not mean — robust) → Table 47 multipliers ±0.10 → 0.60..1.48; always relative.
#44-147 [COMBINE] Multiple models: multiply multipliers, take Nth root (geometric mean of factors).
#44-148 [MULTI-LEVEL] Run models separately per group at every level: asset classes (momentum only), regions, countries, sectors (momentum+yield), stocks (yield selection), bonds (momentum+YTM).
#44-149 [AGGREGATE] Group SR = weighted average of member SRs using starting risk weights.
#44-150 [SELECTION] Selection beats weighting when: many similar assets. Stock picking: dividend-yield RANKING (choose highest yield, then 2nd...) held equal-weight; don't use momentum for both weighting AND selection.
#44-151 [TRAP] High dividend yield = danger signal (price crashed); filters: yield <10%, PE <12, fwd EPS growth >1, PB <1.5, div cover >1.2, gearing <0.5 (ex-banks).
#44-152 [SMALLCAP MIX] 5 stocks/sector: 3 highest-yield large cap (60%) + 1 mid (20%) + 1 small (20%); 10 stocks: 6/2/2.
#44-153 [DIY FORECAST] No model? Forecast SR or score −20..+20 vs median → Table 60 factors (±0.50 → 0.65/1.35); always relative + normalise.
#44-154 [ACTIVISTS] 90% significance test: Fundsmith +1.6%/yr over 5 yrs FAILS (need 6.4% at corr 0.85); Buffett +12%/yr over ~50 yrs passes trivially. Table 61 thresholds; bond funds: multiply diff by 2.5.
#44-155 [LUCK] Multiple-testing problem: ~9% of NO-SKILL managers pass the 90% test with short track records; even 20 yrs ~5%.
#44-156 [ROBOS] Robo advisors: 0.25-0.75% fees, flawed allocations found (100% equity "risky", zero equity "safe" — both wrong), human meddling unverifiable; only Schwab free.
#44-157 [SMART BETA] Fama-French 2012: value (PB) works only in small/mid caps (large cap cheapest 4.67% < average 4.87%); momentum works at ALL sizes (large +2.07%/yr). VOOV value fund needs to be 0.46% CHEAPER — it's 0.1% dearer. Avoid.
#44-158 [REBALANCE] No-Trade-Zone = half the average portfolio weight (100%/N ÷ 2); Minimum-Trade-Size = max(£250/$150, 0.1% of portfolio); trade to the EDGE of the zone, never the middle.
#44-159 [COST MATH] Naive monthly rebalancing £5k UK 3-asset: ~4%/yr costs → No-Trade-Zone: 0.043% → +min-trade: 0.025% — under 1/100th.
#44-160 [TURNOVER] Baseline drift turnover ~20%/yr; +varying vol higher; +correlations higher; momentum model ~160%/yr (countries yield 40→130%).
#44-161 [MOMENTUM COST] Momentum model adds ~1%/yr return but ~0.6%/yr cost on £5k → skip below £10k/$2k portfolio. Yield model skip below £7,500/$1,500.
#44-162 [FREQUENCY] Retail: annual rebalance adequate (mid-year month, not tax-year-end crowd); institutions daily/weekly checks fine — zone makes frequency costless.
#44-163 [SUBSTITUTION] Substitution benefit: 20 × annual benefit vs initial cost + tax. Yield-rank swap: yield pickup ÷ 5 (uncertainty) × 20; breakeven pickup <0.05% → check yields only every 6-12 months.
#44-164 [TAKEOVER] Same-sector takeover (Costco→Walmart): no action. Cross-sector (→eBay): sell, buy sector replacement; benefit 0.05%/yr per reallocated proportion × 20.
#44-165 [NEW FUNDS] Diversification substitutions table 73: single stock → global MC = 58% breakeven; single sector 48%; single country 34%; global→DEV/EM 4.8%; +regions 1%; +countries 1.2%. Multi-level stack: 0.35%/yr = 7% PV.
#44-166 [FEE SWITCH] Switch formula: total benefit = 20×(cost_old − cost_new) + 20×diversification benefit; compare to initial trading cost. Example: AUNZ split wins at $12 vs $4 until new fund fee 0.2% avg flips it negative.
#44-167 [TAX RULES] Net gains vs losses; use annual exemption; never let tax tail wag investment dog; NEVER do reweighting trades that crystallise CGT; consider tax in substitution calculus.
#44-168 [TAX SPLIT] Volatile high-yield assets inside tax shelters; bonds/cash outside; split positions to sell gains from tax-free acct, losses from taxable; split across spouses for double allowances.
#44-169 [MAINTENANCE] Annual review: newer/cheaper funds, active-fund re-test, yield-rank check; react immediately to takeovers/bankruptcies/delistings (avoid funds <$500m US / £100m UK — delist risk).
#44-170 [MAINTENANCE ORDER] Tax-aware maintenance: (1) loss-making/tax-free sales, (2) profitable substitution sales up to allowance, (3) reweighting sales within allowance, (4) fund tax-free accounts to max, (5) buys in tax-free first (volatile/high-yield), taxable last (bonds).
#44-171 [REPAIR 6-STEP] Portfolio repair: P1 emergency diversification (single stock → 58% breakeven!), P2 cut costs (active→passive ≥1%/yr), P3 asset allocation, P4 EM/DM/regions/countries, P5 sectors/bond types, P6 individual shares.
#44-172 [REPAIR PRINCIPLE] "Know where you are going" — decide final portfolio first, don't retrace steps (Apple bought back at the end); multiple diversification levels stack benefits.
#44-173 [REPAIR CASE] Carver's mother £100k: fees £302/yr, Barratt 6.5%, UK-heavy; sold IWDP→SGLN, IKOR/IRV→AEEM, XMEU→IAPD, 4 UK stocks + IUS→ISF/IAPD/UC24/IVV, bond rebuild; final: +0.3%/yr expected vs +0.032%/yr costs (~10×).
#44-174 [EPILOGUE] 4 principles: don't try to predict the future; diversify diversify diversify; cut costs; stick to your guns (consistent allocation > right allocation; arbitrary change definitely wrong).
#44-175 [GLOSSARY] Execution cost = spread cost + market impact; ETF performance = benchmark − holding cost.
#44-176 [APPENDIX B] σ table: bonds 6.1%, equities 15.2%, individual large cap 27%, mid 32%, small 40%, industry 25%, country 22.2%, region 17.5%; IT industry 39% (highest), staples 16% (lowest).
#44-177 [APPENDIX B] Correlations: individual equities same country+industry 0.85; industries same country 0.75; countries same region 0.56 dev / 0.44 EM; regions 0.6 dev / 0.75 EM; all dev vs EM 0.7.
#44-178 [APPENDIX B] Bonds: same type diff maturity 0.90; same type diff credit 0.8; same credit diff type 0.7; countries same region 0.56.
#44-179 [APPENDIX C] EWMA vol: A=0.0054 daily / 0.026 weekly / 0.11 monthly; annualise daily ×√256=16; use ~1yr of data.
#44-180 [APPENDIX C] Geometric SR ≈ arithmetic SR − 0.5σ; geo mean approx overestimates for fat-tailed negative-skew distributions.
#44-181 [APPENDIX C] Median final-portfolio-value defence of geometric mean: mean favours all-equity (265% vs 232%) but medians identical (184%) — Carver eats median returns.
#44-182 [APPENDIX C] Sampling distribution of σ: stdev ≈ 0.72×σ̂/√n; means: σ̂/√n; correlations: Fisher transform.
#44-183 [APPENDIX C] Bootstrapped optimisation: average of per-history weights; auto-corrects to equal weight when no signal; constraints awkward; black box.
#44-184 [APPENDIX C] Shrinkage: blend prior+estimate; recommended 0.9 for SR, 0.5 for correlations; Black-Litterman inversion for priors.
#44-185 [APPENDIX C] Diversification multiplier: 1/√(w'ρw) per group — larger/lower-corr groups deserve more weight; renormalise.
#44-186 [APPENDIX C] Magic number calibration: forecast variable's median |value| = 1 magic number; cap ±2 magic numbers → multipliers 0.6..1.48 (trailing SR example: median |SR| = 0.48).
#44-187 [APPENDIX C] Up-front stock models: dividend discount / Gordon growth / closed-end fund discount-to-NAV (Dolphin Capital 135% example); rule of 5 for uncertainty; qualitative: score /10 across 8 factors, min swap gap = 10% of max score (8 of 80) — a no-trade-zone for scores.
#44-188 [REFERENCE] Investor types summary: Ultra safe (cash+MaxSR), Careful (MaxSR), Average (compromise, ≤30% bonds), Brave (maxGM, ≤10% bonds), Borrower (leveraged MaxSR).
#44-189 [REFERENCE] ETF chooser checklist: acc vs dist, no currency hedge, lowest fee, no leverage/inverse/ETN/synthetic, AUM >$500m/£100m, no big premium, sector-ETF 0.04% rule, mid 0.2%/small 0.35% rules, equal-weight 0.3% rule, capped 0.1% rule, factor funds per table 65.
#44-190 [REFERENCE] Rebalancing reference: min trade £250/$150 (<£250k/$150k), 0.1% (mid), £25k/$50k floor (>£25m/$50m); model minimums: momentum £10k/$2k, yield £7.5k/$1.5k.

## Trade2 takeaways
#T1 Geometric mean = arithmetic − 0.5σ²: cutting σ at constant SR raises compounded return — Trade2's diversification/buffer logic has a mathematical floor, not just intuition.
#T2 Predict risk and correlation, never returns: SR 95% CI ±0.5 units is worthless; σ CI much tighter. Trade2 confidence should attach to vol/corr estimates, never to return forecasts.
#T3 Parameter uncertainty → optimiser extreme weights (equity 8-56% CI; Finland 26% + 15 zeros). Handcraft antidote: group by correlation, equal weights in/between groups. Trade2 allocations should never be optimiser-fragile.
#T4 The safe-asset trap: adding a "safer" asset can raise SR (0.266→0.295) while collapsing geo return (2.31%→0.86%). Low-risk low-return legs poison unleveraged Sharpe-maximisers — avoid short-maturity/low-vol dead weight.
#T5 Rule of 20 + AHL birds-in-bush: benefit must be ≥2× certain cost; convert one-off costs to annual (÷20) and uncertain annual benefits to upfront (×20, ÷5 for uncertainty). Direct template for Trade2's cost/benefit gating of parameter changes.
#T6 No-Trade-Zone (half average weight) + Minimum-Trade-Size (max of £250/$150 floor, 0.1% of book) cut rebalancing costs ~160× (4%→0.025%). Direct analogue: Trade2's 10%-of-average-exposure buffer has a sibling — formalise zone + min-trade to kill churn.
#T7 Momentum multipliers 0.60-1.48 around 1.0 (trailing 12m SR, capped ±2 magic numbers): modest, uncertainty-calibrated tilts — never liquidate (Bill's 95% cash). Trade2 signal conviction should shift weights, not flip regimes.
#T8 Yield/value model works BETWEEN similar assets, fails ACROSS asset classes (60-yr bond yield dominance, regime shifts). Analogue: Trade2 intra-universe relative signals > cross-asset absolute predictions.
#T9 Multiple-testing: ~9% of zero-skill managers pass a 90% significance test; Fundsmith's +1.6%/yr over 5y fails. Trade2 backtest winners need the same bar: longer track records + adjustment for how many variants were tried.
#T10 Stick to your guns: consistent allocation beats "right" allocation; arbitrary unstructured change is definitely wrong. Baseline LOCKED 22t +5,731.07 / 77.3% / −17.19 stays the anchor; all changes enter via costed, staged, committed experiments.

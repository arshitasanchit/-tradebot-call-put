# EXP313 READ NOTES — BOOK 42: Greg Gliner, "Global Macro Trading" (Wiley/Bloomberg Press, 2014)
# File: gliner_global_macro_fulltext.txt | 11,182 lines | 562,462 bytes | 462 pages
# Read COMPLETE zero-miss this session. TORCH scratch: exp313_scratch_gliner.md (#42-1..#42-130)

## BOOK MAP (12 chapters + appendix)
- Ch1 Global macro landscape (discretionary/systematic/HFT/CTA; return profile, crisis alpha)
- Ch2 Trading process, sizing, monitoring (N sizing, 2N stops, R/R, VaR ladder, stress tests, blotter, trend attribution)
- Ch3 Back-tests, queries, analogs (small-N queries, 180-day analog correlation)
- Ch4 Four product groups + correlations (risk-on/off, falling-market corr asymmetry)
- Ch5 Technical analysis (charts, MAs, Bollinger, H&S, triangles, oscillators, Elliott, parabolics, seasonals, cycles, crowd psychology)
- Ch6 Systematic trading (AQR framework: value/trend/carry/fundamentals; risk premia table; risk parity)
- Ch7 FX (USD dominance, regimes, valuation battery, carry-to-risk table)
- Ch8 Equities (indices, ETFs/ADRs, VIX, variance/dividend swaps, valuation battery, cross-asset signals)
- Ch9 Fixed income (money markets, TIPS, ED futures, swaps, OIS, Treasury futures, curve trades, CDS, sovereign credit)
- Ch10 Commodities (energy/oil/gas, precious metals, industrial metals, agriculture; supply/demand/stocks)
- Ch11 Central banks (mandates, tools, trinity, QE/Twist, communication, Fed/ECB/BOE/SNB, Black Wednesday, crisis appendix)
- Ch12 Economic data releases + demographics (GDP/CPI/NFP, BOP, fiscal, PMI, dependency ratio lifecycle)

## ENTRIES

#42-1 Global macro landscape: discretionary vs systematic vs HFT vs CTA; Tudor/AQR/Bridgewater lineage. Barclays Global Macro Index 2002-2012: ~10% ann vs S&P 2%, NEGATIVE correlation in stress → macro = crisis alpha source.
#42-2 Position sizing > entry selection. Turtle N = 20-day EMA of true range; unit risk = 25bps; 2N stop.
#42-3 2N stop = 2.3% daily stop-out probability (1-in-43.5 days) — volatility-adjusted stops trade off noise-exit vs conviction-decay. Trade2 parallel: our ATR-based stops.
#42-4 1:3 risk/reward minimum makes 40% win-rate profitable: 0.40×75 + 0.60×(−25) = +15bps expected edge. Edge math is explicit, not vibes.
#42-5 Correlation awareness at entry: long SPX + long copper = double risk-on exposure — one bet wearing two hats.
#42-6 Gap risk: Cyprus bank closure — overnight gaps make stops theoretical. Sizing must assume stop slippage.
#42-7 Thematic (conviction-but-crowded) trades get SMALL size: JGB shorts were right for years and still lost via negative carry. Right thesis ≠ right timing ≠ right carry.
#42-8 Nonlinear risk utilization: incremental VaR ladder — book up 5% → VaR 6%, up 10% → 7%; down 2.5% → 4%, down 5% → 3%. Risk budget scales with P&L, asymmetric up/down. New year resets to 0.
#42-9 Fortune's Formula/Thorp lineage behind utilization: bet size = edge/odds, not linear in conviction.
#42-10 Stress testing protocol: 500-day worst-5-days + replay historical crisis days (Table 2.1 crisis list 1973-2011). Book-level, not position-level.
#42-11 Monitoring blotter: strategy × product × duration × conviction 0-10. Conviction-bias detection: money made on LOW-conviction but losses on HIGH-conviction = confirmation bias alarm.
#42-12 P&L attribution by asset-class × duration grid with Sharpe per cell (Table 2.2) — kill or shrink what the grid says is dead.
#42-13 Trend attribution via short+long MA sign matrix (Table 2.3): trend 64% of days +9.8%; trend-REVERSAL 15% of days −2.2% → cut before the reversal quadrant, don't wait for confirmation.
#42-14 Queries: small-N event studies (BoE QE example: 6 observations) with avg return + up/down% + stdev per horizon. Useful but false positives common — cut fast on query trades.
#42-15 Analogs: freeze 180-day period, correlate vs history; DXY 2011 → 2008 analog at 79% corr, both rallied. Act on 85%+ correlation on extension.
#42-16 Four product groups: FX/equities/FI/commodities. Cross-links: CAD-WTI ~80%, copper-CLP ~90%. "Copper has a PhD in Economics."
#42-17 Correlation asymmetry: falling markets correlate MORE than rising markets. Crisis correlation regime breaks diversification exactly when needed.
#42-18 EMH/random-walk objection vs self-fulfilling-prophecy defense of technicals — both partially true; discipline + entry/exit + risk/reward are the real value of technicals.
#42-19 Chart toolkit: line/bar/candle/point-and-figure (10×3 box), log scale for long horizons. Volume + open interest confirm; CFTC positioning as contrarian-ish data (2013 gold net-long 10yr low before fall).
#42-20 Moving averages 50/200 crossovers; EWMA preferred. Bollinger 20-day ±2σ.
#42-21 H&S reversal: volume signature left-shoulder>head>right-shoulder; 3% neckline break per Edwards-Magee; ~18-month formation.
#42-22 Triangles: broadening top = reversal (Nasdaq Aug 2011). Oscillators: MACD 12/26/9, RSI 14 70/30, stochastics %K/%D — sideways-only warning.
#42-23 Elliott Wave rules (unbreakable): wave 3 never shortest, wave 2 never below wave 1 start, wave 4 never overlaps wave 1. Failed fifth/truncation = reversal signal. Zigzag 5-3-5, flat 3-3-5, triangle in 4th position.
#42-24 Fibonacci 23.6/38.2/61.8/76.4; 61.8 golden. Parabolics (silver 1980, Nikkei 1989, Nasdaq 2000, gold): mean reversion is WHEN not IF.
#42-25 Seasonality: corn March/Dec best, June/July worst (59% down); election-year equity seasonality.
#42-26 Cycles: Kondratiev ~50y, Kuznets 10-20y investment, Juglar 7-11y fixed capital, Kitchin 3-4y inventory.
#42-27 Crowd psychology tops: IPO timing signal (Glencore May 2011 near CRB top; GS 1999; Blackstone June 2007); magazine covers (Time Sept 14 1987 bullish → Black Monday Oct 19).
#42-28 Systematic framework (AQR/Asness): assets × strategies (value/trend/carry/fundamentals) × factors × risk factors, Σ=100%. Back-test factor-by-factor.
#42-29 Value: P/B, P/E, FCF yield. Buffett's Alpha finding: low-beta + quality = the actual alpha; SMB/HMB factors weak t-stats.
#42-30 FX value: PPP + terms of trade. Meese-Rogoff 1983: PPP fails short-run out-of-sample; works long-run only.
#42-31 Trend: Erb-Harvey 0.55 Sharpe 1yr-momentum commodities 1982-2004. Trend worst in FI, decaying in FX since 1990s.
#42-32 Trend × value interaction: when SHORT-term trend opposes LONG-term trend, value+trend align → increase sizing. Trend and value negatively correlated — diversifier pair.
#42-33 Carry = short crash risk. FX carry drawdowns: Oct 1987 −11%, Oct 1998 −12%, Oct 2008 −11%. All October. All sudden.
#42-34 LIBOR−OIS spread decomposes funding stress from rate expectations — carry math should use OIS differential, not LIBOR.
#42-35 Commodity carry = curve shape (contango/backwardation). Equity carry = net buyback-adjusted dividend yield — best ex-ante equity measure per Ilmanen.
#42-36 Carry-to-risk ratio (carry/vol) for pair selection, Table 7.6: EUR/RUB 1.00x, GBP/RUB 0.83x, USD/BRL 0.51x best; NZD/JPY 0.17x worst. Rank by carry-per-unit-vol, not absolute carry.
#42-37 Risk premia map (Table 6.1): FX carry/PPP; equity div yield/B-P; FI carry+rolldown/real-rates RV; commodity curve carry/mean-reversion.
#42-38 Risk parity: 60/40 = 90% of RISK in equities; benchmark problem. Dynamic vol-targeted RP + TIPS/commodities inflation overlay.
#42-39 FX structure: USD 85% of transactions, 60%+ of CB reserves; DXY basket EUR 57.6%. Forwards/NDFs (RMB 60-80% speculative).
#42-40 Currency regimes taxonomy: fixed (HKD/DKK/AED), floating-frequent-intervention (JPY/BRL/CNY/CHF), free-float (USD/EUR/GBP/AUD/NZD/CAD). Regime determines which valuation tools work.
#42-41 HKD peg history 1863-2005: silver→GBP→USD, 7.80→7.75-7.85 band. Pegs survive until macro fundamentals vs peg currency diverge too far.
#42-42 BRL intervention playbook 2009-2013: IOF tax timeline; 20%+ depreciation May 2012 despite interventions — intervention can slow, not stop, fundamentals.
#42-43 FX valuation battery: equity-index performance (Bovespa-BRL 80%+), earnings revisions, 5y CDS vs currency (Mexico ~75% corr), 3M risk-reversal put-skew, current-account 3yr forecast change > level, TWI.
#42-44 Forecast-revision alpha: GDP forecast 2.9%→3.2% revision beats consensus baked-in — revision DIRECTION is the signal, not level.
#42-45 Export-partner growth: Australia top-5 = 65% of exports, China 40.7% — HSBC PMI preferred China gauge. Direct exports: Canada energy 60%.
#42-46 Debt/GDP counterexample Japan: high debt sustainable with high savings + local buyer base (This Time Is Different caveat).
#42-47 Balassa-Samuelson + GDP per capita → SGD most attractive. PPP deviations track productivity differentials.
#42-48 Equities: index construction matters — price-weight vs cap-weight (Apple >10% of S&P 2012 move); MSCI World/EM for global.
#42-49 Stock baskets express macro views: fertilizer stocks for corn view; sector rotation by cycle phase. ETFs: creation/redemption mechanics, GLD 100k-oz example; EWZ Petrobras 15% weight caveat — check ETF internals.
#42-50 ADRs carry embedded FX risk — equity view without FX hedge is a compound bet.
#42-51 VIX: 1-month implied from S&P strikes; mid-teens→30 in days; futures contango normally, backwardation in selloff. VIX options = vol-of-vol.
#42-52 Variance swap math: strike 24, vega notional 1M → variance units = 1M/(2×24) = 20,833; payoff (29²−24²)×20,833 = $5.52M — CONVEX in realized vol. √252 ≈ 16 → 16 vol = 1% daily move rule.
#42-53 Dividend swaps: 2014 S&P div swap $31 fix = 2.3% implied yield; (36−31)×500k P&L. Carry instrument on corporate payout policy.
#42-54 Equity valuation battery: P/B (>2.5 overbought, <1.5 oversold; Q-ratio), forward P/E + estimate revisions, EV/EBITDA (leverage fix), price/FCF (capex-underestimate caveat), market-cap/GDP (Japan 150% in 1989 → decade below 100%).
#42-55 Cross-asset equity signals: commodity yoy above-mean preceded 1987 + 2007 selloffs; CDX.HY inverse corollary; PMI <50 recession; Baltic Dry = fixed-supply inelastic-demand raw-material leading indicator; ARMS/TRIN 100-day smoothing; AUD 3M implied vol as VIX proxy (smoother combined).
#42-56 FI money markets: CP <270d SEC exemption; TIPS mechanics — CPI-U NSA 3-month lag + daily interpolation; index ratio worked example TIIJan14 (226.169/184.774 = 1.224); par floor at maturity only.
#42-57 Breakevens = inflation-expectation instrument. April 2012: 2y real −1.76%, 10y −0.19% — ALL negative real rates across curve.
#42-58 Eurodollar futures: $1M, price = 100 − 3M LIBOR, $25/tick, IMM H/M/U/Z, color cycle white→copper for years 1-10. EDs lack convexity → FRAs for custom strips (3×6 over 15th).
#42-59 Interest rate swaps: receiver of fixed believes floating DROPS (convention reversed from intuition). Fed funds: target vs effective FEDL01; QE flooded reserves → effective below target; IOER mechanics.
#42-60 OIS: fixed vs geometric-avg overnight. OIS-implied hike probability: 0.625 vs 0.50 = 0.125/0.25 = 50% hike priced. Use OIS curve for market-implied policy path.
#42-61 LIBOR-OIS = funding stress barometer (2008 Lehman; European banks short dollar funding → swap lines).
#42-62 Treasury futures: physical settlement → cheapest-to-deliver; roll convention; term premium → futures curve in BACKWARDATION (unique among futures). TU $200k, FV/TY/US/WN $100k.
#42-63 Curve trades: 2s10s flatteners/steepeners DV01-neutral; carry + rolldown on curve trades; bear vs bull flattener distinction.
#42-64 Sovereign curve inversion: 5y yield >> = default risk priced; front-end inversion = cuts/recession gauge. ISDA credit events: failure-to-pay, restructuring (sovereign restructuring NOT auto-triggered — both parties choose).
#42-65 CDS: pay spread = short credit = buy protection. Asymmetric payoff (Taleb): pay $100k/yr on $10M for up to $10M — black swan convexity. Recovery 40% convention vs Moody's 1983-2006 mean 55% ±24% stdev.
#42-66 Bank 5y CDS as funding-health ticker: JPM 90 vs GS 218. Sovereign default history: Russia $72.7bn 1998, Argentina $82bn 70% haircut, Ecuador 90% restructured.
#42-67 Commodities fungibility + physical-asset advantage (Glencore/Vitol); most volatile product group. Supply drivers: reserves (Ghawar, SA gold depletion), production shocks (Libya, Ivory Coast cocoa 30% of world exports banned → price soared), weather (Brazil 1997 coffee frost doubled price).
#42-68 Demand drivers: population 7bn→9bn by 2050, China standard of living, alternative energy (corn-ethanol 10x since 1996). Ending stock = inventory carry mechanism.
#42-69 Contango/backwardation = storage cost + convenience yield; corn strip both shapes pre/post harvest. CRB 22 commodities; DBC >50% energy-weighted caveat.
#42-70 Commodity returns/vol (Table 10.1, 1970-2006): GSCI 10.89% ret / 18.50 vol vs equities 10.39/15.20; corr equity-GSCI −0.04, bonds −0.04 — zero-correlation diversifier with equity-like return.
#42-71 Oil grades: API gravity + sulfur (light sweet premium); API<10 sinks, <25 heavy, >35 light. NOCs: Aramco 12.5M capacity/266bn barrels ~1/6 global; PDVSA Orinoco 298bn largest reserves.
#42-72 OPEC: 12 members >35% production, >70% reserves; Saudi 2.5M spare capacity = 45% of OPEC spare → "call on OPEC" = price ceiling mechanic.
#42-73 WTI vs Brent: Cushing buildup → WTI discount despite higher grade; Brent premium via EM demand + ME tensions; Keystone XL → likely spread collapse. Infrastructure arbitrage IS the trade.
#42-74 Chokepoints: Hormuz 17M bbl/d ~20% of traded crude (Iran threat), Malacca 14M, Mandab, Suez. Pipeline routes (Druzhba 2,300mi 1.4M bbl/d).
#42-75 Crack spread 3:2:1 = 3 CL : 2 RBOB : 1 HO; unit conversion 42 gal/barrel; $27.95/bbl worked example; CRKS. Refining margin = capacity-constraint instrument.
#42-76 Natural gas: shale → 50% of US supply by 2020 est; flaring + take-or-pay drilling mandates = structural bear; LNG −260°F, 600x compression; fertilizer competitive advantage from cheap NA gas (input-cost chain).
#42-77 Gas top-2: US+Russia = 38% of production; Henry Hub delivery, NG 10,000 MMBtu contract; front = spec market, back = producer hedge market. UNG contango-roll caveat.
#42-78 Precious metals driver split: gold/silver → real rates + central bank policy; platinum → autocatalyst 38% + EM auto demand. Different metals, different models.
#42-79 Gold central banks hold 31,920t (Oct 2013); US 8,134t = 73% of reserves; China 1.3% of reserves → structural buyer thesis. CB net purchases 457t (2011, highest since 1964), 535t (2012).
#42-80 Gibson's Paradox (Barsky-Summers): negative real rates → gold preferred (preserve purchasing power); positive real rates → fiat preferred. Real-rate sign = gold regime switch. Brown Bottom: UK sold 395t at $275/oz avg 1999-2002 — worst timing on record.
#42-81 Gold demand: jewelry 40%+, investment second; India 500t jewelry + 300t investment, 50% weddings. GLD 1/10 oz; GC 100 troy oz contract.
#42-82 Silver: solar >10% of demand by 2012 (from <2% in 2006), 90% of PV cells use 4N (99.99%) silver; photography demand secularly dead. Hunt brothers: $5 (1978) → $50 (Jan 1980) → collapse; corner = parabolic + regulatory kill.
#42-83 Platinum: SA 80% of reserves, 74.9% of supply — single-country concentration risk; platinum/gold ratio as EM-auto cycle gauge. PL contract 50 oz, illiquid ETFs.
#42-84 Copper: Chile 26.8% mine production, Codelco nationalized 1975, 36% of exports to China; China 43% of consumption + strategic stockpiles (watch stockpile changes). Recycled = 17.7% of refined supply. LME 25t vs NYMEX 25,000 lb contracts.
#42-85 Aluminum: China 40%+ both sides, self-sufficient (rare); Russia biggest exporter. Lightweight = energy-saving demand logic.
#42-86 Ag: US biggest or top in most crops; top ag traders employ full-time meteorologists. Corn: US 36.5% production; Iowa/Illinois/Nebraska = 47%; silking (June) = most critical weather window (2012 drought case).
#42-87 Ethanol mandate: Energy Policy Act 2005; E10 sticky; ethanol 27% of US corn demand 2011 → 35% expected; US+Brazil = 90% of global ethanol (Brazil sugar = more efficient).
#42-88 Livestock feed-cost cascade: grain price spike → herd liquidation → short-run meat price FALL (supply up) → future supply gap. Cross-commodity second-order effect.
#42-89 Wheat: winter=spring-planted soft/hard classes; CBOT deliverable grades broadest = most liquid; US 4th producer but largest exporter. Wheat-corn substitution caps wheat downside.
#42-90 Soybeans: Brazil+Argentina > US combined; weather in BOTH neighbors = correlated supply risk; 90%+ GE now; China 62.7% of imports. Flowering stage = vulnerability window.
#42-91 Cotton: China 28.9% production AND 43.8% of imports (biggest buyer AND seller); character/grade/staple classification; ICE 50,000 lb contract.
#42-92 Coffee: arabica 60% (higher grade, higher altitude, Brazil/Colombia) vs robusta (Vietnam #2 exporter — 1990s expansion crashed price); 2-year biennial yield cycle; tree life ~20y. KC 37,500 lb contract; arabica/robusta spread trade.
#42-93 Central bank goals: price stability #1; Fed dual mandate; ECB HICP <2%; BOE 2% target; SNB price stability priority. Read each bank's OWN mandate before trading its policy.
#42-94 CB tools: reserve ratio (money multiplier = 1/RR; US 10% → ×10), target rate, OMO, repos/RRPs (temporary, ≤65 days), discount window (stigma → joint usage 2008), currency intervention.
#42-95 Sterilized vs unsterilized intervention: sterilized = FX swap + OMO offset (no base change; China PBoC T-bill issuance playbook); unsterilized = base changes → inflation/depreciation. UK ERM sterilized defense failed → Black Wednesday.
#42-96 Taylor Rule (1992): real rate from inflation gap + output gap + neutral rate. Forecast via 1yr CPI market forecast + IP vs 5y trend; compare nominal path vs Fed funds futures.
#42-97 Impossible trinity (Mundell/Frankel): fixed FX + free capital flows + independent monetary policy — pick 2. ERM members tried all 3 → broke.
#42-98 Monetary base = currency in circulation + reserves ("high-powered money"). M×V = P×Q; M2 best GDP predictor with variable lags.
#42-99 Reserves: USD 62% of global reserves 2012; Asia >50% of total; China ~30% alone. Sterilization cost vs purchasing-power erosion = real cost of pegging.
#42-100 ZLB/liquidity trap: excess reserves not lent out; deflation makes 0% cash a positive-real return → trap. Financial repression = deliberate negative real rates to force investment. Deposit rate = new floor in liquidity-constrained regime.
#42-101 QE timeline: Fed QE1 Nov 25 2008 ($500bn → $1.25T), QE2 Nov 2010 ($600bn → $1.85T), Twist1 Sep 2011 ($400bn), Twist2 Jun 2012 ($267bn), QE3 Sep 2012 open-ended $40bn MBS + $45bn Treasuries/month. BOE: £75bn Mar 2009 → £375bn Jul 2012.
#42-102 QE efficacy DECAYING: SF Fed Bauer study — 10y yield impact QE1 −1.00pp, QE2 −0.14pp, MEP −0.08pp. Diminishing returns + priced-in expectation.
#42-103 Twist ≠ QE: sells short buys long, duration extension without base expansion. Flattened curve squeezes bank NIM → wider credit spreads for borrowers.
#42-104 Forward guidance: QE3 statement "considerable time" + state-contingent ("if labor market does not improve substantially...") — communication IS the instrument; punch-bowl management.
#42-105 Hawks/doves: hawk-dovish statement matters more from the OPPOSITE-side voter (Lacker dovish = news; Evans dovish = noise). Track each voter's base bias first.
#42-106 Minutes-as-signal: BOE May 2012 vote 8-1 against more QE → June 5-4 → July 7-2 FOR +£50bn. Vote-shift trajectory predicted policy one meeting ahead. Also: minutes reveal unknown members' camps (Broadbent hawkish).
#42-107 FOMC structure: 7 governors + NYFed president + 4 rotating presidents; 8 meetings/yr, 4-5 with projections + presser; statement ~2:15pm EST. Beige book public; green (3y forecast) + blue (money supply) internal.
#42-108 NYFed special: all OMOs, permanent FOMC vice chair, ~half of system assets, BIS seat, gold repository bigger than Fort Knox. H.4.1 weekly: $921bn (Nov 2007) → $3.7T+ (Sep 2013); >95% of change = Treasuries + MBS.
#42-109 ECB: Maastricht criteria (inflation ≤1.5pp above best-3; deficit ≤3%; debt ≤60%; long-rate ≤2pp above best-3; ERM 2y). Governing Council 23 (6 Executive Board + 17 NCBs); capital key = population+GDP equal weight (Bundesbank 18.94%, Banque de France 14.22%, Banca d'Italia 12.50%).
#42-110 ECB rates: MRO (weekly OMO, Fed-funds equivalent) + deposit rate = corridor; pre-crisis MRO main rate, post-crisis DEPOSIT rate became operative — corridor floor regime.
#42-111 LTRO 1+2: Dec 8 2011 + Feb 29 2012 — €529.5bn + €489.2bn 3y VL-LTRO; lowered IT/ES yields, steepened curve; ECB denies it's QE (1y exit option).
#42-112 CBPP1 €60bn (2009-10, 12bps yield impact) + CBPP2 €40bn (BBB+ min). ELA: NCB-level liquidity, €200bn est by summer 2012, moral hazard (lower standards than ECB ops).
#42-113 TARGET2 imbalances = intra-eurosystem credit gauge: Spain-Germany machinery example; Bundesbank claim ~€700bn vs periphery. TARGET2 = best gauge of member-state financing needs + euro-breakup tail risk.
#42-114 ECB programs ladder: SMP €208.8bn (May 2010, weekly, Stark resigned over it) → OMT Sep 6 2012 (unlimited, 1-3y maturities, full sterilization, EFSF/ESM conditionality required, pari passu). OMT announcement alone crushed spreads — never fired.
#42-115 EFSF €440bn lending (guarantees €780bn) + EFSM €60bn + ESM €500bn (€80bn paid-in, 5 tranches, 85% majority vs EFSF unanimity). Bailouts: Greece €110bn (May 2010) → €109bn (Jul 2011) → €130bn (Feb 2012, 53.5% PSI haircut); Ireland €85bn (Nov 2010, €35bn banks); Portugal €78bn (Apr 2011).
#42-116 Spain paradox: sovereign debt/GDP only 60% but TOTAL (gov+corp+household) 355%; banks undercapitalized (no write-downs), Bankia €19bn → €100bn bank loan Jun 2012. Sovereign-ratio-blindness lesson: look at total economy leverage.
#42-117 SNB floor Sep 6 2011: EUR/CHF 1.20 ceiling, 3M LIBOR 0-0.25%, unlimited CHF creation → reserves blowup. 1978 precedent: 0.80 DEM ceiling worked, then inflation 1%→5% → ceiling removed → 1982 recession. Floor exits are violent.
#42-118 Black Wednesday anatomy: UK in ERM at 2.95 DEM (lower band 2.778) with UK inflation 8.4% vs Germany 3.7%; Bundesbank hiked to 8.75% Jul 1992; UK couldn't hike (recession) → sterilized defense + credit line; Soros/Druckenmiller short; Sep 16 1992 rates to 15% then ERM exit same day; GBP −10% in a week. Single greatest trade in history. Impossible trinity violated → broke.
#42-119 Lira mirror: joined ERM 1979 at 457/DM; purchasing power −50% by 1987; devalued 7% Sep 13 1992, exited Sep 17. Same playbook, same month.
#42-120 Fed crisis appendix programs: swap lines (Dec 12 2007), TAF (28/84d auctions), TSLF $200bn (Mar 2008), PDCF (Mar 17 2008), AMLF (Sep 22 2008), MMIFF, CPFF (CP = lifeblood, $1T+ market; Lehman froze it), TALF $200bn nonrecourse AAA ABS, agency MBS $1.25T Jan 2009-Mar 2010. Program alphabet = liquidity taxonomy by collateral type.
#42-121 Economic data hierarchy: GDP (nominal vs real; real for long series), inflation (CPI/PPI; Fed targets core PCE = ex food/energy, urban; ECB HICP = rural-inclusive), employment (NFP first Friday; participation rate + U6 + avg hourly earnings — read the denominator, not just headline).
#42-122 Unemployment types: structural (skills obsolete), frictional (between jobs), seasonal (retail Christmas). Structural post-2008 = policy-resistant.
#42-123 BOP: current account = net exports + net foreign income + transfers; deficit sustained → reserve depletion/relative wealth loss. Terms of trade = export price/import price — currency weakness worsens ToT (J-curve logic).
#42-124 Debt/GDP: Reinhart-Rogoff 90% threshold for growth difficulty; compound interest ("most powerful force") makes interest expense grow faster than economy unless primary surplus. Budget deficits fine unless habitual.
#42-125 Consumption: US consumption >70% of GDP, US consumer ~15% of GLOBAL GDP. Savings rate decline = long-run wealth erosion; consumer confidence = leading indicator.
#42-126 PMI mechanics: survey better/same/worse, 0-100, 50 = expansion line; ISM sub-indices (new orders 60.5, production 62.6, employment 55.4, prices 56.5) — read sub-indices for composition, not just headline. Markit does non-US; Canada Ivey.
#42-127 Industrial production = cyclical leading (more sensitive than services); building permits lead housing starts; household formations = long-run housing demand; capacity utilization >100% = overheating.
#42-128 Demographics = least-studied, most-decisive long-run factor. Middle-aged = net savers/risk-takers (bullish equities); dependency ratio negatively correlated with equity returns.
#42-129 Population: since 1970 total +90% but 65+ +180% vs 0-14 +33%. EU median age 40s vs EM 20s-30s. Retirement ages fixed while life expectancy rises → fiscal squeeze both sides (spending up, revenue down).
#42-130 Demographics → savings → current account lifecycle: post-peak-saving developed nations run declining current accounts (Japan surplus → projected 2025 deficit); EM rising. Peak-prime-age (35-69) table forecasts the cycle decade ahead (Germany peaked 2006, US 2016, India/Nigeria 2050).
## TRADE2 TAKEAWAYS (10)
1. Nonlinear risk utilization ladder + conviction-bias blotter: risk budget scales asymmetrically with P&L; conviction-level P&L attribution is the confirmation-bias detector.
2. Vol-adjusted stops (2N) + 1:3 minimum R/R with explicit edge math: 40% win rate × 75bps vs 60% × 25bps = +15bps expected edge.
3. Correlation asymmetry: falling-market correlations exceed rising; long SPX + long copper = one risk-on bet twice. Net exposure, not gross.
4. Trend-attribution quadrant (short vs long MA signs): cut exposure entering the trend-reversal quadrant (15% of days, −2.2% avg) instead of waiting for full reversal.
5. Carry = short crash: FX carry −11/−12/−11% in Oct 87/98/08. Rank pairs by carry/vol ratio; equity carry = buyback-adjusted dividend yield.
6. Trend×value alignment: when short-term trend opposes long-term trend but value agrees, size up — negative trend-value correlation makes the pair a diversifier.
7. Real-rate sign = gold regime switch (Gibson's Paradox); breakevens as the inflation-expectation instrument; LIBOR-OIS as funding-stress barometer.
8. OIS-implied policy probabilities + minutes vote-trajectory (8-1 → 5-4 → 7-2) predict the next move one meeting ahead; hawk-dove surprise only matters from opposite-bias voters.
9. CB program ladder (LTRO/CBPP/SMP/OMT) = liquidity taxonomy by collateral and conditionality; announcement-with-conditionality moves markets without ever firing.
10. Inventory is the tradable state variable: copper stockpiles, commodity ending stocks, TARGET2 balances, crop calendars — position/stock levels beat price-level signals.

## STATUS: BOOK 42 COMPLETE (entry 36 of ledger). Next: carver_leveraged (book 43).

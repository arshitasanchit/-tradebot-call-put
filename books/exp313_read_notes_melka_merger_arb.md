# EXP313 READ NOTES — BOOK 48: melka_merger_arb_fulltext.txt
**Title:** Merger Arbitrage: A Fundamental Approach to Event-Driven Investing
**Authors:** Thomas Melka & Amine Shabi (Bernheim Dreyfus & Co. / Diva Synergy founders); foreword Michael Zaoui (Morgan Stanley M&A)
**Publisher:** Wiley 2013 (French transl); fulltext 12,714 lines — READ_COMPLETE, zero-miss (2 gaps recovered: 6990-7001 Schedule 13E-3/DMA structure, 7632-7701 Sec 7.4.4 specific performance)
**Status:** COMPLETE | TORCH #48-1..#48-461 + 10 takeaways | scratch: exp313_scratch_melka_merger_arb.md

## Book map (chapters)
- Foreword (Zaoui) + Introduction: spread definition, risk taxonomy, announced-deals-only scope
- Ch1: market role, M&A waves 1-6, synergy justifications, bid pricing, Alcan/Pechiney case
- Ch2: transaction types — cash (Pharmasset/Gilead), all-share (Constellation/Exelon), mixed (Medco/ESRX), elections (El Paso/KMI), collars (Sprint/VM, J&J/Synthes), payment-method choice
- Ch3: risk/return — success factors, loss estimation, 3PAR bidding war, timetables (UK/Fr/De/US), sector durations, Burger King dual-track
- Ch4: arb strategy — long-term profitability (8.8%/4.1% vol 1990-2011), VIX/rates correlation, risk zones, leverage, options/bonds, quant vs fundamental, academic studies
- Ch5: financing risk — debt types, UK certain funds vs US contingency/RTF, Dow/Rohm & Haas case
- Ch6: competition risk — US/EU/China law, remedies, GE/Honeywell divergence, Oracle/Sun case
- Ch7: legal — documents, DMA structure, MAC clauses (case law + PE), go-shop/break-fee/matching/SP/dissenters
- Ch8: other risks — CFIUS/sector/PSC, Canada, political, natural disaster (Apache/Mariner BP), fraud (Diamond Foods)
- Ch9: hostile — parties, attacks, pricing, defenses (pill/stagger/just-say-no/Pac-Man...), UK vs Continental, Sanofi/Genzyme case
- Ch10: LBO — characteristics, PE history, arb impact, Del Monte case + Conclusion/Glossary/Refs/Index

## Relevance to Trade2 (weight: MEDIUM-HIGH — process/risk framework book, not signal book)
- Core transferable: asymmetric payoff sizing, base-rate-first selection, spread-as-probability, liquidity-crisis exit design, assumption-sensitivity in annualized metrics, embedded-optionality enumeration
- Direct numeric anchors: 90% completion, +7% premium with break-up fees, sector duration table (Tech 100d vs Energy 207d), spread zones 3-5/8-15/30+%

## Verdict
READ_COMPLETE. Key dictum banked: "glorious paradox of the MAC clause — meticulously drafted, bitterly negotiated, exceptionally exercised" (= designed exit options rarely fire; cheap-option commitments are weak). Insurance mental model (Hsieh put-premium) + judgment-day idiosyncratic risk framing added to Trade2 doctrine stack.

## TORCH entries
#48-1 | foreword | Gus Levy Goldman Sachs 1940s ne merger arb invent kiya — "he who buys what he has sold must still make delivery" | trades ki legacy discipline — delivery-based thinking
#48-2 | foreword | Getty/Pennzoil/Texaco 1983 = "merger mania" start | event history repeats — cycle awareness
#48-3 | foreword | Zaoui: Alcan/Pechiney hostile on French co — "can it be done?" sabse pehla question | feasibility-first assessment
#48-4 | foreword | "Just say no" sirf ek baar kaam kiya — SocGen vs BNP 1999 | rare defenses ka base rate
#48-5 | foreword | GDF-Suez/International Power 390p rejected → 418p vs market 404p | rejection ≠ failure — market pricing matters
#48-6 | foreword | Gucci/LVMH handbag war — white squire PPR | defensive alliances story
#48-7 | foreword | Elf ne Total par Pac-Man counterbid | role-reversal edge cases
#48-8 | foreword | Aventis Plavix warrants — contingent consideration | embedded optionality in payment structure
#48-9 | foreword | Arcelor/Severstal/Mittal champagne anecdote | signaling between bidders
#48-10 | intro | Migjorn/Salinas thought experiment — spread ki definition se shuru | first principles approach
#48-11 | intro | spread = bid − target price; negative spread = expected counterbid | core math
#48-12 | intro | risks: financing, regulatory, shareholder vote, legal clauses | risk taxonomy
#48-13 | intro | spread narrows to close — convergence assumption | base convergence law
#48-14 | intro | pre-event spectrum: Boesky speculation ↔ wait for definitive agreement; book covers announced-only | entry discipline — speculation avoided
#48-15 | ch1 | market = arbitrator role | price discovery framing
#48-16 | ch1 | NYSE cap $2.7T(1990)→$13.3T(2010); volumes $1.3T→$11.6T | liquidity growth data
#48-17 | ch1 | SWFs $3T; Kuwait 1953 first SWF; CNOOC/Unocal 2006 blocked | state capital + politics
#48-18 | ch1 | hedge funds $2T AUM | institutional capacity context
#48-19 | ch1 | Icahn Motorola split → Google | activist outcomes
#48-20 | ch1 | LVMH 21.4% Hermès via equity swaps + transparency regulation trigger | derivative stake-building + disclosure law
#48-21 | ch1 | cash deals 35%(2000)→60-70%(2005+) | payment-method regime shift
#48-22 | ch1 | hostile deals 2%→~15% | hostility regime shift
#48-23 | ch1 | LBO funds 25% of M&A 2006-07 peak | PE cycle weight
#48-24 | ch1 | EM buyers tenfold 2000-07 to $5T | new buyer class
#48-25 | ch1 | bid price factors: premium over VWAPs incl 12-mo peak, incumbents' entry, analyst targets, counteroffer odds | multi-anchor premium logic
#48-26 | ch1 | cash vs share offer tradeoffs (premium size vs synergy sharing) | structure choice economics
#48-27 | ch1 | spread = real-time success-probability indicator | market-implied odds — probabilistic thinking
#48-28 | ch1 | 6 synergy justifications (BCG); unit cost -20% when volumes double | quantified synergy baseline
#48-29 | ch1 | market-power synergies | consolidation motive
#48-30 | ch1 | resource synergies — Google/YouTube, Geely/Volvo | capability acquisition
#48-31 | ch1 | IP synergies — Sanofi/Genzyme | pipeline buying
#48-32 | ch1 | hindering-competitors synergies — BNP dual bid; blocking entrants | defensive M&A
#48-33 | ch1 | 6 M&A waves: 1st horizontal 1900s — US Steel/Standard Oil; 5,000→300 cos; Panic 1907 end | wave history
#48-34 | ch1 | 2nd wave vertical 1920s — oligopolies; 1929 crash → SEC/Exchange Acts | regulation follows excess
#48-35 | ch1 | 3rd wave 1960s conglomerate + tender offers; 10,000 acquired 1967-69; Williams Act 1968 | raider-era response
#48-36 | ch1 | 4th wave 1980s raiders + junk bonds (Pickens); ended 1989 S&L crisis | leverage cycle
#48-37 | ch1 | 5th wave 1993-2000 mega-deals — AOL-Time Warner $165B; Enron/WorldCom aftermath | mega-deal hubris
#48-38 | ch1 | 6th wave 2003-08 PE | cheap-debt era
#48-39 | ch1 | wave causes: innovation, globalization, deregulation, Anglo-Saxon shareholder model | structural drivers
#48-40 | ch1 | academic: overvalued buying undervalued; managerial pride/herd | behavioral wave theory
#48-41 | case Alcan | 1999 three-way aborted — EC rejected flat-rolled aluminum remedies | regulatory memory affects next deals
#48-42 | case Alcan | Corus failure context — sector skepticism | failed deals shadow future ones
#48-43 | case Alcan | Jul 2003 Engen-Rodier secret meetings; Reuters rumor Jul 3 €32→€33.70 | leak dynamics
#48-44 | case Alcan | initial bid mix-and-match €41 implied; premium 28.1-53.1% vs VWAPs | multi-VWAP premium band
#48-45 | case Alcan | Pechiney closed €42 — arb expected raise | rumor-price signal for bid-up
#48-46 | case Alcan | defense failed: standalone credibility, no white knight (sector concentrated), jobs/CGT card defused | defense viability factors
#48-47 | case Alcan | synergy $250M ≈3.8% of 2002 turnover; split SG&A 31%/purchasing 26%/corporate 16%/manufacturing 15%/R&D 12% | synergy decomposition
#48-48 | case Alcan | Alcan share price rose → mixed offer value self-reinforcing (€48 stock-equivalent) | feedback loop in mixed offers
#48-49 | case Alcan | Geneva talks; Aug 31 €47.50 rejected; minister approval Sep 5 | stepwise escalation
#48-50 | case Alcan | final Sep 12: €47.50 + €1 if ≥95% tendered; Alcan valued at HIGHER of €27.40 or 10-day VWAP from random sessions in 30 days | randomness clause = anti-manipulation design
#48-51 | case Alcan | Zaoui brothers Ibiza anecdote | human factor in deal-making
#48-52 | case Alcan | arb spread convergence chart; lesson: hostile → improved offer → board flip, price one-way up | hostile bid price path
#48-53 | ch2a cash | Pharmasset/Gilead: $137 cash, 90% premium ($72.49), closed day-1 $134.14 → gross 2.13% | clean cash example
#48-54 | ch2a | annualized simple 9.05% (86 days est.), compound 9.37% | annualization mechanics
#48-55 | ch2a | optimistic/pessimistic close dates 14.15%/5.94% — date choice hugely affects annualized | assumption sensitivity
#48-56 | ch2a | bank commitments (BofA/ML, Barclays); friendly; 90% premium = narrow spread | premium↔risk link
#48-57 | ch2a | spread OPENED to 6.66% in 2 weeks, 11% Dec 26 (agreement formulation uncertainty) | even safe deals widen on legal doubt
#48-58 | ch2a | closed Jan 17 2012 | convergence completed
#48-59 | ch2a | 4 outcomes: complete / fail / counteroffer (3PAR dream) / renegotiated lower (rare) | outcome taxonomy
#48-60 | ch2a | ~90% of announced deals complete | base rate — anchor number
#48-61 | ch2a | failure loss factors: premium size, beta, liquidity | loss sizing inputs
#48-62 | ch2a | Hsieh 2002: arb entry = insurance/liquidity provision; sellers capture premium; arbs earn "put premium" | insurance analogy — core mental model
#48-63 | ch2a | failures = liquidity crisis: arbs sell simultaneously, only long-only mutual funds as counterparties | exit-door congestion risk
#48-64 | ch2b all-share | Constellation/Exelon: 0.93 EXC per CEG, 78/22 split, ~12.5% premium, $7.7B | ratio deal example
#48-65 | ch2b | 8% discount day-1 due to regulatory queue (antitrust, FERC, NRC, PSCs MD/TX/NY) | multi-approval discount
#48-66 | ch2b | hedge: short buyer per ratio — long CEG/short 0.93 EXC; return realized at entry (+$1.033/sh on $36.26 vs 0.93×$40.10) | market-neutral mechanics
#48-67 | ch2b | adjust for borrow cost, short-proceeds interest, dividends | carry adjustments
#48-68 | ch2b | FLOWBACK: long-only funds sell buyer shares post-close (cross-listing rules; UK funds can't hold US shares) → buyer price drop | post-deal overhang
#48-69 | ch2b | prime brokers (BofAML, CS, GS, MS, JPM) provide borrow/financing | infrastructure layer
#48-70 | ch2b | short-selling defense: "quest for truth", Enron/Tyco, counterweight to bubbles | shorts as ecosystem function
#48-71 | ch2b | long-only funds can't play share deals | participant asymmetry
#48-72 | ch2b | short recall risk before buyer vote; borrow cost changes; short-ban risk | short-side risks
#48-73 | ch2b | unsolicited bid on BUYER = catastrophic for shorts | tail risk in hedge leg
#48-74 | ch2c mixed | Medco/Express Scripts: $28.8 + 0.81 ES per share, $71.36 implied, 28% premium, $29B | mixed-deal example
#48-75 | ch2c | antitrust key risk; Caremark/CVS 2006 precedent — antitrust beat higher price | precedent-driven spread
#48-76 | ch2c | spread doubled to 30% within a month then narrowed; FTC approval; closed Mar 30 2012 | spread path under antitrust doubt
#48-77 | ch2c | spread widening ATTRACTS new arbs — risk-adjusted compensation | self-correcting arb market
#48-78 | ch2c | elections offers: El Paso/Kinder Morgan full extraction — 3 elections (cash $25.91 / 0.9635 KMI + 0.640 warrant / mixed 0.4187 + $14.65 + warrant) | election menu example
#48-79 | ch2c | proration to 57% cash/43% stock; oversubscription prorated; non-voters default mixed | proration mechanics
#48-80 | ch2c | worked example: 75% cash-election → cash prorated $19.53 + 0.2371 EP shares | proration math 1
#48-81 | ch2c | 25% cash-election → cash full, stock prorated $10.90 + 0.5583 | proration math 2
#48-82 | ch2c | exchange ratio varies 0→0.9635 = embedded optionality; hedge sizing uncertain → buy back or sell excess at close | hedge sizing problem
#48-83 | ch2d collars | fixed-exchange (FX) vs fixed-value (FV) | collar taxonomy
#48-84 | ch2d | walk-away provisions = embedded options | option-like clauses
#48-85 | ch2d | Sprint/Virgin Mobile FV: $5.50 fixed if Sprint $4.02-$5.17 (10-day avg close 2 days before closing); ratio bounded 1.0630-1.3668 | FV collar example
#48-86 | ch2d | J&J/Synthes FX: CHF52.54/60.45 bounds → 1.9672/1.7098 ratio; else fixed CHF103.35 | FX collar example
#48-87 | ch2d | collars = dynamic hedging, adjustment costs, no perfect protection; spread varied enormously (EC issues) | collar hedging burden
#48-88 | ch2e | cash = credible, raises leverage, no shareholder vote if <20% new shares, taxed gains, no index change, defined synergy split, no post-announcement correlation | cash advantages
#48-89 | ch2e | shares = synergy sharing, friendly, lower premium, tax deferral, dilution signal (issuing = overvalued stock), arb shorting pressure, index weight up | share-payment signals
#48-90 | ch2e | arb prefers cash: higher premium→higher success odds, no buyer vote, no offer-value erosion, no shorting risks | arb payment preference
#48-91 | ch3 | P(Success)=1−P(Failure) | probability framing
#48-92 | ch3 | success factors (Branch&Yang 2003, Hoffmeister&Dyl 1980): friendly>hostile, mergers>tenders, bigger premium better, larger buyer | predictive factors
#48-93 | ch3 | failure = external (financing, regulator) vs internal (remorse, crisis) | failure classification
#48-94 | ch3 | risk classes: financing, competition, shareholder votes, admin authorizations, MAC, reverse termination fees, management opposition, fraud | full risk stack
#48-95 | ch3 | financing security: EU presenting-bank guarantees vs US contractual freedom | jurisdictional asymmetry
#48-96 | ch3 | shareholder votes: buyer votes only if >20% new shares; target structure matters — family blocks hard, fragmented easy | vote mechanics
#48-97 | ch3 | admin authorizations: CFIUS, EC, Industry Canada + sector (FCC, FERC, health, Fed) | approval stack
#48-98 | ch3 | MAC clauses: room for maneuver signals deal certainty | clause reading as signal
#48-99 | ch3 | reverse termination fees: dissuasive = safety; cheap = exit option (PE origin) | fee interpretation
#48-100 | ch3 | fraud/DYNEGY-ENRON: $9B offer, S&P junk downgrade, restatement = MAC, Ch11; due diligence saved Dynegy | fraud case
#48-101 | ch3 | unfounded short-report case: Grande Cache/Winsway-Marubeni — short report → -10% spike → baseless → closed weeks later | false reports still move spreads
#48-102 | ch3 | loss estimation: premium size, liquidity, pre-rumor run-up, shareholder turnover (Hsieh), failure reason (MAC = intrinsic value damaged) | expected-loss formula inputs
#48-103 | ch3 | Pharmasset 90% premium: failure would lose premium AND fundamental value; Gilead fell 15% Feb 16 hep-C trial miss a month later | double-loss scenario
#48-104 | ch3 | market evolution × beta matters on failure | failure-time market exposure
#48-105 | ch3 | renegotiated-lower: Clear Channel/Bain+Thomas Lee $39.20 (2007) → $36 (Jun 2008) via MAC | renegotiation case
#48-106 | ch3 | 3PAR full: Dell $18 (Aug 16 2010, 80% premium, $1.1B) → HP $24 → Dell $24.30 → Dell $27, HP $30 (90 min later) → Dell $32, HP $33 wins $2.4B | bidding war anatomy
#48-107 | ch3 | 3PAR: 83% over Dell initial, 230% over pre-deal, 12× revenue | war escalation magnitude
#48-108 | ch3 | Dell got $72M break-up fee; war-friendly factors: small target vs giant buyers, strategic rarity (cloud), low-premium all-cash | war preconditions
#48-109 | ch3 | break-up fees dual effect: deter interloper vs secure process; higher success rate; +7% average premium with fees (Officer 2003) | fee statistics
#48-110 | ch3 | go-shop periods = arb-friendly | free upside clause
#48-111 | ch3.2 | takeovers fast, mergers slower (3-6 months); tender offers = no vote | speed taxonomy
#48-112 | ch3.2 | UK: 28 days firm bid, 14 days board response, 21-day min open, 39 days doc publication, 46 days revise, 60 days accept, 74-81 to unconditional, 95 max | UK timetable
#48-113 | ch3.2 | France: AMF 15 days, 35 trading days investigation, 32 days rival bids, 25-day standard procedure, 46 days max, +10 reopen, 75 total | France timetable
#48-114 | ch3.2 | Germany: BaFin 4 weeks doc, 10 days publication, 4-10 week offer, +2 weeks per modification | Germany timetable
#48-115 | ch3.2 | US HSR 30 days initial (15 for cash tenders); second request = merger not tender | HSR structuring choice
#48-116 | ch3.2 | tender offers: direct to shareholders, min threshold 85-95% (Delaware 90%) → short-form merger squeeze-out | threshold mechanics
#48-117 | ch3.2 | Williams Act: 20-day min open — ended surprise raids | regulation origin
#48-118 | ch3.2 | tender speed con: less time for counterbidders to emerge | speed tradeoff
#48-119 | ch3.2 | BHP/Petrohawk: $12B, 65% premium, 97.4% take-up Aug 21, antitrust Jul 22, CFIUS Aug 17, closed Aug 25 = 42 days total | record-speed deal
#48-120 | ch3.2 | mergers: SEC proxy check, 30-day HSR, record-date problem (arbs replace sellers → abstentions count against) | vote paradox
#48-121 | ch3.2 | conditions precedent hold up completion | clause-driven delay
#48-122 | ch3.2 | Iberdrola/Energy East: FERC + FCC + 4 state PSCs; NY PSC blocked 1 year; share fell 15% on initial rejection | approval-stack case
#48-123 | ch3.2 | sector timetables (Kirchner 2009): Energy 207d, Finance 167, Media 160, Telecom 147, RE 138, Materials 128, Consumer 122, Healthcare 115, Retail 114, Industry 106, Discretionary 103, Tech 100; avg 135 | sector duration table
#48-124 | ch3.2 | regulated sectors (FERC/FCC/Fed) = longest | regulation = time
#48-125 | ch3.2 | second requests push deadlines by months — immediate costly spread effect | delay risk pricing
#48-126 | ch3.2 | portfolio turnover: all arbs paid simultaneously at big closings → other spreads narrow | crowding cyclicality
#48-127 | ch3.2 | fund managers play arb cycles back | meta-game
#48-128 | ch3.2 Burger King | 3G Capital $4B, $24/sh, 46% premium; go-shop until Oct 12; JPMorgan+Barclays committed financing | deal facts
#48-129 | ch3.2 Burger King | dual-track: tender offer + merger vote in parallel — whichever faster | structure innovation
#48-130 | ch3.2 Burger King | 79.1% threshold = top-up clause geometry (max authorized shares → 90% for short-form) | threshold math
#48-131 | ch3.2 Burger King | top-up: buyer buys new shares to reach 90% → short-form merger day after settlement | squeeze-out design
#48-132 | ch3.2 Burger King | dual-track = swift resolution insurance; closed Oct 15 2010 | option-value of structures
#48-133 | ch4 | arb profitability key: AVOID failed deals + maximize participation in higher bids | two-lever skill
#48-134 | ch4 | 90% deals / 95% friendly complete | refined base rates
#48-135 | ch4 | arbs = insurers: collect premiums, pay big indemnities on disasters | insurance model restated
#48-136 | ch4 | 1990-2011: S&P 8.2%/15.2% vol; Barclays bonds 7.0%/3.8%; merger arb 8.8%/4.1% | index comparison
#48-137 | ch4 | stock-like return, bond-like vol → excellent Sharpe; persistent alpha | performance profile
#48-138 | ch4 | 2008: merger arb +3.66% vs Global HF -23.25%, Equity Hedge -25.45%, Conv Arb -58.37% | crisis resilience table
#48-139 | ch4 | "judgment day": every deal resolves — idiosyncratic risk, not market risk | risk isolation
#48-140 | ch4 | insurance price depends on prevalent risk aversion | regime-dependent spreads
#48-141 | ch4 | stress: valuation drops reduce completion odds (MAC invocation), standalone value falls, fear premium rises | triple channel of stress losses
#48-142 | ch4 | mark-to-market ≠ real risk; deal completion is what matters | noise vs signal in P&L
#48-143 | ch4 | spread widening on secure positions = reinforcement opportunity | buy-the-dip in spreads
#48-144 | ch4 | spread↔VIX correlation: Lubrizol/Berkshire 0.3%→1.4% in Aug 2011 | VIX linkage example
#48-145 | ch4 | vol = anxiety → risk aversion feedback | fear dynamics
#48-146 | ch4 | spread embeds risk-free rate — certain 6-mo deal pays discounted value; correlation with T-bills | rate linkage
#48-147 | ch4 | 3 spread zones: sure thing 3-5% annualized; doubtful/high-quality divided 8-15%; distressed 30%+ | risk-zone map
#48-148 | ch4 | distressed triggers: unlisted buyer (no disclosure), heavy antitrust (concentrated market) | zone-3 causes
#48-149 | ch4 | leverage: 3×-10× funds play sure-things; example 3× leverage on 5% spread at 2% borrow = 11% gross | leverage math
#48-150 | ch4 | prop desks = cheap balance-sheet leverage | cost-of-capital edge
#48-151 | ch4 | unlevered funds must go distressed/wide | risk budget choice
#48-152 | ch4 | Chinese deal = bet on failure; Texan = long target + long buyer (protects against bid on buyer) | jargon strategies
#48-153 | ch4 | options overlay: covered calls at offer price (collect premium, give upside); puts = reinsurance; calls finance puts | option structures
#48-154 | ch4 | options more common in hostile deals — uncertainty = fertile ground | vol regime choice
#48-155 | ch4 | Kraft/Cadbury: sell 1-month 850p calls rolled monthly betting on 850p friendly close | rolled-call example
#48-156 | ch4 | option markets: expertise required, vol-dependent pricing, wider bid/ask | execution costs
#48-157 | ch4 | bond/CDS arb: change-of-control redemption clauses; LBO → CDS improvement | credit-side arb
#48-158 | ch4 | quantitative approach: deal-scoring databases, multi-factor models; short when model prob < implied | model-based entry
#48-159 | ch4 | fundamental approach: unique deal dynamics, synergies, game theory, scenarios | analyst-based entry
#48-160 | ch4 | quant flaws: slow to detect regime change (financing access, antitrust stiffening, MOFCOM) | model brittleness
#48-161 | ch4 | quant flaw 2: exogenous risks modeled, endogenous (party remorse) not | model blind spot
#48-162 | ch4 | universe: 80-150 announced deals EU+NA; 150-200 with EM | opportunity set
#48-163 | ch4 | portfolio concentration: 60 lines some, 10 others; average 30-40 | diversification norms
#48-164 | ch4 | buy-and-hold rare; trading around: add on widening, reduce on tightening; scalp convergence speed/acceleration | active management
#48-165 | ch4 | trade before key decisions (Phase II clearance) | event timing
#48-166 | ch4 | 2008 Lehman/Bear PB failures → forced deleveraging → spreads widened on technicals | non-fundamental widening
#48-167 | ch4 | convergence profiles: tight-since-announcement, convergence-to-offer, tight-then-widening, wide-tightening, accident (Global Industries/Bulgari/Pharmasset/Medco/Grande Cache) | spread path taxonomy
#48-168 | ch4 | trading can enhance 10% spread → ~12%; poor construction → 10% → 8% | trading P&L impact
#48-169 | ch4.4 | Mitchell&Pulvino 2001: 4,750 deals 1963-98; 16%+ annualized gross → ~10% net after costs; 4%/yr alpha | landmark study
#48-170 | ch4.4 | Jindra&Walking 2004: 362 cash deals 1981-95, 47% annualized; Dukes/Frohlich/Ma 1992: 761 deals 1971-85, 117% | cash-deal studies
#48-171 | ch4.4 | Larcker&Lys 1987: no short hedge, 51.9% annualized excess | study variant
#48-172 | ch4.4 | Karolyi&Shannon 1998 Canada: 4.78% over 57 days ≈ 40% annualized | small-sample caveat
#48-173 | ch4.4 | Baker&Savasoglu 2002: 0.6-0.9%/month alpha, 1,901 deals 1981-96 ≈ 12.5% annualized | robust alpha estimate
#48-174 | ch4.4 | Larcker&Lys: arbs better informed on success probability → information asymmetry edge | edge hypothesis 1
#48-175 | ch4.4 | return factors: +control premium, +success odds, +management opposition (more risk), +abnormal volume, −buyer's prior stake | factor list
#48-176 | ch4.4 | Wei/Ferguson/Chichernea 2011: after risk/liquidity/vol adjustments, returns in line with market — NO alpha | contrarian study
#48-177 | ch4.4 | Jetley&Ji 2010: 2,182 deals; spreads declined — 520bps lower 2002-07 vs 1990-95, 290 vs 1996-01 | spread compression
#48-178 | ch4.4 | decline causes: lower transaction costs, more capital, lower premiums (lower failure losses) — likely permanent | crowding economics
#48-179 | ch4.4 | arb role: liquidity provision to selling mutual funds at announcement | market function
#48-180 | ch4.4 | jumbo deals can be "too wide" — arb capital insufficient to absorb | capacity limits
#48-181 | ch4.4 | mutual funds sell to avoid "leaving money on the table" + beta dilution in rising markets | why sellers sell
#48-182 | ch4.4 | Cornelli&Li 2002: information advantage is ENDogenous — arises from participating; arbs anticipate other arbs | endogenous info model
#48-183 | ch4.4 | arbs as catalysts: tender large stakes → facilitate completion | market impact role
#48-184 | ch4.4 | Larcker&Lys: refusing to tender forces +9% average offer increase | holdout leverage
#48-185 | ch4.4 | Gomes 2001: more arb ownership → more power to set final price (block formation); Kyle&Vila 1991 concur | arb concentration effect
#48-186 | ch4.4 | Hsieh 2002: positions +success prob, +premium; reduced under rival competition (most profitable yet riskiest); collar deals = higher success, lower returns | position determinants
#48-187 | ch4.4 | Mitchell&Pulvino: returns uncorrelated in normal markets, correlated in falling markets → naked put sale profile | asymmetry finding
#48-188 | ch4.4 | Wang/Wang/Tsai 2008: 299 LBOs 1991-2006, 65 failed; 20% annualized in LBO arb | LBO arb returns
#48-189 | ch5 | financing risk = key completion-probability input | chapter thesis
#48-190 | ch5 | stock-funded: no liquidity need, dilution, buyer vote if >20% shares | share financing
#48-191 | ch5 | cash-funded: internal cash, capital increase, or debt | cash sources
#48-192 | ch5 | pecking order theory: internal resources first (incl treasury shares), then external | financing hierarchy
#48-193 | ch5 InBev | $70/sh cash, $52B equity; 10-bank facilities; $45B loan incl $7B bridge; $9.8B bridge via share issue option ≤6 months | mega-financing anatomy
#48-194 | ch5 | revolving credit: reserve replenishes on repayment; facility fee + commitment fee on unused; multi-currency, evergreen, swing line, term-out options | revolver mechanics
#48-195 | ch5 | bridge loan: interim before term loans/bonds; quick access, little documentation; reduces information-leakage risk | bridge role
#48-196 | ch5 | term loan: senior, 5-10y, early repayment rare penalty, spread over Euribor/Libor, quarterly covenants, tranches | term loan basics
#48-197 | ch5 | LBO tranches: A amortizing ≤6y; B bullet 7-8y; C bullet 9y; B/C = institutional term loans; tranche D pre-crisis, gone | tranche structure
#48-198 | ch5 | second-lien loans: junior to senior, senior to bonds/mezz; US import 2004 Europe; 2-year prepayment penalties; matures after tranche C | second-lien profile
#48-199 | ch5 | covenant-lite: no financial covenants; disappeared post-crisis, returning | covenant evolution
#48-200 | ch5 | covenant example: leverage ≤2.75:1 quarterly; interest cover ≥4.00:1; cashflow cover ≥1.05:1; capex ≤$2.5M | actual covenant terms
#48-201 | ch5 | syndication 3 types: underwritten deal (guaranteed, flex-language risk transfer), best-efforts (partial), club deal (relationship banks, 2008-09 common) | syndication taxonomy
#48-202 | ch5 | flex-language: cost adjustment up/down during syndication per market appetite | pricing optionality
#48-203 | ch5 | mezzanine: hybrid, 7-10y, covenants, expensive; cash interest OR PIK (principal grows: €100M @8% PIK → €108M) OR warrants; non-call 1-3y | mezzanine features
#48-204 | ch5 | PIK = payment-in-kind — interest compounds into principal | PIK math
#48-205 | ch5 | bond market: more expensive, longer maturities, fewer covenants than bank debt | bond tradeoff
#48-206 | ch5 | bond glossary: nominal value, coupon, OID (issue below nominal), repayment bullet/annuities/zero-coupon, term 8-10y avg | bond basics
#48-207 | ch5 | ratings table: Moody's Aaa-→C vs S&P AAA→D; IG = AAA-BBB / Aaa-Baa3; HY = BB+→D / Ba1→C | ratings scale
#48-208 | ch5 | IG issuers = EMTN programs; HY issuers = bridge-then-bond refinance; HY min $100M for liquidity | issuance pathways
#48-209 | ch5 | Sanofi $7B 6-tranche bond example: Libor+0.05% 2012 → 4% 2021; shelf registration | tranche pricing ladder
#48-210 | ch5 | Sanofi bonds: 101% repayment + accrued if Genzyme deal fails by Sep 30 2011 | special mandatory redemption
#48-211 | ch5 | CVRs: sweetener for uncertain revenue (Sanofi/Genzyme Lemtrada); option-like, can expire worthless; arb must value them | CVR concept
#48-212 | ch5 | Genzyme CVR: $74 cash + CVR for Lemtrada MS events + Cerezyme/Fabrazyme 2011 production levels | CVR example
#48-213 | ch5.2 | UK certain funds (City Code Rule 24.7): third-party confirmation funds available for full acceptance; intermediary = diligence duty not guarantee | UK framework
#48-214 | ch5.2 | certain-funds period 90-180 days: lenders cannot cancel except insolvency/conditions failure; MAC cannot be invoked | protection window
#48-215 | ch5.2 | UK: financing cannot be a condition precedent — financing risk very low | UK security
#48-216 | ch5.2 | US: SEC does no admissibility control; no fund guarantee obligation; conditions may include financing | US freedom
#48-217 | ch5.2 | key question: who bears the risk — seller or buyer; how committed are the banks | risk-allocation question
#48-218 | ch5.2 | financing contingency: buyer walks without penalty if funding fails; target bears risk; typical in LBOs | contingency type
#48-219 | ch5.2 | standard clauses: condition precedent + no-reason-to-believe declaration + reasonable-best-efforts + seller cooperation | contingency anatomy
#48-220 | ch5.2 | 2005-07 shift: financing contingencies replaced by reverse termination fees (PE level playing field) | clause evolution
#48-221 | ch5.2 | no-financing-contingency: buyer breach = damages claims; corporate veil piercing can reach sponsor | breach exposure
#48-222 | ch5.2 | RTF = makes deal optional: pay capped fee instead of closing | option interpretation
#48-223 | ch5.2 | 3 RTF types: debt-receipt-failure fee (traditional), walk-away fee (any reason), expense reimbursement capped | RTF taxonomy
#48-224 | ch5.2 | SunGard 2005: first walk-away fee $300M ≈2.7% — historic first, widely copied | precedent
#48-225 | ch5.2 | Cerberus/United Rentals: RTF $100M walk-away vs specific-performance suit; Cerberus won on ambiguous language | litigation case
#48-226 | ch5.2 | Brocade/Foundry: $85M (2.8%) RTF; invoked financing contingency on rate interpretation → renegotiated $18.50+0.0907 → $16.50 | renegotiation via clause
#48-227 | ch5.2 | Pfizer/Wyeth: RTF $4.5B (6.6%) but narrow triggers (own credit-rating failure); Wyeth could sue lenders for specific performance | strong RTF variant
#48-228 | ch5.2 | no-contingency deals: banks may invoke MAC to refuse lending → execution risk gap | gap between obligations and funding
#48-229 | ch5.2 | debt commitment letter: conditions, term sheet, delivered at signing; Blackboard example $1.15B ($700M TL + $100M RCF + $350M 2L) | commitment letter anatomy
#48-230 | ch5.2 | commitment letter conditions: definitive docs, KYC/PATRIOT Act, solvency certificate, no MAE since Dec 31 2010, 20-business-day marketing period | condition list
#48-231 | ch5.2 | comfort letter: "highly confident" ≠ commitment; Jefferies/Icahn-Clorox letter — 5 subjects, explicitly not a guarantee | weakest security
#48-232 | ch5.2 | EU Directive 2004/25/EC Art 3.1: offeror must ensure full cash fulfillment before announcing | EU principle
#48-233 | ch5.2 | conclusion: EU financing risk ~nil; US = must read merger agreement + financing docs closely | jurisdiction verdict
#48-234 | CS5 Dow/RoHm | Dow $78/sh (74% premium), $15B; Buffett $3B + KIA $1B convertibles; $800M synergies; no financing contingency; "Available Funds" clause | deal setup
#48-235 | CS5 | Citigroup/ML/MS commitment letters; $13B 1-year bridge; share closed $74 day-1 | financing facts
#48-236 | CS5 | K-Dow JV with Kuwait Petroleum = $9B cash intended for financing; Sep 8 2008 term loan signed pre-Lehman | dependency created
#48-237 | CS5 | Dec 2008 rumors → R&H $71→$64; Dec 29 K-Dow called off → closed $53 | rumor-price cascade
#48-238 | CS5 | visionary analyst on Jul 10 call: "counting on that money?"; Liveris+Merszei: "not counting on it" | denial = signal
#48-239 | CS5 | Jan 23 2009 FTC cleared — final condition; R&H closed $66; Jan 26 Dow announced NOT closing | shock event
#48-240 | CS5 | Dow cited "unacceptable uncertainties" — no legal argument, no MAC invoked | naked breach attempt
#48-241 | CS5 | R&H filed specific-performance suit (Wolinski); Dow argued "fairness" — asked judge to ignore the clause | audacious defense
#48-242 | CS5 | Judge Chandler: "business problems are better resolved by business people" — pushed settlement | judicial nudge
#48-243 | CS5 | settlement eve of trial: Dow closed at $78; Haas family + Paulson $2.5B convertible perps + $500M shares; bridge extended 12 months $8B; $4B disposals | settlement anatomy
#48-244 | CS5 | lesson: legal case hopeless but press campaign bought time to restructure; arbs got "countless opportunities" through R&H price swings $57→$78 | crisis arb case
#48-245 | ch6 | Sherman Act 1890 (John Sherman): cartels + monopolization; retrospective enforcement initially weak | origin law
#48-246 | ch6 | Lamoreaux 1985: 1894-1904 1,800 companies → 93 trusts | consolidation wave data
#48-247 | ch6 | Standard Oil: 10% refining 1870 → 87% by 1907; railroad agreements; Supreme Court dissolution 1911 | monopoly case
#48-248 | ch6 | collusion problem: tacit coordination harder to detect than explicit (criminal) | enforcement asymmetry
#48-249 | ch6 | monopoly problems: inefficient resource allocation, unequal wealth; Microsoft Windows natural monopoly pre-Apple | monopoly economics
#48-250 | ch6 | Clayton Act 1914: price discrimination, tying/exclusive dealing, mergers lessening competition, cartels; punitive damages + injunctions | Clayton scope
#48-251 | ch6 | FTC Act 1914: institutional enforcer | FTC creation
#48-252 | ch6 | HSR 1976: PRIOR authorization from FTC/DoJ — ended retroactive dissolution era | HSR significance
#48-253 | ch6 | FTC doctrine: most mergers benefit consumers; danger = unilateral effects (price rise without coordination) or coordinated effects | merger review logic
#48-254 | ch6 | 2 conditions for anticompetitive effect: substantial post-merger concentration + difficult entry | structural test
#48-255 | ch6 | HSR thresholds: transaction ≥$68.2M; parties: one ≥$136.4M and other ≥$13.6M sales/assets | filing thresholds
#48-256 | ch6 | EU: Treaty of Rome 1957 Art 3 free competition; Merger Regulation 1990 after Continental Can/Philip Morris | EU origin
#48-257 | ch6 | EU 4 areas: cartels, dominance abuse, M&A control, state aid | EU scope
#48-258 | ch6 | EU thresholds: combined global turnover ≥€5B, two parties ≥€250M each; 2/3-in-one-state → national | EU filing thresholds
#48-259 | ch6 | US structure: FTC (civil) + DoJ Antitrust (criminal, federal court); strict separation investigation vs prosecution | US institutions
#48-260 | ch6 | SLC test: substantial lessening of competition; pre vs post-merger comparison | US test
#48-261 | ch6 | HSR 1976 → economics-based: market definition, concentration, entry barriers, efficiencies | economic turn
#48-262 | ch6 | hypothetical monopolist test (1982 guidelines): SSNIP 5% — small but significant non-transitory price increase | market definition tool
#48-263 | ch6 | cross-price elasticities of demand define markets (Brown Shoe 1962) | elasticity method
#48-264 | ch6 | concentration = poor indicator unless extreme; triggers deeper investigation only | structure caveat
#48-265 | ch6 | unilateral effects: >35% combined share = likely significant (US guidelines); FTC more reluctant than DoJ on pure quantitative criteria | share threshold
#48-266 | ch6 | coordinated effects: post-merger collusion likelihood in oligopolies | coordination theory
#48-267 | ch6 | efficiencies: must pass through to consumers (consumer surplus criterion) | efficiency defense
#48-268 | ch6 | Williamson's naive model (late 1960s): cost/benefit tradeoff of monopolization; retail prices fall only with sufficient synergies | tradeoff model
#48-269 | ch6 | non-horizontal: potential competition theory + entry-barrier creation (GE conglomerate example) | vertical/conglomerate review
#48-270 | ch6 | HSR timetable: 15 days all-cash, 30 days share offers; early termination or full period | US review timing
#48-271 | ch6 | second requests: 57-day wait, more common 2001-10 (3.1%→4.5%) — bad news = negative headlines + wider spreads; parties withdraw+refile to reset clock | second-request dynamics
#48-272 | ch6 | EU Merger Task Force: Phase I 25-35 working days (25 no remedies, 35 with); Phase II up to 90 working days +15 (remedies) +20 (stop the clock); remedies deadline P+65 | EU timetable detail
#48-273 | ch6 | EU courts (CFI, ECJ) annul decisions lacking sufficient reasoning | judicial oversight
#48-274 | ch6 | EU uses HHI more: <25% share = no issue; >50% = detailed exam; HHI>1000 + Δ250 or >2000 + Δ150 = investigation | EU structure focus
#48-275 | ch6 | HHI = Σ si² (sum of squared market shares) | formula
#48-276 | ch6 | EU counterweights: buyer power, market fluidity, efficiencies, failing-firm tolerance | EU softening factors
#48-277 | ch6 | EU Phase II %: 6.3% (2001) → 2.6% (2010) → 4.3% (2011) — stricter again | Phase II trend
#48-278 | ch6 | China MOFCOM: triggers (China turnover, decisive influence, asset+share deals, 50-50 JV); thresholds CNY10B combined or CNY2B + CNY400M each in China | MOFCOM scope
#48-279 | ch6 | MOFCOM process: pre-filing 2 weeks → 30-day initial → 90-day further → 60-day further; no response = deemed clearance | MOFCOM timeline
#48-280 | ch6 | MOFCOM: less experienced, less transparent; US+EU cooperate, China does not | coordination gap
#48-281 | ch6 | Caterpillar/Bucyrus: US+EU cleared May 2011 (DoJ second request Jan), MOFCOM 143 days later — spread impact | China-delay case
#48-282 | ch6 | Google/Motorola $12.5B: US+EU Feb 2012 same day; China 3 months later, conditional May 19 2012 | repeat pattern
#48-283 | ch6.3 | remedies: structural (divestitures — whole divisions > individual assets; intangibles via sale/license) vs behavioral (firewalls, anti-discrimination, transparency, non-retaliation) vs hybrid | remedy taxonomy
#48-284 | ch6.3 | "fix-it-first": resolve competition problem before agencies act | proactive remedy
#48-285 | ch6.3 | P&G/Clorox 1969: Supreme Court forced split 11 years after acquisition — potential entrant theory | historic precedent
#48-286 | ch6.4 | country differences: EU-blocked deal can pass US and vice versa; Airtours/First Choice — collective dominance theory failed at CFI (burden of proof) | cross-jurisdiction divergence
#48-287 | ch6.4 | GE/Honeywell: US approved Jul 2001, EU blocked — portfolio effects/bundling theory; DoJ rebutted every claim (GECAS <10% of planes; 3-engine market GE42/PW32/RR27) | landmark divergence
#48-288 | ch6.4 | GE/Hon lesson: US = consumer protection; EU = competitor protection; EU "more strict but less rigorous" | philosophical difference
#48-289 | ch6.4 | efficiency defense (US) vs efficiency offence (EU) — cost synergies read as market power | efficiency asymmetry
#48-290 | ch6.4 | critiques: political application, arbitrary thresholds, rivals drive complaints (Schugart: "keeping prices from falling"), price-concentration link unproven (Posner), oligopoly fragility | antitrust critique list
#48-291 | ch6.5 | competition risk allocation: hell-or-high-water (most restrictive) → best-efforts → disclaimer | clause spectrum
#48-292 | ch6.5 | Medco/ESRX: reasonable best efforts + mutual termination without damages if antitrust refusal | real clause
#48-293 | CS6 Oracle/Sun | Oracle $9.50/sh ($7.1B); Sun rejected IBM $9.40; Oracle cash-rich; US+EU approvals needed | setup
#48-294 | CS6 | Sun voted Jul, US cleared Aug; eve of Phase I end: Sun $9.32 = 1.9% spread | calm before storm
#48-295 | CS6 | EC opened Phase II (Kroes): MySQL open-source vs Oracle proprietary — 85% concentrated market | surprise Phase II
#48-296 | CS6 | Nov 9 statement of objections; 59 US senators wrote to Kroes; Sun announced 3,000 job cuts blaming EC; Sun fell to $8.20 = 13.7% spread | escalation
#48-297 | CS6 | agreement terms: Oracle NOT obliged to complete without foreign antitrust approval, NOT obliged to accept remedies, NOT obliged to appeal — risk entirely on Sun | one-sided risk allocation
#48-298 | CS6 | arb lesson: evaluate buyer's TRUE strategic motivation — escape route analysis | motivation assessment
#48-299 | CS6 | outcome: Oracle offered MySQL remedies (APIs, OEM licenses to 2014, GPL, continued development); EC satisfied — alternatives (PostgreSQL) exist; closed Jan 26 2010 | resolution
#48-300 | ch7 | merger agreement = reference document; documents: DMA, proxy statement (Background of transaction = gold), Schedule TO/14D-9, S-4 (shares), 424B (debt), 8-K, 13E-3 (going-private with affiliate) | document map
#48-301 | ch7 | proxy filed preliminary then definitive; fairness opinions inside | proxy structure
#48-302 | ch7 | buyer shareholder vote required if new shares >20% of pre-deal count | 20% rule
#48-303 | ch7.2 | DMA structure: terms/timing (final-price determination, proration, collar, indicative timetable, PE marketing period) | section 1
#48-304 | ch7.2 | conditions precedent 4 sub-sections: reps & warranties, MAC/MAE, covenants, exogenous conditions (financing + regulatory) | section 2
#48-305 | ch7.2 | covenant breach → buyer may terminate + damages | covenant teeth
#48-306 | ch7.2 | outside date extendable; applicable law choice matters (state law differences in shareholder protection) | boilerplate that matters
#48-307 | ch7.3 | MAC = protection against material adverse change between signing and closing; buyer liable for market risks, target for specific risks | MAC purpose
#48-308 | ch7.3 Disney/Marvel | classic MAC: 8 exclusions (economy, markets, industry, GAAP/law changes, buyer-requested actions, price/volume alone, missed projections alone, stockholder suits) + disproportionate-impact proviso | MAC anatomy
#48-309 | ch7.3 | MAC defined NEGATIVELY — by exclusions; scope reveals balance of power at signing | reading technique
#48-310 | ch7.3 | common exclusions: interest rates, markets, legislation, economy, climate/terrorism/war | standard exclusions
#48-311 | ch7.3 | MAC never quantitative (no x€ or y% thresholds) — deliberate | qualitative by design
#48-312 | ch7.3 | courts unfriendly to strategic buyers' MAC invocations — see them as "regret" | case law tendency
#48-313 | ch7.3 IBP/Tyson | $4.7B; IBP results missed; Tyson invoked MAC; Delaware Chancery refused: definition too broad, sector pro should foresee, long-term impact test | foundation case
#48-314 | ch7.3 | 2-part test: significant material adverse event AND long-term impact on target | MAC test
#48-315 | ch7.3 | Frontier Oil vs Holly 2005: seller couldn't invoke without proving long-term impact | test extension
#48-316 | ch7.3 | Genesco/Finish Line: revenue drop proportional to market conditions = exclusion applies; amicable termination eventually | exclusion application
#48-317 | ch7.3 | Hexion/Huntsman: $28/sh; claimed merged entity insolvency = MAC; judge sided with Huntsman — persistence required; exclusions analysis premature before MAC proven | PE MAC failure
#48-318 | ch7.3 | PE MAC reception warmer (meticulous financial structure) but most crisis cases settled out of court | PE asymmetry
#48-319 | ch7.3 | RTF in PE deals ≈3-5% of deal value; if MAC proven → free walk; if not → fee cap | PE economics
#48-320 | ch7.3 | Harman (KKR/GS) + Acxiom (ValueAct/Silver Lake): invoked MAC on economy; walked at RTF cost | parallel cases
#48-321 | ch7.3 | why qualitative MAC: forces negotiation; few court decisions = pressure to settle | negotiation-device theory
#48-322 | ch7.3 | Sallie Mae/J.C. Flowers+JPM+BofA $25B: College Cost Reduction Act claim; MAC double-negative drafting favored buyers; renegotiation −17% refused; mutual termination + $30B debt refinance | MAC as renegotiation
#48-323 | ch7.3 | Lone Star/AHL: $15.10 → crisis → MAC claim (13 restrictions) → renegotiated $11.75 Oct 12 2007 | price-cut via MAC pressure
#48-324 | ch7.3 | "glorious paradox of the MAC clause: meticulously drafted, bitterly negotiated, exceptionally exercised" | book's best line
#48-325 | ch7.4 | go-shop: target solicits rivals x days; rare after real auctions; used after unsolicited offers; US-specific (illegal in Europe) | go-shop function
#48-326 | ch7.4 | KKR/Del Monte: 45-day go-shop with confidentiality terms and standstill waivers | go-shop text
#48-327 | ch7.4 | go-shop also buys directors time for fiduciary duties | governance rationale
#48-328 | ch7.4 | proxy "Background of the merger" reveals negotiation history (TI/National Semiconductor: Dec 2010 airport meetings → $22-23 → $24-25 → $25) | disclosure goldmine
#48-329 | ch7.4 | break-up fee ≈2-3% of value; compensates buyer for diligence/resources; AT&T/T-Mobile $3B reverse fee example | fee norms
#48-330 | ch7.4 | Officer 2003 (2,511 deals 1988-2000): premium +7% higher WITH break-up fee; also deters counteroffers post-announcement | fee statistics
#48-331 | ch7.4 | Apax/Kinetic tiered fee: $51.8M excluded party vs $155.4M otherwise | tiered structure
#48-332 | ch7.4 | matching rights: preferential right to outbid; procedure = notice, 3 business days, info sharing; can favor target if rival raises hugely to knock out initial buyer | matching mechanics
#48-333 | ch7.4 | 3PAR matching clause: 24h disclosure, 3-day match window | real example
#48-334 | ch7.4.4 | specific performance: judicial force-close; in LBOs limited to EQUITY commitment (financing often the actual problem) | SP limitation
#48-335 | ch7.4.4 | Apax/Kinetic SP text: conditional on conditions met + debt funded + closing date passed; no damages beyond Parent Fee | SP drafting
#48-336 | ch7.4.5 | dissenters' rights: minority can demand court fair-value appraisal; long/expensive, rarely used | appraisal rights
#48-337 | ch8 | other risks: admin authorizations, political, natural disaster, fraud; always assess (i) non-completion odds (ii) timetable impact on spread | chapter frame
#48-338 | ch8 | CFIUS est. 1975 (Ford); investigates ALL foreign acquisitions of US cos regardless of voluntary declaration | CFIUS basics
#48-339 | ch8 | Safran/L-1: $1.2B biometrics; CFIUS second phase 45 days; parties withdrew+refiled to reset clock (common tactic); 30% premium fear; proxy-board remedy; closed Jul 25 2011 = 10 months | CFIUS case
#48-340 | ch8 | Huawei blocked 2008+2010 (government links) | CFIUS politics
#48-341 | ch8 | sector authorities: FCC (telecoms), FERC (energy, independent), PSCs (state utilities) | US sector stack
#48-342 | ch8 | AT&T/Centennial: Puerto Rico 40% share problem; AT&T 23% of América Móvil (Slim) → 70% block concern; cleared only after Louisiana/Mississippi divestiture to Verizon | FCC remedy case
#48-343 | ch8 | AT&T/T-Mobile $39B: announced expecting ≥1 year of hurdles | anticipated delay
#48-344 | ch8 | Duke/Progress $26B: FERC still waiting for info end of Aug → decision pushed | FERC delay
#48-345 | ch8 | PSCs: Energy East needed NY/ME/CT/MA; NY took >1 year, went up to Hillary Clinton via Spanish ambassador | PSC politics
#48-346 | ch8 | Canada Investment Act: foreign investment needs "net benefit"; BHP/PotashCorp C$39B blocked Nov 3 2010 — Saskatchewan royalties + nationalist politics (Harper quote) | Canada case
#48-347 | ch8 | BHP "Pledge to Saskatchewan" (HQ, local programs, suppliers) insufficient; withdrew in 10 of 30 days | failed remedy
#48-348 | ch8 | Danaher/Ingenico: French minister Besson threatened block via Safran's 22% stake | France protectionism
#48-349 | ch8 | France strategic-sectors list born from PepsiCo/Danone 2005 scare; Solvay/Rhodia 2011 applied it | list origin
#48-350 | ch8 | political risk cases: Corriente (Chinese buyers; Ecuador-China fallout spiked spread 12%+ — deal unaffected, arbs who held got paid) and Anvil/Minmetals (Gécamines extraction demand; DRC elections delay; $55M concession payment; closed) | political noise vs substance
#48-351 | ch8 | political risk anticipatable somewhat (elections, instability) but hard to evaluate | risk framing
#48-352 | ch8 | Apache/Mariner: announced Apr 15 2010, 5 days before BP Deepwater Horizon; 30% cash/70% shares; spread 1.2% → 12% in 6 weeks; those who judged "deal survives" made excellent returns | disaster case
#48-353 | ch8 | disaster response framework: (i) threatens completion → sell; (ii) deal likely survives → add at better spread | binary judgment drill
#48-354 | ch8 | Diamond Foods/P&G Pringles: $2.35B; Oct doubts → completion pushed to H1 2012 → share fell (payment partly in DF shares) → Feb 8 restatement + CEO/CFO fired → MAC (multi-year impact + management change clauses) → P&G walked without damages → Kellogg's bought for $2.7B 6 days later | fraud case full arc
#48-355 | ch8 | unusual MAC clauses in DF deal: >2-year impact AND senior management employment change both MACs | clause specificity mattered
#48-356 | ch9 | hostile deals small % but most attention (Roche/Illumina, BHP/Potash, Sanofi/Genzyme) | chapter frame
#48-357 | ch9 | Jensen&Ruback 1983: takeover threat disciplines managers — market sanctions bad management | governance theory
#48-358 | ch9 | inefficiency theory: weak performers targeted (Ambrose&Megginson 1992: low institutional ownership pre-bid; Hasbrouck/Palepu: growth+MTB+debt+size deter; Dahya&Powell: high turnover, low profitability) | target theory 1
#48-359 | ch9 | investment opportunities hypothesis: targets just have attractive development (Schwert 2000: not less efficient) | target theory 2
#48-360 | ch9 | target profile not fixed; governance quality ≥ recent performance | synthesis
#48-361 | ch9 | parties: buyer (sets benchmark), target (NOT homogeneous: managers vs board, independent vs affiliated directors, majority vs minority shareholders), other buyers (white knight = total control; white squire = blocking stake), arbitrageurs (often most influential) | cast of players
#48-362 | ch9 | Wyser-Pratte 1982 quote: arb commits to the DEAL, not the security — risk of the deal, not the market | defining arb quote
#48-363 | ch9 | attack strategies: street sweep (buy float), drop-and-sweep (post-failure panic buying), toehold block, tender offer (principal), board approach ladder (Saturday night special → bear hug → strong bear hug → super-strong bear hug → godfather), proxy contest/consent solicitation, legal battle to remove defenses | attack menu
#48-364 | ch9 | 4 attack-selection factors: management/board attitude, power distribution (blocks → dialogue; fragmented → tender), defense strength, rival-buyer likelihood | strategy selection
#48-365 | ch9 | price game theory: synergies expand win-win zone (P/E and DCF versions); deterrence equilibria (Selten 1975) | pricing frameworks
#48-366 | ch9 | high offer: ends competition, fast; risk: never knows if lower was possible (fear of counteroffers + impatience) | pricing choice 1
#48-367 | ch9 | low offer: saves money, risks war + defenses + length | pricing choice 2
#48-368 | ch9 | arb price question: participate now vs await rival offers, weighted by failure loss | arb version of pricing
#48-369 | ch9.2 | disclosure: Rule 13-D 5% within 10 days; Williams Act 20-day min; +10 days auto-extension on rival bid; first 10 days withdrawal right; PRO RATA allocation (no first-mover reward) | US tender rules
#48-370 | ch9.2 | board duties: equality + loyalty; materiality disclosure (Amylin/Bristol-Myers non-disclosure → Icahn suit) | disclosure duties
#48-371 | ch9.2 | Revlon duties (1986, Perelman/Pantry Pride $53): once sale inevitable, board = auctioneer maximizing price; $2.3B outcome | Revlon doctrine
#48-372 | ch9.2 | business judgment rule: judges defer; plaintiff must prove breach of objectivity/equality | judicial deference
#48-373 | ch9.3 | defenses: preventive (buyer-agnostic) vs during-offer (buyer-specific); combinable | defense taxonomy
#48-374 | ch9.3.1 | staggered board: 1/3 elected yearly → 3 years to replace; Harvard Law School SRP campaign → 1/3 of S&P 500 staggers destaggered Q1 2012 | stagger mechanics
#48-375 | ch9.3.1 | stagger evidence split: value erosion (Bebchuk&Cohen 2005, Masulis 2006) vs no better protection (Becher/Bates/Lemmon 2007) | academic split
#48-376 | ch9.3.1 | fair-price provision: kills two-tier freeze-out offers (fast majority at high price + minorities at low) | fair-price function
#48-377 | ch9.3.1 | supermajority (85% vs 51/67%): minority veto power; at minimum delays | supermajority function
#48-378 | ch9.3.1 | dual-class recap: 10 votes class A vs 1 class B; blocks via management allocation; exceptional dividend compensates others | dual-class mechanics
#48-379 | ch9.3.1 | golden parachutes: retention + alignment vs mediocrity reward; research inconclusive | parachute debate
#48-380 | ch9.3.1 | ESOP: pension fund inside share capital = employee voting block | ESOP defense
#48-381 | ch9.3.1 | poison pill: trigger % → others buy below market → dilution; adopted any time; litigated almost systematically → buys time; board can revoke → negotiation leverage; chewable variant dissolves at high enough offer | pill mechanics
#48-382 | ch9.3.1 | Clorox/Icahn pill: >10% trigger, 2× exercise value rights; Icahn stuck at 9.4% | pill example
#48-383 | ch9.3.1 | pill adoption correlates with improving prospects; research inconclusive on wealth effects | pill evidence
#48-384 | ch9.3.2 | crown jewel: sell key assets to friendly party — destroys deal economics; Macmillan/KKR 1989 Delaware SC struck it down (disproportionate, unfair price) → practice died | crown jewel case
#48-385 | ch9.3.2 | litigation: slows process, raises cost, forces disclosure, multi-jurisdiction amplification; buyer countersues | litigation function
#48-386 | ch9.3.2 | just-say-no: US-only board refusal; Airgas/Air Products saga: $60→$63.50→$65.50, 3 board seats won Sep 2010, meeting acceleration attempt, Delaware Chancery + eventually higher resolution | just-say-no case
#48-387 | ch9.3.2 | Pac-Man: target counterbids buyer; Martin-Marietta/Bendix 1982 — both ended up controlling each other; Allied Corporation white-knight share swap untangled | Pac-Man case
#48-388 | ch9.3.2 | asset restructuring: disposals/floats/liquidations destroy buyer synergies OR fund defenses (greenmail, dividends, buybacks); asset purchases make target unattractive; competition issues in horizontal deals | restructuring menu
#48-389 | ch9.3.2 | white knight (friendly full buyer, keeps structure) vs white squire (minority blocking stake) | definitions
#48-390 | ch9.3.2 | going-private/LBO defense: management + PE take private; declined vs strategic buyers (synergies justify higher premiums) | LBO defense
#48-391 | ch9.3.2 | greenmailing: buy back raider's block at premium; now forbidden in some states, banned in many charters | greenmail status
#48-392 | ch9.4 | UK: City Code General Principle 3 — board must not deny shareholders judgment; passivity rule; Art 21.1 prohibitions (share issues, option issuance, major asset sales, out-of-ordinary contacts) | UK passivity
#48-393 | ch9.4 | UK board CAN: argue inadequacy, seek white knights/squires | permitted defenses
#48-394 | ch9.4 | Cadbury/Kraft: Roger Carr reaction → 2011-09-19 Code changes: named bidder at negotiation start, put-up-or-shut-up by day 28, break-fee ban reconfirmed | post-Cadbury reform
#48-395 | ch9.4 | Carr's 3 proposals rejected: 0.5% disclosure, 60% acceptance threshold, strip voting rights from offer-period purchases | reform debate
#48-396 | ch9.4 | hedge funds took 31% of Cadbury during offer (vs 5% before) | arb participation scale
#48-397 | ch9.4 | UK table: mandatory bid 30%, 100% scope, squeeze-out >90% | UK thresholds
#48-398 | ch9.4 | continental Europe: balance even; shareholders' meeting must authorize defenses during offer; reciprocity clause exception (if buyer exempt or takes equivalent measures) | continental regime
#48-399 | ch9.4 | country thresholds: Germany BaFin 30%/95% squeeze; Belgium CBFA 30%/95%; Spain CNMV 30+50%/90%; France AMF 30%+2%/yr creep, 95%; Italy CONSOB 30%+3%/yr, 95%; NL AFM 30%/95%; Switzerland COPA 33.3%/98% | threshold table
#48-400 | CS9 Sanofi/Genzyme | Termeer 64yo; Allston viral contamination, share $83 (2008) → $47; Icahn proxy fight → 2 board seats Jun 9 2010; pharma patent cliff (Plavix/Taxotere/Stilnox = 20% revenue by 2013) | context
#48-401 | CS9 | Sanofi strategy: buy ready-made research; biotech model = research outside, marketing inside | industry shift
#48-402 | CS9 | Jul 2 rumors "around $20B"; banks (GS/CS) advised: not right time to sell; bear hug letter Jul 29 $69 (38.4% premium) | opening moves
#48-403 | CS9 | Genzyme rejection Aug 11: Alemtuzumab pipeline + manufacturing recovery undervalued | defense rationale
#48-404 | CS9 | Aug 29 letter made $69 public; Sep 20 Termeer-Viehbacher meeting: $69-80 range floated, Termeer refused to anchor | negotiation standoff
#48-405 | CS9 | Oct 4 tender launched $69; Dec 14 extended; mid-Dec CVR rumors; Feb 16 2011 deal: $74 + CVR up to $14 | resolution path
#48-406 | CS9 | CVR structure: $1 FDA approval + $1 production + $1/$2/$3/$4 sales milestones ($1.8B/$2.3B/$2.8B Lemtrada) | milestone ladder
#48-407 | CS9 | Genzyme defenses assessed: poison pill had EXPIRED 2009, board destaggered 2006 (85% shareholder vote), MA statute not opted — all reactivatable but politically hard | defense inventory
#48-408 | CS9 | Sanofi Nov 8 letter: threatened fiduciary-duty framing against stagger/pill/MA-statute activation | pressure letter
#48-409 | CS9 | white knight absent: Takeda rumored $82; J&J/GSK/Novartis/Pfizer/Roche all occupied; $20B size + FDA consent decree limited suitors | knight scarcity
#48-410 | CS9 | stand-alone strategy obstacles: activists (Icahn ~$55, Relational ~$60 cost) wanted cash NOW; arb funds growing; historic holders (Fidelity/Invesco) broke away after lowered forecasts + FDA fines | shareholder coalition analysis
#48-411 | CS9 | price-gap bridge: big pharma P/E pessimistic + dividend vs biotech optimistic no-dividend → CVR = risk-sharing device | CVR as bridge
#48-412 | CS9 | Lemtrada valuation gap: Genzyme saw $3.5B peak sales vs Sanofi/analysts $700M | 5× disagreement
#48-413 | CS9 | deal codenames "Grand Cru": Petrus = Sanofi, Margaux = Genzyme; Viehbacher wine-bet on CVR payments | color
#48-414 | CS9 | Jul 28 2011: FIRST CVR payment ($1, most secure) declared unlikely → CVR fell >40% — aggressive milestones confirmed | CVR risk realized
#48-415 | CS9 | spread went NEGATIVE after improved offer (expected counterbid?) then converged to zero | negative spread instance
#48-416 | ch10 | LBO = debt-financed purchase in tax-efficient framework, management + specialist investors; financial + fiscal + legal + managerial leverage | LBO definition
#48-417 | ch10 | LBO volumes: US $11B (2000) → $272B (2007) → $22B (2009); funds raised peaked $383B 2007 | cycle data
#48-418 | ch10 | types: MBO (management buys), MBI (fund brings outsiders), OBO (majority squeezes minority) | type taxonomy
#48-419 | ch10 | PE edge: debt discipline, tax shield, control-alignment (KKR board seats), less regulation, long-term outlook | PE value creation
#48-420 | ch10 | target criteria: steady cash flow, mature sector, strong position, entry barriers, no disruptive innovation, committed management, profit improvement scope, EBITDA→FCF conversion (low capex/WC — retail ideal negative WC) | LBO target screen
#48-421 | ch10 | funds: commitment 10-12y, invest 4-5y, divest 4-5y; LPs = pensions/insurance/FOFs/family offices | fund structure
#48-422 | ch10 | return sources: leverage (example: $1B co, $500M debt, $100M/yr paydown, sell flat at n+5 = 15%/yr equity), multiple expansion, profit growth, build-ups | return decomposition
#48-423 | ch10 | PE economics: 2% management fee + 20% carry over 8% hurdle; team buys into carry ~1% | fee structure
#48-424 | ch10 | fund size→deal size: €500M fund invests €50M → €100-200M deals; sector specialists (Apax TMT, Colony property, Lion retail, Macquarie infra) | fund classification
#48-425 | ch10 | Converteam case: bought from Alstom 2005 loss-making → GE sold it $3.2B Mar 2011 — one of biggest French LBO gains | turnaround example
#48-426 | ch10 | debt split: senior ~40% of price (tranche A amortizing 6-7y + B bullet ≤7y, covenants) + subordinated (mezzanine or HY bonds; Europcar/Rexel/Pages Jaunes/Picard) | LBO financing
#48-427 | ch10 | management package: warrants tied to fund ROI; stick = debt amortization, carrot = carry participation | incentive design
#48-428 | ch10 | exits: IPO, sale to industrial, sale to another fund, bankruptcy (insufficient cash flow + no rescue agreement); conditions at exit = market-dependent | exit taxonomy
#48-429 | ch10.2 | PE origins: Kohlberg/Kravis/Roberts at Bear Stearns; Stern Metals 1965 $9.5M ($500K equity); family sold stake 4y later for $4M profit | founding story
#48-430 | ch10.2 | conglomerate break-ups 1970s = second transaction type | historical driver
#48-431 | ch10.2 | Bear Stearns refused scale-up 1976 → KKR founded; first fund $38M 1978 | KKR birth
#48-432 | ch10.2 | Gibson Greetings 1982: $1M equity of $80M → $330M IPO 16 months later | legendary leverage
#48-433 | ch10.2 | 1980s: 2,000+ LBOs; Milken/Drexel junk bonds financed them; Bain 1984, H&F 1984, Blackstone 1985, Carlyle 1987 | boom decade
#48-434 | ch10.2 | RJR Nabisco/KKR $31B 1988 — largest for years; bid battle vs Ross Johnson management group; post-crisis KKR invested another $1B | landmark deal
#48-435 | ch10.2 | explosion 2003-07: ~20% of US M&A, >$1,000B; 9 of 10 biggest LBOs 2006-07 (TXU $44B KKR/TPG/GS; Equity Office $38B Blackstone; HCA $33B KKR/Bain/ML) | peak era
#48-436 | ch10.2 | SunGard 2005: 7-PE consortium $11.5B; financing condition withdrawn (target benefit) → $300M RTF inserted — historic first, template for industry | SunGard precedent
#48-437 | ch10.2 | summer 2007: lending conditions ended PE dominance | cycle turn
#48-438 | ch10.3 | LBOs riskier for arbs than strategic deals: no synergies, financial-return motive; worsened conditions → PE pulls out (reluctantly or deliberately); wider spreads compensate | risk differential
#48-439 | ch10.3 | financing analysis: package aggressiveness (debt/equity ratio), bank+sponsor commitment stage, banking pool solidity + fund reputation | LBO financing screen
#48-440 | ch10.3 | competition risk minimal unless fund consolidating portfolio sector | LBO antitrust
#48-441 | ch10.3 | clause focus: MAC drafting, RTF amount/language (many US LBOs = pure options), go-shop hopes | LBO legal screen
#48-442 | ch10.3 | Neiman Marcus 2005 (TPG/Warburg): tiered RTF — low if financing fails, high if pulled for any reason | tiered RTF innovation
#48-443 | ch10.3 | management conflict: choose current shareholders vs new partners; US fix = independent committee + majority-of-the-minority vote | governance protection
#48-444 | ch10.3 | France weaker: Apax/GFI "curious" package; Cinven/Sperian €70 → Honeywell €117 proved biased process | French contrast
#48-445 | CS10 Del Monte | KKR+Centerview+Vestar $19/sh ($3.7B+) Nov 25 2010; 45-day go-shop; equity $1.7B (27%) + $2.5B term + $500M RCF + $1.6B bridge; banks BofA/ML/Barclays/JPM/MS | deal structure
#48-446 | CS10 | rumors 2 days pre-announcement materialized over HALF the premium | leak-run-up data
#48-447 | CS10 | timeline: PE approach Jan 2010 → 5 PE contacted → Mar preliminary offers rejected → Oct KKR/Centerview → Nov due diligence + Vestar added → Nov 24 final $19 | process history
#48-448 | CS10 | fees: go-shop break $60M; other break-up $120M; KKR RTF $249M | fee stack
#48-449 | CS10 | go-shop ended Jan 8 2011 empty; approvals formality (food competitive, MOFCOM cleared end Jan) | smooth phase
#48-450 | CS10 | Delaware judge POSTPONED vote 20 days (Feb 15 → Mar 7) over Barclays dual role: advisor to seller + lender + added Vestar to consortium despite confidentiality agreements; ~$24M extra fees | conflict case
#48-451 | CS10 | judge: "surreptitious and unauthorized pairing of Vestar with KKR materially reduced the prospect of price competition"; nullified $120M fee; refused to block (don't leave shareholders without offer) | ruling quotes
#48-452 | CS10 | Macmillan 1989 specter: manipulating bidding process behind board's back | precedent invoked
#48-453 | CS10 | staple financing = bank advising seller offers financing to buyers — inherent conflict | concept
#48-454 | CS10 | vote 99% in favor Mar 7 2011; Oct 7 2011: Del Monte + Barclays paid ~$90M (~$0.30/sh) settlement, denied wrongdoing | aftermath
#48-455 | conclusion | arbitrageur = multi-skilled: financial, legal, fiscal, accounting, industrial, strategic aspects | skill profile
#48-456 | conclusion | safest deals objectively = narrowest spreads; mispriced spreads = the edge (safe-but-priced-risky, or dangerous-but-priced-safe → bet against) | edge definition
#48-457 | conclusion | triangle game theory: buyer threatens pullout (lower price, dissuade arbs), target creates bidding war (attract arbs, buy higher) — arbs are ultimate judges, courted or manipulated | meta-game
#48-458 | conclusion | 2007 crisis changes: higher failure rate punished leveraged players ("no free lunch"), prop desks exited (market purified — Buffett tide quote), announced deals better quality | structural shift
#48-459 | conclusion | strategy delivers consistent uncorrelated alpha over decades — "classic, timeless, indispensable" | final verdict
#48-460 | glossary | alpha, beta, bid-ask, break-up fee, bridge loan, Chinese deal, collar (FX/FV), conditions precedent, covenant, dual-track, efficiency defense/offence, flowback, go-shop, HHI, just-say-no, MAC, matching rights, Pac-Man, passivity rule, poison pill, put-up-or-shut-up, RTF, specific performance, squeeze-out, top-up | glossary consolidated
#48-461 | refs | key studies index: Mitchell&Pulvino 2001, Baker&Savasoglu 2002, Branch&Yang 2003/2006, Officer 2003/2007, Jetley&Ji 2010, Wei 2011, Hsieh 2002/2005, Cornelli&Li 2002, Gomes 2001, Kirchner 2009 | bibliography map

## 10 Trade2 takeaways
#48-T1 | ASYMMETRIC PAYOFF: limited spread gain vs large loss on failure (Mitchell&Pulvino naked-put profile) — Trade2 position sizing must mirror option-selling R:R discipline; wins small, losses capped structurally, never let one event blow the book.
#48-T2 | ANNUALIZED-RETURN SENSITIVITY: Pharmasset 5.94%-14.15% purely from close-date assumption — Trade2 bake-bar must record assumption ranges, not point estimates; assumption hygiene = result validity.
#48-T3 | SPREAD = PROBABILITY GAUGE: market-implied success odds updated in real time; Trade2 signals should be treated as probabilities with uncertainty, never binary truths.
#48-T4 | FAILURE = LIQUIDITY CRISIS: everyone exits same door (Hsieh); Trade2 exit logic must not assume liquidity when a common event triggers simultaneous exits — congestion is the risk.
#48-T5 | EMBEDDED OPTIONALITY: elections/proration/collars/CVRs hide options in "fixed" terms — enumerate every contingency knob before trusting a quoted return.
#48-T6 | RENEGOTIATION-DOWN RISK: MAC clauses = deal beta; qualitative clauses designed for negotiation not exercise (Lone Star $15.10→$11.75); commitments with cheap exit options are weaker commitments.
#48-T7 | FALSE SIGNALS MOVE PRICES: Grande Cache baseless short report −10%; Ecuador news spiked unrelated Corriente — Trade2 must distinguish noise from substance before reacting to scary headlines.
#48-T8 | BASE RATE FIRST: ~90% complete (95% friendly); skill = avoiding the 10%, not picking winners — Trade2's edge is negative-selection discipline, mirroring arb "avoid bad deals" doctrine.
#48-T9 | APPROVAL STACK = RISK STACKING: every additional regulator (CFIUS/FERC/FCC/PSC/MOFCOM) adds months and tail risk; complexity compounds delay risk — simplest path wins.
#48-T10 | TRACK RECORD HONESTY: arb skill takes 3-5 years to separate from luck; Wei 2011 shows adjusted returns may be beta — Trade2 bakes must separate genuine edge from market beta before claiming alpha.

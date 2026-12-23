# BOOK 59 — unknown_springer_9783031572388 = Müsgens & Bade, "Energy Trading and Risk Management" (Springer, 2024)

- Source: books/unknown_springer_9783031572388.pdf → unknown_springer_9783031572388_fulltext.txt (7,864 lines)
- Status: READ_COMPLETE_EXP313 — zero-miss stride read (front matter + Ch1 products/markets + Ch2 platform trading + Ch3 portfolio management + Ch4 risk management + glossary tail; coverage chunks: 0-1440, 1500-1750, 2500-2750, 3500-3750, 4460-4700, 4800-5050, 5600-5850, 6100-6270, 6278-7300, tail-30)

## Identity resolution
unknown_springer_9783031572388 resolved via Springer DOI 10.1007/978-3-031-57238-8 (printed in chapter footers): F. Müsgens and A. Bade, Energy Trading and Risk Management, Springer Nature Switzerland AG 2024. 4 chapters: (1) Introduction, (2) Products and Markets, (3) Portfolio Management, (4) Risk Management.

## TORCH entries

#59-1 [T] Energy commodity curve structure: short-term products (daily/weekend/weekly), medium-term (front month most liquid, far quarters least), long end (front year most liquid, then summer/winter products less liquid than front year). Liquidity decays monotonically with tenor — Fig 2.14.

#59-2 [T] Long-term contract pricing = expected spot price over delivery period ± risk premium (literature agrees premium exists, disagrees on sign). Today's spot price is nearly irrelevant to front-year pricing — only expectations of future system state matter; renewables abundance tomorrow does not move front-year because next year's weather is unknown (forecasts/expected averages only).

#59-3 [T] Pay-off profile of forwards/futures is linear (long forward bought at 25 €/MWh: profit = spot − 25); buyer has right AND obligation to take delivery — unlike options where exercise is a choice. Forwards vs futures: futures exchange-traded/standardised with daily margin cash flows; forwards broker-traded, settled per EFET framework (payment on 20th of month following delivery month).

#59-4 [T] Bid-ask spread as liquidity measure: smaller spread = higher liquidity; trade occurs when buyer pays best offer or seller hits best bid. Order book depth is the second liquidity measure.

#59-5 [T] OTC broker platform tradeoffs vs exchange: (1) credit risk with counterparty (no central counterparty, identities disclosed at latest upon quote acceptance), (2) negotiable transaction costs, (3) no anonymity, (4) less regulated/less transparent. Broker platforms suit non-standard sizes (e.g. 1 MW instead of 5 MW standard) and illiquid products via voice brokering.

#59-6 [T] Spark spread / merit-order plant economics: gas plant profit = power price − (gas price / efficiency + CO2 allowance cost); plants run only the profitable hours (when power > variable cost), so they can be profitable even if variable cost exceeds base price. Load forecast structuring: split forecast load into tradable standard products (baseload/peak blocks per quarter) + residual procured on spot (Figs 3.13-3.15).

#59-7 [T] Dynamic stop-loss limit procurement system: reference price (e.g. base price) sets a dynamic stop-loss trigger that determines WHEN to buy each quarterly baseload block — systematic staged procurement rather than one-shot buying.

#59-8 [T] European intraday market structure: trading time ends minutes before physical delivery (capacity market d−1 07:30, energy market h−45 for one example); quarter-hourly intraday prices are MORE volatile than hourly, price range within a single hour can be extreme (0 to ~high). ID1 = weighted average price of last trading hour. Continuous intraday minimises balancing-group shortfalls/surpluses as weather forecasts and outages shift the open position quarter-hour by quarter-hour.

#59-9 [T] Balancing markets harmonisation (as of Dec 2022): FCR (capacity-only, core-European cooperation, 30s full activation, frequency-measured automatic reaction), aFRR via PICASSO, mFRR via MARI, RR via TERRE — all energy markets compile into Common Merit Order List (CMOL); capacity auctions stay national via TSOs. Market time units: FCR capacity 4h blocks, aFRR/mFRR/RR energy 15 min.

#59-10 [T] Reserve product specifics (Nordic example): FFR (profil & flex), FCR-N, FCR-D scored merit-order based; aFRR capacity has merit-order list but activation pro-rata by TSO until harmonised Nordic aFRR energy market / PICASSO connection. Small plants may skip balancing markets entirely due to hardware + prequalification costs.

#59-10b [T] Plant dispatch as mixed-integer optimisation: maximise profit margin subject to technical + operational constraints; output = hourly dispatch across DA/intraday/balancing markets plus fuel purchase and CO2 volumes (daily/monthly/annual resolutions).

#59-11 [T] Eight relevant energy-sector risks (Fig 4.1 risk matrix, probability × damage): price risk (high prob, high damage), credit risk (HIGHEST potential damage of all), product liquidity risk, volume risk, imbalance/shape risk, counterparty/marketorganisation risk, system risk, (storage/transport failure excluded as infrastructure-specific). Price risk ∝ open position size × forward price volatility (daily volatility = stdev of daily log returns; log returns preferred: additive over time, more stable).

#59-12 [T] Credit risk mitigations stack: diversify counterparties ("don't put all eggs in one basket" — one Belgian/Dutch trading house went bankrupt from a single big client default), netting agreements (insolvency administrator cherry-picks valuable contracts absent netting — with netting only the difference is owed), margin calls and collaterals.

#59-13 [T] RISK CAPITAL doctrine: risk capital = how much a company can afford to lose; once gone, close all positions, realise loss, stop trading. But waiting until loss exceeds risk capital is wrong — closing takes time (overnight end-of-day process, morning risk report, voice brokering delays), and during that time losses grow beyond capital. Therefore risk management must be PROACTIVE and forward-looking: keep potential future loss below REMAINING risk capital. Risk indicators = measurable early-warning variables, monitored constantly.

#59-14 [T] Stress value = portfolio value change day-to-day in an EXPECTED WORST CASE (max historical daily price change × open position). Example: 15% worst-case change × 10 MW base × 8784h × 29.14 €/MWh = €383,949. If current loss €700k and risk capital €1M, position must be closed proactively because worst case tomorrow would breach capital.

#59-15 [T] VaR = max loss under normal conditions at confidence level over horizon (1-day 99% VaR example: 300 trading days of % changes → discard worst 3 (1%) → 4th worst = €42,417). Historical simulation: intuitive, accurate IF history representative, but needs long history and fails in abnormal markets / structural breaks. Monte Carlo: draw returns from assumed distribution r~N(μ,σ) (μ,σ from history or expert-adjusted conservatively). Analytical method also exists. Historical simulation is easier to implement than Monte Carlo.

#59-16 [T] Credit risk = rebuy/resale risk + free delivery exposure. Worked example: 50 MW baseload sold at 105 €/MWh, delivery Jan-Apr, EFET payment 20th of following month, market falls to 100: valuation 20/02 before first payment → resale risk = 69 days × 50 MW × 24h × 5 € = €414,000; free delivery exposure = 51 days × 50 MW × 24h × 105 € = €6,426,000; total credit risk €6,840,000. Neither component can go negative (no chance, only loss).

#59-17 [T] Credit risk time dynamics (Fig 4.14): resale risk peaks just BEFORE delivery starts (max undelivered energy exposed), then declines to zero at delivery end; free delivery exposure starts at delivery start, peaks just before each monthly payment, saw-tooths down after each payment, hits zero at final payment (20 May). Continuing delivery after a missed payment adds €126,000/day exposure — customary but costly.

#59-18 [T] Expected credit risk factors: contract volume (5 MW front-year at 100 €/MWh = €4.38M financial volume), price volatility, time between contract conclusion and delivery start, credit rating of counterparty (ratings → credit limits per counterparty).

#59-19 [T] Risk management implementation from scratch (Ch 4.5): analyse organisational chart → review all processes touching the open position (procurement contracts/EFET, portfolio of signed contracts, counterparty selection rules; sales client structure, interruptible loads, creditworthiness, churn/volume risk) → determine + allocate risk capital (split credit/price/other, credit by counterparty rating, price by loss limits per desk) → monitor limits → codify everything in a RISK MANUAL defining each actor's rights/obligations (which markets/products a trader may trade).

#59-20 [T] Middle office independence principle: risk controlling/management must sit in middle office SEPARATED from front office because traders underestimate risks and overestimate opportunities, exacerbated by bonus incentives. Back office validates trade entry, confirmations, settlements, cash flow. Front/portfolio/analysis teams per commodity; central functions shared.

#59-20b [T] Risk capital is contested internally: every unit (power traders, gas traders, sales wanting new-client business) lobbies for it since capital enables positions/bonuses; allocation by strategic focus (e.g. municipality expanding regionally) or by maximising expected return on risk capital.

#59-21 [T] Parcel trading / package discount analogy from equities applies to energy: large-quantity owners trade in parcels and grant price discounts when motivated sellers unload — relevant to portfolio management at scale.

#59-22 [T] TSO operational load: keeping the grid stable with trading only minutes before delivery on a complex physical system requires enormous TSO work — physical and financial layers are tightly coupled in power (unlike pure financial markets).

## 10 takeaways
1. Every long-term energy contract is a bet on expected spot over the delivery period; today's spot barely matters at the long end.
2. Liquidity decays with tenor: front month/front year are the reference liquid points of the curve.
3. Futures (exchange, margined, anonymous) vs forwards (broker, EFET settlement, credit risk) have near-identical payoffs but very different risk plumbing.
4. Credit risk can carry the highest damage of all energy risks — a single counterparty default can chain-react into the creditor's bankruptcy.
5. Risk management is about probabilities, not totals: keep potential future loss under REMAINING risk capital, proactively, using risk indicators.
6. Stress value (worst-case daily change × position) is the simplest forward-looking check; VaR (historical/MC/analytical) adds confidence-level probability framing.
7. Credit exposure splits into resale/rebuy risk (undelivered energy × price move) + free delivery exposure (delivered-but-unpaid at contract price) — both peak at different contract phases.
8. EFET-standard payment lag (20th of following month) creates month-long uncollateralised exposure cycles.
9. Middle office must own risk control independently of front office — incentive misalignment is structural, not accidental.
10. A risk manual + risk capital allocation + limit monitoring is the minimum viable institutional risk framework; every business unit competes for the same finite risk capital.

## Duplicates / cross-refs
- VaR framework parallels Bacon's portfolio management treatment (BOOK 35) and Harris Trading and Exchanges' market-structure lens.
- Middle-office independence echoes CFA-style risk governance from essentials_portfolio_mgmt (pending read).
- Spark spread economics connects to futures/options payoff material in Natenberg (pending zip extract).

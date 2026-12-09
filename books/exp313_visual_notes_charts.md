# exp313 VISUAL SWEEP - Book 1: charts (Ashwani Gujral - How to Make Money in TA, 3rd ed)

Method: embedded chart images extracted from PDF (169 chart-size images >300x250),
4-up contact sheets at native resolution, analyzed visually per sheet.
Pipeline: pymupdf extract -> PIL 2x2 sheets -> visual analysis (analyze_image).
Status: sheets 00-29 done (120/169 charts), remaining 13 sheets (30-42) next turn(s) (per-turn visual-call limit 20).

## Sheet map
x4, x30 = cover art. Chart order file: /workspace/.vsweep/charts_chartimgs.json (sandbox).

## Findings (sheet 00-12)

- x131 (p53) Bharti Tele line chart Nov2006-Nov2007: uptrend, correction, continuation; blue/red trendlines marking trend & correction channels. Lesson: trend continuation after correction.
- x135 (p54) Bharti Tele candlestick Jan-Mar 2007: strong uptrend higher highs/lows, uptrend channel drawn.
- x142 (p56) Bharti Tele: uptrend with pullback to support; buy pullback continuation.
- x183 (p74) Ispat Alloys: trend example (line chart).
- x186 (p75) Bharti Telco daily candles+volume: uptrend HH/HL.
- x189 (p76) Essar Oil daily: DOWNTREND with ADX(14) panel annotated "Very Strong Trend / Weakening / Strengthening" — ADX/DI trend-strength teaching chart.
- x192 (p77) daily: uptrend with ADX(14) panel, weakening/strengthening labels.
- x205 (p83) ICICI Bank line: trending vs consolidation phases marked with blue trendlines. Lesson: phase identification.
- x210 (p85) Camlin: uptrend with descending trendline resistance drawn.
- x219 (p88) Pfizer: downtrend with blue circle at bottom; descending trendline — reversal point identification.
- x222 (p89) daily Jul-Mar: downtrend with descending trendline, points 1,2 marked — trendline touch sequence.
- x225 (p90) Ansal Housing candles+volume Jul-Mar: UPTREND with rising trendline touches labeled 1-4. Lesson: sequential higher lows = trendline support.
- x228 (p91) CNX IT Index line: uptrend with rising trendline, TWO circled corrections. Lesson: buy pullbacks to trendline in uptrend.
- x233 (p93) Balrampur Chini Oct1999-Mar2000: downtrend, descending trendline, circled reversal + arrows — trendline break reversal.
- x238 (p95) Pfizer Aug2007-Mar2008: downtrend LH/LL, blue downward trendlines.
- x279 (p107) Bajaj Auto Nov2007-Jun2008: red candle with long lower shadow tests trendline then PIERCING PATTERN; two dojis confirm trendline support holds (annotation text on chart). Lesson: candlestick confirmation at trendline.
- x282 (p108) Balrampur Chini Nov2007-Mar2008: HANGING MAN at trendline — trendline resistance likely to hold (annotation). Lesson: bearish candle signal at resistance.
- x285 (p109) (4th on sheet) trendline/candlestick combo.
- x288 (p110) Amtek Auto Feb-Aug: horizontal resistance 373-374; UNSUSTAINED NEW HIGHS (UPTHRUST). Lesson: false breakouts signal reversal.
- x291 (p111) Bharat Elec Jun-Sep: horizontal support ~280; UNSUSTAINED NEW LOWS + dojis = SPRING setup. Lesson: dojis after new lows → spring reversal.
- x321 (p125) Indian Oil candles+volume: HEAD & SHOULDERS labeled H/S, neckline drawn, "Go short here". Lesson: neckline break = short entry.
- x322 (p125) second H&S variant chart.
- x330 (p128) Hind Petroleum: descending channel, S/H letters — channel trading.
- x335: FAILED RIGHT SHOULDER (H&S failure) — "Stop loss on short sale!" arrow + circles. Lesson: pattern failure handling via stop.
- x336 Nicholas Piramal 2005 daily May-Oct: (4th chart) H&S context daily.
- x345 monthly: DOUBLE TOP labeled Top1/Top2, resistance line, "Go Short", circles on peaks.
- x348 Nicholas Piramal monthly: DOUBLE TOP labeled, circles on two peaks.
- x351 Ahmednagar Forgings monthly: DOUBLE BOTTOM Bottom1/Bottom2, support line, "Go Long".
- x361: ascending channel (two black trendlines) — channel continuation.
- x387 Alstom daily Apr-Oct: BREAKOUT from descending channel, points 1-2. Lesson: channel breakout reversal.
- x390 Aegis Logistics Sep-May: HEAD & SHOULDERS H/S + neckline + arcs on shoulders.
- x393: line chart (4th).
- x397 Astra Films daily: downtrend BREAKDOWN + DIMINISHED VOLUME annotation. Lesson: volume-confirmed breakdown.
- x402 ACC daily: downtrend with H/L swing letters, volume spike circled. Lesson: bearish structure.
- x405 Bata(I) daily: downtrend, trendline touches 1-2.
- x419 Bajaj Auto Apr-Oct: BREAKOUT from descending triangle.
- x422 Bajaj Hindustan Apr-Nov: descending channel trading.
- x425 NSE Nifty Feb-Apr: "Pattern 4" labels + arrows — pattern sequence teaching.
- x428 Indian Oil: channel with "Short"/"Go long here" labels, S/H marks.
- x449: bull flag in uptrend / bear flag in downtrend (line schematics).
- x454: bull pennant / bear pennant (line schematics).
- x457: pennant (A) vs flag (B) schematic.
- x460 ICICI Bank Jul-Dec 2007: BULLISH FLAG + PENNANT on real chart, "Go long here". Lesson: flag/pennant long entry.
- x463 India Bulls: breakouts with large volume + new highs, multiple Buy arrows. Lesson: volume-backed breakout bull run.
- x466 ABB: FLAG POLE + EXPANDING TRIANGLE labeled.
- x469 Mangalam Cement: bearish flag, pennant, bullish flag; annotation "New highs on low volumes are always deceptive". Lesson: volume-confirmed new highs only.
- x472 Bajaj Hindustan: "New highs on large volumes must always be respected"; breakout = entry opportunity.
- x483 Mangalam Cement: FAILED BEARISH FLAG labeled. Lesson: flag failure recognition.
- x486 Mangalam Cement: flag trendline context (second view).
- x487 CRISIL Aug2006-May2007: multiple breakouts, annotation "Every breakout was supported by rise in volume". Lesson: volume-confirmed breakouts only.
- x500 McDowell's Feb-Aug: trendline chart.
- x503 NTPC Mar-Nov: S/R circles (H peak, S trough), TWO "Buy here" arrows, trendlines. Lesson: buy at support in recovery.
- x506 Balrampur Chini: S/H circles on trough/peak, S/R trendlines — consolidation levels.
- x509 Jaiprakash Assoc: uptrend support/resistance trendlines, pullback points.
- x512 (4th, partially read): trendline continuation.

## Torch notes (loss-protection / direction knowledge found visually)
- Pattern-failure handling shown explicitly (failed right shoulder → stop loss on short sale).
- Volume confirmation rules repeated: breakdowns need volume; new highs on low volume deceptive.
- Spring/upthrust (Wyckoff-style) false-breakout protection.
- ADX trend-strength filter for trend vs range.

## Sheets 15-29 findings (chapters: triangles, volume, MA/MACD/RSI/stochastics)

- x515 NTPC Nov2005-Nov2006 daily: S/R lines + MACD/RSI panels, 3x "Buy here" at support. Lesson: indicator-confirmed buys at S/R.
- x532 Aban Loyd Jul2006-Jul2007: ascending triangle reversal -> FAILED descending triangle -> ascending continuation + bullish flag, phases 1-3. Lesson: pattern sequence & failure.
- x537 CNX IT Oct2006: line+candles+volume (4th).
- x543 Reliance Inds: uptrend HH/HL clean chart.
- x546 ABB Aug2007-May2008: "Price target" marked with green vertical line + arrow. Lesson: measured-move price targets.
- x553 Bajaj Hindustan: upper descending trendline + lower horizontal line, points 1-7. Lesson: descending-triangle construction steps.
- x556 Ranbaxy Oct2007-Jun2008: downtrend LH/LL.
- x559 Suzlon Oct2007-Jul2008: SYMMETRICAL TRIANGLE, converging trendlines + volume. Lesson: indecision consolidation -> breakout watch.
- x562 Oil India Jun2007-May2008: DESCENDING TRIANGLE (CONTINUATION) + "Diminished Volume". Lesson: bearish continuation, volume-confirmed breakdown.
- x569 Reliance Jun2007-Mar2008: descending triangle + symmetrical triangle both labeled.
- x575 Taj GVK: descending channel, point 2 — bearish continuation.
- x580 TELCO Oct2006-Jul2007: descending triangle with NECK LINE label, H/S marks — breakdown.
- x583 Aegis Logistics Jun2006-Feb2007: descending trendline, H/S labels.
- x586 (4th partial): trendline chart.
- x589 Bajaj Hindustan Dec2007-: descending channel H/S labels, reversal context.
- x601 NIFTY: uptrend with volume annotation — rising volume with rising price correlation.
- x612 Champagne Indage: ascending channel, annotations: "Rising volume with rising price", "Breakouts w/ rising volume", "Low volume with declining prices", "Will need volume confirmation to break this trading range". Lesson: full volume-price doctrine chart.
- x618 ICICI Bank: bullish flag + 2 pennants; "Look at the low volume during the consolidation and breakout off the patterns with good volumes".
- x621 Alstom Projects: "Volume and price breakout", "Low volume during consolidation" circle.
- x624 Infosys: "Sell off with increased volume" + "New high with decreasing volume" — distribution warning.
- x630 Shipping Corpn 2003-2007: clean HH/HL uptrend.
- x633 Ultratech Jul2006-Jul2007: H&S REVERSAL with "Breakdown of neckline with rise in volume" + "Breakdown of channel with rise in volume". Lesson: volume-confirmed neckline break.
- x638 ACC Jul2006-Jul2007: "New high with low volume, always a suspect trend and sign of possible reversal". Torch note.
- x641 (4th partial).
- x649 TCS Jul2007-Jul2008: OBV + MAs, uptrend-to-downtrend transition.
- x654 Sterling Biotech: "Divergence in volume and price, the move is suspect". Torch note.
- x655 Siemens: "Flat OBV with rising price" — weak buying underneath. Torch note.
- x700 SAIL: line + 10-day SMA annotation.
- x703 SAIL: 20-day (blue) vs 10-day (red) MA trend tracking.
- x706 Guj Ambuja: 50-day EMA (126.06) vs 50-day SMA (118.67) comparison. Lesson: EMA vs SMA.
- x711: EMA-20 crossover WHIPSAWS circled, "MA gives whipsaws during". Torch note: MA crossover false signals.
- x714 (4th partial): MA chart.
- x719 Concor Jul2007-Jul2008: SMA(25) with +5%/-5% bands, pullback entries.
- x728 BPCL 2005-2007: 50/20 EMA, "Sell here" at peak, "MACD sell" + "Bearish center line crossover". Lesson: MACD sell confirmation.
- x729 Corporation Bank Nov2007-Jul2008: bearish flag + 12/26 EMA + MACD zero-line cross labels.
- x743 TELCO: 20-MA + consolidation + "Giant divergence — divergence in price and MACD a buy signal".
- x754 Gitanjali Gems Aug2007-Jul2008: RSI panel with 70/30 lines, H/G/S swing marks + volume.
- x757 (partial).
- x767 Asian Electronics: stochastic (66,5,3) + divergence + 20-EMA + RSI range.
- x770 State Bank: stochastic (18,12,54) + bullish flag + 20-EMA.
- x772 Aban Loyd: 20-EMA crossover buy, 50-EMA support, S/R, volume-supported breakouts.
- x790 Reliance Petroleum (partial).
- x793 HDFC Bank: weekly 20/50 EMA trend.
- x796 Divis Labs: weekly EMAs with "Buy" circles at pullbacks.
- x801 MACD schematic: line/signal/histogram with Buy/Sell arrows.
- x802 Dr Reddy's: MACD positive/negative divergences + WHIPSAW labeled.
- x805 Aurobindo: MACD failed new high (bearish divergence), buy/sell marks, 20/50 EMA.
- x814 L&T: MACD histogram momentum, buy/sell circled.
- x817 Maruti: DOUBLE TOP + MACD divergence, S/R lines.
- x826 NIFTY 50: RSI + MACD divergences.
- x829 (sheet 29): A-B-C arrow schematic (wave/momentum teaching).
- x832 BHEL INTRADAY 10am-3:29pm: BUY SETUP circled + slow/fast stochastic. Lesson: intraday stochastic buy setup.
- x835 S&P CNX NIFTY intraday: BUY SETUP + stochastics.
- x838 L&T intraday: SELL SETUP + slow/fast stochastics.

## Torch notes accumulated (sheets 15-29)
- Volume-price doctrine (repeated 8+ times): rising volume confirms trend/breakout; low-volume new highs = suspect/reversal; flat OBV vs rising price = weak; volume-price divergence = suspect move; consolidation should be low-volume, breakout high-volume.
- MA whipsaws circled explicitly (false-signal protection).
- MACD failure (failed new high) as early warning.
- Pattern failures taught on real charts (failed bearish flag, failed descending triangle).

## Remaining
- Sheets 30-42 (13 sheets, ~49 charts): later chapters (gaps, pivots, trade management, put/call or strategy visuals).
- Light-visual pages (146 non-heavy pages) and vector drawings-only pages also pending classification.
- Per-turn analyze_image limit = 20 calls; this turn used 15 for 15 sheets.

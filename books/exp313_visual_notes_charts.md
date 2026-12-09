# exp313 VISUAL SWEEP - Book 1: charts (Ashwani Gujral - How to Make Money in TA, 3rd ed)

Method: embedded chart images extracted from PDF (169 chart-size images >300x250),
4-up contact sheets at native resolution, analyzed visually per sheet.
Pipeline: pymupdf extract -> PIL 2x2 sheets -> visual analysis (analyze_image).
Status: sheets 00-14 done (56/169 charts), remaining 29 sheets next turn(s) (per-turn visual-call limit).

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

## Remaining
- Sheets 15-42 (~113 charts): includes later chapters (moving averages, momentum, gaps, pivots, trade management visuals).
- Light-visual pages (146 non-heavy pages) and vector drawings-only pages also pending classification.
- Per-turn analyze_image limit = 20 calls; ~3 sheets/turn consumed with other work — plan: 3-4 sheets per turn until 43 done, then book 2.

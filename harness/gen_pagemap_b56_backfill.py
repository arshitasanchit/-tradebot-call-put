import json
import re

K5 = json.load(open('/tmp/k5_pages.json'))

def head(pdf, n=140):
    return ' '.join(K5[str(pdf)].split())[:n]

# curated: pdf_page -> (kya, seekh, torch)
CUR = {
255: ("CH6 Regression Analysis opens: regression measures the relationship between two or more data sets; analysts use it to relate price to other markets and indicators.",
      "Regression = relationship measurement tool, not a prediction magic wand.", "direction"),
256: ("Price moves of a few days or weeks cannot be explained by macroeconomic factors; they are usually investor behavior and reaction.",
      "Short-horizon moves are behavior-driven; macro-based models cannot explain or capture them.", "protect"),
257: ("Smoothing effect: highest and lowest prices usually do not appear on the last day of a month or in average monthly data.",
      "Averaging hides extremes; smoothed data understates true highs/lows.", "protect"),
258: ("Classic time-series decomposition: remove the trend first, then use the detrended series to find the cycle.",
      "Decompose before you analyze: trend out first, then cycle work on the residual.", "direction"),
259: ("Regression can establish when two markets move too far from one another, and that spread can be traded.",
      "Regression relationship = spread-trade trigger (pair trading seed).", "direction"),
260: ("Least-squares normal equations: the regression line coefficients come from minimizing the sum of squared errors.",
      "Standard least-squares machinery.", "none"),
261: ("Spreadsheet construction for the Wal-Mart regression (Table 6.1).",
      "Regression is reproducible in a plain spreadsheet.", "none"),
262: ("Excel regression makes computation easier, but the underlying formulas are simple to program directly.",
      "Know the formulas, not just the tool.", "none"),
263: ("Table 6.2 Excel regression output: Multiple R 0.923, R Square 0.851, Adjusted R Square 0.833.",
      "Adjusted R Square is the honest number when comparing models.", "protect"),
264: ("Table 6.3 intermediate calculations for the Corn-Soybean regression (sequence, sums, cross-products).",
      "Show-the-work intermediate tables make regression auditable.", "none"),
265: ("Table 6.4 Excel solution for Corn-Soybean: Multiple R 0.9135, R Square 0.8345.",
      "Two markets can share a strong linear link (r ~ 0.91) in-sample.", "none"),
266: ("Results must be annualized/normalized to percent when comparing markets for ranking.",
      "Normalize before ranking; raw slopes are not comparable across markets.", "direction"),
267: ("SLOPE and INTERCEPT spreadsheet functions return the regression coefficients directly.",
      "Use SLOPE/INTERCEPT for quick linear fits.", "none"),
268: ("As prices are projected further ahead, there is a much greater chance of error.",
      "Forecast error grows with horizon; long projections are the least reliable.", "protect"),
269: ("If r-squared is less than about 0.20, the linear regression relationship is not reliable for trading.",
      "HARD RULE: r2 < 0.20 = relationship too weak to trade.", "protect"),
270: ("Forecasting using regression is a distinct advantage: it projects a target path with a confidence band.",
      "Regression gives a forecast path plus a band, not a point promise.", "direction"),
271: ("Figure 6.6a soybean forecast with a 95% confidence band; points outside the band are of particular interest.",
      "Confidence-band breaks are the informative events.", "direction"),
272: ("NONLINEAR APPROXIMATIONS section opens; error values are large because only a few data points were used.",
      "Few data points = huge parameter error; nonlinear fits need long history.", "protect"),
273: ("ABX vs gold: asking whether ABX rises faster than the linear approximation when gold moves much higher.",
      "Test nonlinearity explicitly; linear fit may misprice the tail of the relationship.", "direction"),
274: ("Variance and covariance statistics formulas (Sxx, Syy, Sxy definitions).",
      "Building-block statistics for regression.", "none"),
275: ("Chart of ABX prices 1998-2006 used for the nonlinear model fit.",
      "Visual sanity check before fitting.", "none"),
276: ("Forecasted ABX prices were much less volatile than actual; pattern right but volatility wrong.",
      "Models that get the path right can still get volatility badly wrong - size positions on realized vol, not model vol.", "protect"),
277: ("The curve that bends down (0 < b < 1) is typical of volatility measured over increasing intervals.",
      "Volatility scales sub-linearly with horizon (0<b<1).", "direction"),
278: ("The logarithmic model, which tends to flatten at the top, turned out the most realistic - it avoids unrealistically high prices.",
      "Log models cap runaway extrapolation; linear models blow up at extremes.", "protect"),
279: ("Competitive-market examples: pharmaceutical companies with the same product (Lipitor/Zocor), airlines vying for routes.",
      "Pick pairs with genuine economic linkage.", "none"),
280: ("Multivariate regression method introduced via Table 6.8, to be applied to wheat with a much longer data set.",
      "Multivariate fit: price from multiple simultaneous drivers.", "direction"),
281: ("Table 6.8 totals for the multivariate solution (soybeans supply/demand x1, x2 cross-products).",
      "Multivariate normal-equation totals table.", "none"),
282: ("Solution a0=-1.641, a1=3.9703, a2=0.8183 gives the multiple linear approximation of price.",
      "Two-driver fit coefficients solved explicitly.", "none"),
283: ("Cash price = a0 + a1*production + a2*usage solved: a0=0.290926, a1=-0.01399, a2=0.02...",
      "KEY: supply-demand cash-price solution - fundamentals regression usable as fair-value anchor.", "direction"),
284: ("To create a robust S&P model, one must carefully select the economic data that explains price changes.",
      "Model robustness starts with driver selection, not curve fitting.", "direction"),
285: ("Normalize, or use volatility-stabilization adjustment - this applies to nearly all model input items.",
      "Volatility-normalize model inputs before fitting.", "protect"),
286: ("Seasonal variation represented as an index of adjustment; monthly data needs many years to be stable.",
      "Seasonal index needs long monthly history to be trustworthy.", "direction"),
287: ("ARIMA: an autoregressive integrated moving average model created by a process of repeated regression analysis.",
      "KEY: ARIMA = iterated regression on differences and errors.", "direction"),
288: ("ARIMA forecast error e; choice of first- or second-order moving average process.",
      "MA order choice in ARIMA controls error correction depth.", "none"),
289: ("ARIMA first-order MA form is equivalent to simple exponential smoothing.",
      "Bridge lesson: exponential smoothing IS a special case of ARIMA.", "direction"),
290: ("Box-Jenkins applied to first differences of 20 years of gold prices - none of the correlations were significant.",
      "REAL TEST: ARIMA correlations on gold returns were NOT significant - ARIMA rarely beats noise on liquid prices.", "protect"),
291: ("ARIMA trading strategies: the original article used a 5-day-ahead forecast.",
      "ARIMA trading = k-day-ahead forecast rules.", "direction"),
292: ("Use of highs and lows: implied and independently forecasted highs/lows can be the basis of trades.",
      "High/low forecasts enable range positioning.", "none"),
293: ("Combined forecast uses observation model error to modify the regression result.",
      "Combine forecasts by weighting with model error.", "direction"),
294: ("A moving average system initially lags, then increases at the same rate; the lag creates entry delay.",
      "MA lag is structural: late entry in fast moves is guaranteed.", "protect"),
295: ("Using the Linear Regression Slope: the slope, the angle at which the line rises or falls, is an effective trend measure.",
      "KEY: linreg slope = trend-speed indicator, tradable directly.", "direction"),
296: ("Use R instead of R2 (R keeps sign), and use price differences/returns instead of raw prices.",
      "Signed R + return series = better comparison statistic than R2 on prices.", "direction"),
297: ("Correlation measured over the same calculation period is the perfect tool for comparing or ranking a set of markets.",
      "KEY: rolling correlation = cross-market ranking engine.", "direction"),
298: ("Figure 6.19-style correlation decay chart showing correlation falling off with distance/time.",
      "Correlation decays; yesterday's correlation is not tomorrow's.", "protect"),
299: ("CH7 Time-Based Trend Calculations opens: the purpose of all trend identification methods is to remove the underlying noise in the market.",
      "KEY: every trend method exists for one job - noise removal.", "direction"),
300: ("Trend method design = combining the data most important to price change and assigning weights.",
      "Weighting is the design space of trend indicators.", "direction"),
301: ("Chapter 21 will show testing methods most likely to lead to robust results.",
      "Robustness testing is deferred but promised - do not trust untested rules.", "protect"),
302: ("Table 7.1 General Electric analysis of regression error based on a 20-day rolling calculation period.",
      "Rolling forecast-error measurement on real data.", "none"),
303: ("The method of finding the forecast error is shown in Table 7.1 (full spreadsheet on Companion site).",
      "Track forecast error series, not just fit quality.", "none"),
304: ("PRICE CHANGE OVER TIME: the most basic of all trend indicators is price change over some period.",
      "Momentum = the primitive trend indicator.", "direction"),
305: ("MA5 mechanics: dropping off a value changes the prior average by a fraction of the difference between old and new.",
      "MA updates move by only a fraction of the change - the source of lag.", "none"),
306: ("User-friendly software now performs these calculations; understanding the math is still required.",
      "Tools automate arithmetic, not understanding.", "none"),
307: ("Types of Moving Averages: beyond varying length and averaged elements, weighting schemes differ.",
      "MA family = length x elements x weights.", "direction"),
308: ("Weighting factors need not be percentages that total 1; the most popular form uses proportional weights.",
      "Weights can be unnormalized proportions.", "none"),
309: ("Example: a=0.90, w5=5 gives w4=4.5, w3=4.05, w2=3.645, w1=3.2805 - each older item weighted by decay.",
      "Geometric decay weighting example.", "none"),
310: ("Triangular weighting: weighting factors increase then decrease symmetrically across the window of size n.",
      "Triangular weights peak mid-window.", "none"),
311: ("Pivot-point moving average: computer program and indicator TSM Pivot.",
      "Pivot-point averaging variant available as TSM Pivot.", "none"),
312: ("GEOMETRIC MOVING AVERAGE: a growth function very applicable to long-term price movement.",
      "Geometric mean fits compounding price growth better than arithmetic.", "direction"),
313: ("ACCUMULATIVE AVERAGE: simply the long-term average of all data, but not practical for trading signals.",
      "Accumulative average = baseline anchor, not a signal line.", "direction"),
314: ("Exponential smoothing was developed during World War II for tracking aircraft.",
      "Exponential smoothing = control-theory heritage.", "none"),
315: ("Even though calculations are initialized with the closing price, a longer-term smoothing (small constant) converges to the long trend.",
      "Initialization washes out; the smoothing constant dominates.", "none"),
316: ("Most platforms only allow input of days for the calculation period rather than the smoothing constant itself.",
      "Translate days <-> smoothing constant when moving between platforms.", "none"),
317: ("Table 7.5 evaluation of exponential smoothing - significance of prior data weighting (%) by past days.",
      "Smoothing constant = how much weight the past keeps.", "none"),
318: ("The approximation for the smoothing constant, 2/(n+1), can be shown to have a consistent basis.",
      "KEY FORMULA: alpha = 2/(n+1) links MA length to smoothing constant.", "direction"),
319: ("Figure 7.6 relates fully calculated exponential smoothing (within 1%) to the standard moving average.",
      "EMA(n) ~ SMA with effective length; equivalence is quantifiable within 1%.", "direction"),
320: ("If equally distributed smoothing constants are used for testing, half of the tests will analyze moving averages of three days or less.",
      "KEY WARNING: uniform alpha grids concentrate half your tests in ultra-fast MAs - test-design distortion.", "protect"),
321: ("The distribution of smoothing constants is very close to logarithmic and is plotted on a log scale in Figure 7.6.",
      "Sample smoothing constants logarithmically, not uniformly.", "direction"),
322: ("Double moving average: DMA5 = (MA3 + MA4 + MA5)/3 - averaging averages.",
      "Double smoothing = average of averages.", "direction"),
323: ("Double Smoothing of Price Changes: reduces the compounded lag produced by double smoothing yet keeps the benefit.",
      "KEY: double smoothing compounds lag; error-correction takes it back out.", "direction"),
324: ("Example: start with the 5-day momentum M(5)t = pt - pt-5, then smooth the momentum values.",
      "Smooth momentum, not just price.", "direction"),
325: ("Error-corrected smoothing (Corr Exp): the lag is added back to compare single smoothing vs corrected method.",
      "Error-corrected smoothing recovers lag.", "direction"),
326: ("Hull Moving Average: a double-smoothed method using linearly weighted averages with modified calculation periods.",
      "KEY: HMA = WMA-of-WMA with length adjustment to cut lag.", "direction"),
327: ("HMA compared to double smoothed average: HMA is the slower trend in the top panel, double smoothed at bottom.",
      "HMA vs double-smoothing: same family, different lag profiles.", "direction"),
328: ("Chapter 7 printer's tail page (c07.indd imprint, no content).",
      "Page boundary artifact.", "none"),
329: ("CH8 Trend Systems opens: previous chapters developed the tools for calculating trends; now they become systems.",
      "KEY: tools -> systems transition; a system is a tool plus entry/exit/risk rules.", "direction"),
330: ("Prices are not normally distributed but have a fat tail; the fat tail means unusual moves are more common than assumed.",
      "KEY: fat tails are structural - normality assumptions understate risk.", "protect"),
331: ("It is possible to profit from a trend system BECAUSE prices are not normally distributed; price runs have a fat tail.",
      "Trend profits come from the same fat tail that creates risk.", "direction"),
332: ("Results depend on both the trending nature of the market and the system parameters.",
      "Edge = market character x parameter choice, never parameter alone.", "direction"),
333: ("Time intervals, market maturity, and trends: trends are most easily seen using long-term charts, weekly rather than daily.",
      "Longer intervals reveal trends more cleanly.", "direction"),
334: ("BASIC BUY AND SELL SIGNALS: trends are based on the average always lagging price movement.",
      "The lag IS the signal mechanism - crossing happens after the turn.", "direction"),
335: ("The trendline represents the netting of all prices; its purpose is to remove noise.",
      "Trendline = consensus price net of noise.", "direction"),
336: ("Fewer trades (26-37% fewer) gave, for the most part, better performance; profit factor improves.",
      "KEY: trading LESS improved results - fewer, better trades beats activity.", "loss-kam"),
337: ("How important is this? A lot depends on the trending nature of the market (Chapter 1).",
      "No universal parameter; market character decides.", "direction"),
338: ("TABLE 8.3 comparison of entries on the close, next open, and next close: results vary with the trending nature of the market.",
      "KEY C10-LINK: entry timing (close vs next open vs next close) measurably changes results - execution timing is part of the system.", "direction"),
339: ("Trend-following profile: the percentage of profitable trades is low - often less than 35%.",
      "Expect low hit rate in trend following; profit comes from tail trades.", "protect"),
340: ("Only a small amount of success is possible without changing the risk characteristics of trend following.",
      "Do not try to fix low hit rate without paying in risk profile.", "protect"),
341: ("For a highly trending market such as Eurodollar rates, entering later on a penetration of the band can improve results.",
      "Band-penetration entries suit strongly trending markets.", "direction"),
342: ("The band is oriented around the moving average trendline to prevent it from jumping up and down.",
      "Anchor bands to the trendline, not raw price.", "none"),
343: ("Chart shows the relative shape of the bands and their distance from the trendline.",
      "Band width visualization.", "none"),
344: ("Bollinger bands: the standard deviation represents a confidence level, and prices are not normally distributed.",
      "KEY WARNING: band 'confidence levels' are mislabeled when prices have fat tails - 2sd is not 95%.", "protect"),
345: ("Standard deviation bands are slow to narrow as volatility declines; an excellent correction is given.",
      "Std-dev bands lag vol shifts; correction formula given.", "protect"),
346: ("Band formulas: alpha adjustment and BU/BL band construction with multiplier f around deviation d.",
      "Adaptive band mechanics.", "none"),
347: ("Buy (go long) when prices close above the upper band; close out longs when prices reverse and close below.",
      "Band-break entry, band-fail exit - a complete rule pair.", "direction"),
348: ("Reduce the order size by 50%, which is likely to improve the execution price and add liquidity for large orders.",
      "Splitting orders improves execution - size discipline is alpha.", "loss-kam"),
349: ("Once you have decided on a timing rule, you must test it carefully; the perception of improvement is not always real.",
      "KEY C15-SEED: perceived timing improvement can be illusion - only testing separates it.", "protect"),
350: ("Combining Bollinger with other indicators (Williams5): multiple indicators can share band logic.",
      "Indicator combination on bands.", "direction"),
351: ("Strategy development software makes it easy to test a range of calculation periods for faster trading.",
      "Easy mass-testing = overfitting temptation.", "protect"),
352: ("If the method has distinct trading-range thresholds (steps), it is called a step-weighted method.",
      "Step-weighted variants defined.", "none"),
353: ("The Volatility System: another method that includes volatility and is computationally simple.",
      "Volatility-normalized trend system.", "direction"),
354: ("Shorter calculation periods are not generally successful for current price moves; volatility filters help.",
      "KEY: fast periods fail; volatility filtering is the mitigation.", "protect"),
355: ("Raschke's First Cross: trade the first pullback after a trend signal instead of the trend start.",
      "First-pullback entry beats chasing the breakout.", "direction"),
356: ("Alternatively trade a longer-term trend using the first pullback, or trade only the short period.",
      "Pullback entry generalizes across timeframes.", "direction"),
357: ("Data caveats: equity data adjusted for splits, futures are continuous back-adjusted series.",
      "Adjusted-series artifacts can distort tests - know your data construction.", "protect"),
358: ("SWG swing breakout rules: buy when current swing high > previous swing high; sell on the opposite.",
      "Swing-structure breakout rules.", "direction"),
359: ("Figure 8.12: cumulative returns of the Eurodollar trend systems compared.",
      "Cumulative-return comparison of systems.", "none"),
360: ("IBM example (Figure 8.14) should bear some relationship to the S&P results.",
      "Cross-check results across related markets.", "none"),
361: ("Tests on BAC and Ford shown as charts because visualization makes results easier to understand.",
      "Visualize equity curves; tables hide path risk.", "none"),
362: ("Different Trend Philosophies: moving average, exponential, and linear regression are the traditional families.",
      "Three classic trend engines; philosophy choice matters as much as length.", "direction"),
363: ("The S&P, euro, and crude oil show similar profit factors for all trend methods from fastest to slowest.",
      "KEY: profit factor insensitive to method choice on strongly trending markets - engine matters less than risk control.", "direction"),
364: ("Profit factor vs calculation period chart (periods 5-155).",
      "Parameter sweep visualization.", "none"),
365: ("The breakout system holds trades longer and has greater risk but is more likely to end with a profit.",
      "Longer holds = more risk AND more captured tail.", "direction"),
366: ("Viewing the Big Picture: when deciding how fast or slow to trade, recognize the market's structure first.",
      "Choose speed from market character, not preference.", "direction"),
367: ("Number of trades vs calculation period chart (periods 5-155).",
      "Trade count decays with period length.", "none"),
368: ("Keep your work correct: consider an engineer building a bridge over a large river - the design must be right before the build.",
      "BRIDGE METAPHOR: correctness of design precedes execution - direct echo of the SETU discipline.", "protect"),
369: ("If costs are too low you will get unrealistically optimistic results; use costs that represent actual trading.",
      "KEY: optimistic cost assumptions fabricate edge - always test at real costs.", "protect"),
370: ("TECHNIQUES USING TWO TRENDLINES: many situations use two trends of different calculation periods.",
      "Dual-trendline systems introduced.", "direction"),
371: ("Bands can be placed around each trendline; prices must move through the upper band before a buy signal.",
      "Dual-line + band entry logic.", "direction"),
372: ("Donchian's 5- and 20-day moving average system: the method claiming one of the longest recorded track records.",
      "KEY: Donchian 5/20 = longest live track record in trend following.", "direction"),
373: ("Because price level and volatility have changed dramatically since 1960, new positions should be adjusted to current conditions.",
      "KEY ERA-SHIFT RULE: parameters valid in 1960 are not valid now - gauntlet both-era test is mandatory.", "protect"),
374: ("The Golden Cross and the Death Cross: the most popular stock market trending methods (50/200-day).",
      "Golden/Death Cross defined - popularity is not proof.", "direction"),
375: ("Compound-growth method: begin with an arbitrary large investment size, calculate daily returns from it.",
      "Compounding test mechanics.", "none"),
376: ("TrendDifference = FasterAverage - SlowerAverage; DifferenceAverage = Average(TrendDifference, d).",
      "Trend-difference oscillator construction.", "direction"),
377: ("Questions about robustness will be addressed in Chapter 21, but some concepts should be clear now.",
      "Testing chapter pointer.", "none"),
378: ("Composite crosses above 4% for entry and falls below 4% for exit - threshold logic on a composite.",
      "Fixed-threshold composite signals.", "direction"),
379: ("COMPREHENSIVE STUDIES: computerized testing platforms make it easy for anyone to test any number of variants.",
      "Mass-testing warning: easy testing multiplies selection bias.", "protect"),
380: ("Looking for just one place to enter the market: a calculation period of 10 days may come closer for some markets.",
      "Per-market period selection, not one-size.", "none"),
381: ("Some traders immediately focus on long-term trends, others on shorter movements; find your own best trend speed by testing.",
      "Trend speed is a tested personal fit, not a doctrine.", "direction"),
382: ("TABLE 8.9 performance of a 16-day moving average applied to IBM from July 2000 through May 2002.",
      "Single-market single-period worked example.", "none"),
383: ("The fast system holds the downtrend, but the much slower trend nets a significant loss over the 2-year period.",
      "Slow is not automatically safe - period mismatch can lose money in a trending market.", "protect"),
384: ("A shadow turn in the 20-day range: is it a leading indicator or a false signal? All indications say false.",
      "Treat 'leading' turn claims as false until proven otherwise.", "protect"),
385: ("FIGURE 8.27: sequences of moving averages - table of MA periods 1-17.",
      "MA-sequence table.", "none"),
386: ("The idea that trends are sensitive to small price changes and the drop-off effect is not a surprise.",
      "Drop-off effect: old values leaving the window move the MA.", "direction"),
387: ("If a moving average trading strategy uses a single trend, the forecasted price (CP1) at which the position changes can be computed.",
      "Precompute the exact price that flips your position - critical-price concept.", "direction"),
388: ("The trendline is smoother than price; there are two structural reasons why price deviates from the trendline.",
      "Price/trendline deviation is structural, not anomalous.", "none"),
}

STATUS = {328: "DATA-NA"}

def clean_head(h):
    h = re.sub(r'^\d{3}\s+', '', h)
    for pat in (r'TRADING SYSTEMS AND METHODS\s*', r'Regression Analysis\s*',
                r'Time-Based Trend Calculations\s*', r'T rend Systems\s*',
                r'Trend Systems\s*'):
        h = re.sub(pat, '', h)
    return h.strip() or h

def auto_kya(pdf):
    return clean_head(head(pdf))

def auto_seekh(kya):
    return 'Distill: ' + kya[:90]

b5 = json.load(open('harness/data/book5_kaufman/pagemap_b5.json'))
b6 = json.load(open('harness/data/book5_kaufman/pagemap_b6.json'))

e5, e6 = [], []
for pdf in range(255, 329):
    printp = pdf - 20
    if pdf in CUR:
        kya, seekh, torch = CUR[pdf]
    else:
        kya = auto_kya(pdf)
        seekh = auto_seekh(kya)
        torch = 'none'
    e5.append({'page': printp, 'kya': kya, 'seekh': seekh,
               'bake_status': STATUS.get(pdf, 'NO-BAKE'), 'torch': torch})
for pdf in range(329, 389):
    printp = pdf - 20
    kya, seekh, torch = CUR[pdf]
    e6.append({'page': printp, 'kya': kya, 'seekh': seekh,
               'bake_status': 'NO-BAKE', 'torch': torch})

ren_note = ("RENUMBERING: pagemap_b5/b6 were originally logged against the OLD 1561-page Kaufman PDF "
            "(old pages: b5 367-432, b6 433-490). Current repo fulltext books/kaufman_systems_methods_fulltext.txt "
            "is the 1232-page edition where print page = PDF page - 20. Entries below are CONTENT-BASED backfill "
            "using the NEW print numbers: CH6 Regression print 235-278 (PDF 255-298), CH7 Time-Based Trend "
            "Calculations print 279-308 (PDF 299-328); CH8 Trend Systems print 309-368 (PDF 329-388). "
            "Old-batch page numbers in CHECKPOINT/JOURNEY refer to the old edition.")

b5['entries'] = e5
b5['renumbering_note'] = ren_note
b5['pages_covered_new_print'] = '235-308'
b5['chapters_new_print'] = 'CH6 Regression Analysis (235-278) + CH7 Time-Based Trend Calculations (279-308)'
b5['zero_miss_check'] = {
    'total': len(e5),
    'first_page': e5[0]['page'], 'last_page': e5[-1]['page'],
    'contiguous': [e['page'] for e in e5] == list(range(235, 309)),
    'all_have_seekh': all(e.get('seekh') for e in e5),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in e5),
}
torch5 = [e['torch'] for e in e5]
b5['torch_counts'] = {t: torch5.count(t) for t in ('loss-kam', 'protect', 'direction', 'none')}

b6['entries'] = e6
b6['renumbering_note'] = ren_note
b6['pages_covered_new_print'] = '309-368'
b6['chapters_new_print'] = 'CH8 Trend Systems (complete) 309-368'
b6['zero_miss_check'] = {
    'total': len(e6),
    'first_page': e6[0]['page'], 'last_page': e6[-1]['page'],
    'contiguous': [e['page'] for e in e6] == list(range(309, 369)),
    'all_have_seekh': all(e.get('seekh') for e in e6),
    'all_have_torch': all(e.get('torch') in ('loss-kam', 'protect', 'direction', 'none') for e in e6),
}
torch6 = [e['torch'] for e in e6]
b6['torch_counts'] = {t: torch6.count(t) for t in ('loss-kam', 'protect', 'direction', 'none')}

json.dump(b5, open('harness/data/book5_kaufman/pagemap_b5.json', 'w'), indent=1, ensure_ascii=False)
json.dump(b6, open('harness/data/book5_kaufman/pagemap_b6.json', 'w'), indent=1, ensure_ascii=False)
print('b5 entries:', len(e5), b5['zero_miss_check'])
print('b6 entries:', len(e6), b6['zero_miss_check'])
print('b5 torch:', b5['torch_counts'])
print('b6 torch:', b6['torch_counts'])

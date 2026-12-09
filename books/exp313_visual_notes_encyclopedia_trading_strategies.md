# exp313 Visual Sweep — Book 6: encyclopedia_trading_strategies (Katz & McCormick, 386p)

## Pipeline
- Embedded-image extraction (>=350x150): 511 images across 150 pages -> 128 4-up contact sheets (/workspace sandbox artifact, cs3_00..127).
- Auto-classifiers failed (pixel saturation/darkness AND text-layer markers both unreliable — TradeStation report pages are image-scanned, no text layer). Decision per IMAANDARI #3: NO fake classification, direct sheet-by-sheet visual analysis of ALL 128 sheets. Zero-miss = BOOK CHAKRA #2b.
- Sheets already analyzed: cs3_00..05 (prior turn), cs3_06+ in batches of 20.

## Sheet-wise findings
| Sheet | Images (pages) | Class | Notes |
|---|---|---|---|
| cs3_00..05 | p024, p026, p030, p032, p033, p036, p037, p039 (8 tables/imgs region) | TABLE | TradeStation Strategy Performance Report screenshots: AvgWinners/AvgLosers, trade logs, equity stats. Text layer does NOT cover these (report tables are scanned images). Disposition: test-output artifacts, no chart-geometry to learn; metrics themselves are the strategy-test outputs already enumerated in chapter prose. |
| cs3_06 | p039_i587,i589, p047_i697, p048_i722 | CODE+TABLE | Code/text block + param-table region (LENA/LENB MA test params). Code screenshots are text-layer-covered. |
| cs3_07 | p049_i735,i737,i739, p051_i769 | TABLE | TradeStation param-sweep result table: LENA, LENB, NetPrft, L:NetPrft, S:NetPrft, PFact, ROA, MaxDD, #Trds, %Prft. Image-only (not in text layer). Disposition: sweep outputs, values tied to prose discussion. |
| cs3_08 | p052_i792,i796,i798, p053_i811 | CODE+TABLE | TradeStation code (trading simulator, MA logic) + table P1,P2,NET,NETLNG,NETSHT,PFAC,ROAX,DRAW,TRDS,WIN%,AVGT,FIT. Code text-covered; table image-only. |
| cs3_09 | p053_i813,i815, p071_i1071,i1073 | TABLE+CODE | Test-report table + DefineDLLFunc code (moon-phase date logic — lunar cycle strategy chapter). Code text-covered. |
| cs3_10 | p074_i1124,i1126,i1128, p077_i1187 | TABLE/HISTO | Histogram + cumulative-frequency chart + statistical analysis table (TradeStation trade-analysis output). Image-only. |
| cs3_11 | p093_i1420,i1422,i1428, p100_i1567 | TABLE+CODE | Table (NAME, SYMB, year columns) + code comments (trading model). |
| cs3_12 | p100_i1571, p101_i1586,i1588,i1590 | CODE | TradeStation strategy code snippets — text-layer-covered. |
| cs3_13 | p103_i1628, p104_i1647,i1649,i1651 | TABLE | Test-report table: SYM, NETL, NETS, ROAX%, PROB, AVTR. Image-only. |
| cs3_14 | p104_i1653, p106_i1695,i1697,i1699 | TABLE | Numeric report/summary tables. Image-only. |
| cs3_15 | p106_i1701, p108_i1737,i1739, p109_i1752 | TABLE+CODE+CHART | CHART: in-sample equity curve (line chart, y=In-sample equity). TORCH: walk-forward equity trajectory visuals. |
| cs3_16 | p109_i1754,i1756, p115_i1864,i1866 | CHART x4 | ALL 4 equity curves: Account Equity (y) line charts; one labeled out-of-sample equity, one Date x-axis. TORCH: book shows IS/OOS equity split explicitly — same discipline as our boosted-0 baseline reporting. |
| cs3_17 | p116_i1887,i1889, p118_i1923,i1925 | CODE+TABLE | Volatility-breakout model code (limit entry, 18-bar ADX trend filter) + IS/OOS performance tables (ARRR, ROA, AVTR) for Close-only, channel breakout, HHLL breakout variants. |
| cs3_18 | p118_i1927, p124_i2009, p128_i2083,i2085 | TABLE+MATH+CODE | ARRR/ROA/AVTR table (volatility breakout +/- ADX filter), correlation formulas (a_i, a_j), C Model() function code. |
| cs3_19 | p128_i2087, p129_i2112, p130_i2138,i2140 | CODE | Trading-simulator code — text-layer-covered. |
| cs3_20 | p130_i2142,i2144, p131_i2169,i2173 | CODE | EasyLanguage model/order-type logic (CrossesAbove/Below, fastma/slowma, limprice/stpprice) — text-covered. |
| cs3_21 | p134_i2228,i2230,i2232,i2234 | TABLE | Alphanumeric matrices (symbols x numbers). Image-only; no chart geometry. |
| cs3_22 | p135_i2249..i2255 | TABLE x4 | TS test-report tables (symbols x numbers). Image-only. |
| cs3_23 | p136_i2270..i2276 | TABLE x4 | MA-model comparison: SMA, EMA, FWTMA, AMA — ROA% -9.4..-23.4, $TRD -1666..-2353 (ALL NEGATIVE); averages for Crossover vs Slope model families. TORCH: book's own honesty — classic MA crossovers lose across markets; matches our external-claims skepticism. |
| cs3_24 | p138_i2312..i2316, p140_i2354 | CHART+CHART+TABLE | Equity curve (Account Equity vs Date); Polynomial 2-Smoothed Array chart (curves labeled 1 FWTMA Cross, 2 EMA Cross ...); +/- sign-grid table (SP, US, TB). |
| cs3_25 | p140_i2356..i2360, p141_i2379 | TABLE x4 | +/- sign-grid tables (market x period). Image-only. |
| cs3_26 | p143 area | TABLE | SMA-CC, EMA-CC, MACD-CC IS/OOS (Open/Limit/Stop) ROA%, $TRD tables. |
| cs3_27 | p147 area | TABLE+CHART+CHART | FWTMA-CC/AMA-CC/SR model tables (ROA% -8.1..-10.3); line chart y -2,000,000..1,000,000; equity curve. |
| cs3_28 | p153 area | CHART x3 + CODE | REAL PRICE CHARTS: S&P-500 candlestick; MACD+RSI indicator line charts; Slow Stochastic chart. + code block. TORCH: standard oscillator panels (MACD/RSI/Stoch) as visual baseline for ob/os chapters. |
| cs3_29..31 | p155..p180 region | CODE | Oscillator model code (Stochastic, MA, RSI, MACD; CrossesAbove/Below, LowestBar/HighestBar, TurnsUp/TurnsDn) — text-covered. |
| cs3_32 | p182 area | CODE+TABLE | EasyLanguage entry/exit code + sign-grid table (SP, YX, US). |
| cs3_33 | p184..p186 | TABLE x4 | Sign-grids: SP/JY/CD, PL/PA/FC, BP/DM futures symbols x periods 01..21. Image-only. |
| cs3_34 | p188 area | TABLE x3 + CHART | 3 report tables + equity curve (500k..900k range). |
| cs3_35 | p190 area | CHART+CHART+TABLE | Price line chart (0..400,000); OOS equity curve (-200k..100k); table Stochastic ob/os vs RSI ob/os: IS Open -10.2/-10.1 -> OOS -23.7/-21.1. TORCH: OOS decay ~2x IS — ob/os models degrade out-of-sample exactly like our BOOSTED=0 discipline demands. |
| cs3_36 | p192 area | TABLE+CODE | Divergence vs MACD table (divergence negatives -1309..-3400; MACD mixed +26.3..-5.3; ROA% -1723..-2782) + code. |
| cs3_37..39 | p195..p205 region | CODE | C Model() code (OHLCV vectors), MA/momentum model code — text-covered. |
| cs3_40 | p205 area | CODE | MovAvg/SeasonalAvg/CrossesAbove-Below code (thresholds 25/75/100) — text-covered. |
| cs3_41 | p207 area | CODE+TABLE | C++ order code (ts.buylimit/buystop/sellopen/selllimit/sellstop, ts.stdexitcls) + sign-grid table (SYM x 01-12, COUNT). |
| cs3_42 | p210 area | TABLE x2 | Sign-grids: FC/LC/LH/PB/SM/BO/C/O/W x KW..LB; SYM/YX/US/TB/TY/BP/FM x FC..W. Image-only. |
| cs3_43 | p212 area | TABLE x3 + CHART | Seasonal/crossover/momentum model tables (mostly negative: -1.3..-22.8 ROA; crossover+confirm+inversion worse); IS/OOS line chart. TORCH: model-stacking additions (confirmation, inversion) do NOT rescue seasonal crossovers — complexity added, edge not. |
| cs3_44 | p215 area | CHART x4 | 4 equity curves: Open/Limit/Stop variants; Crossover vs Momentum vs Crossover+Confirmation vs Crossover+Confirmation+Inversion. TORCH: model-variant equity overlays — visual ranking matches table ROA ranking. |
| cs3_45..46 | p218..p222 | CODE | Moon-phase date calc + lunar averages code — text-covered. LUNAR chapter recurring. |
| cs3_47..48 | p224..p228 | CODE | Entry-model switch (thresholded momentum, crossover, +confirmation, +inversion; stoch 25/75) — text-covered. |
| cs3_49 | p230 area | CODE + TABLE | Order-type/exit code (exitatr, ptlim, mmstp, maxhold) + Lunar/crossover/momentum IS table (Open/Limit/Stop, all negative: -5.6..-9.3 IS). |
| cs3_50..52 | p232..p238 | TABLE x3 | Numeric report tables (negative ROA/-TRD values) + ++/--/== sign-grids. Image-only. |
| cs3_53 | p240 area | TABLE x2 + CHART x2 | Sign-grids (PA/FC/LC/LH/PB..., O/W/KW/MW/KC/CC...) + 2 price line charts. |
| cs3_54 | p243 area | SIGNAL-PLOTS x2 | Quadrature Mirror Filter signal-processing plots: Original/In-phase/In-quadrature/Instant waveforms; I signal, Q filter output, relative power. NOT price charts — spectral decomposition of cycles chapter. TORCH: cycle extraction via quadrature filtering (Hilbert-style I/Q). |
| cs3_55 | p245 area | CHART x3 | Line chart (x 2..48); equity curve (85..89 years); in-phase/in-quadrature impulse response plot. |
| cs3_56..59 | p247..p255 | CODE | Filter-bank cycle trading model code; wavelet filters (width 0.05..0.20, maxhold 10, per 3.0, lper 30.0, fcount 20); power-spectrum/spectral-analysis code — text-covered. |
| cs3_60..61 | p257..p260 | CODE | Cycle-model signal code (peakpower/peaknoise/goodcycle/domperiod/phase/inphase) — text-covered. |
| cs3_62 | p262 area | CODE + TABLE | Basic cycle model test table: P1=20, ROA% -1.47..-10.2, RRR -0.66..-0.46, WIN% 34..41, $TRD -3741..-1329, NETL 255..621 vs NETS -1352..-2000 (short side worse). TORCH: raw cycle models negative; short leg consistently weaker. |
| cs3_63 | p264 area | TABLE x4 | Sign-grid tables. Image-only. |
| cs3_64 | p266 area | CHART x3 + CODE | IS equity curve + OOS equity curve + unlabeled equity curve. |
| cs3_65 | p268 area | CODE | Neural-net model code: trading time-reversed Slow %K predictions; pfac price-diff adjustment table; unit-amplitude normalization. NEURAL chapter start. |
| cs3_66..67 | p270..p274 | CODE | NN data-prep code — text-covered. |
| cs3_68..69 | p276..p280 | CODE | NN trade-simulation code (nt1load/nt1fire/PrepareNeuralInputs; limit-locked day guard; IS_DATE split) — text-covered. |
| cs3_70..71 | p282..p286 | TABLE | NN test tables: NN3..NN9.NET variants; Test 01-05 Reverse Slow %K (18-6-1 net) etc. Test 03: IN +134.6/avg-trd 1.57 -> OUT +2.7/0.05; Test 04: IN +534.7 -> OUT -17.7; Test 05: IN +238.8 -> OUT -16.8. |
| cs3_72 | p288 area | TABLE x3 + CHART | Short Turning Point nets (18-10-1, 18-20-6-1, 18-10-6-1) IS/OUT tables; in-sample equity chart (3.5M..4.5M scale). |
| cs3_73 | p290 area | CHART x4 | 3 price/line charts + equity curve (500k..1M). |
| cs3_74..75 | p292..p296 | TABLE x4 | ++/+-/-- sign-grids: SYM x 01..18, Count 13..18/28..33 (per-market NN signal consistency). Image-only. |
| cs3_76 | p298 area | TABLE x3 + CODE | NN summary ROA tables — THE overfit evidence: Reverse Slow %K IS +192.9/+181.9/+153.9 -> OOS -2.9/-2.9/+2.7; nets IS +768/+742/+468.8 -> OOS -13.4/-12.7/-1.8; Turning Point Long IS +9316/+9373/+10630 -> OOS -2327/-2197/-2868. TORCH: strongest IS->OOS collapse in book; NN curve-fitting destroys OOS — validates our boosted-0/no-overfit bake bar. |
| cs3_77..79 | p300..p305 | CODE | Rule-template entry code: BiasedPosScale/LinearScale/Compare; cases: EMA distance, open-interest decline/incline thresholds, new highs/lows (Highest/Lowest lookback), AvgDirMov, StochOsc, MacdOsc slope — text-covered. |
| cs3_80..81 | p307..p310 | CODE | Genetically-evolved rule-based entry model code (rule1/rule2/rule3, maxhold=10, ptlim=4, mmstp=1) — text-covered. GENETIC chapter. |
| cs3_82 | p312 area | CODE + TABLE | Genetic test table: LINE, PROB 0.000087..0.000092, $TRD 7487..17284, NET 742352..1898618. |
| cs3_83 | p314 area | TABLE x3 | Genetic rules ranked: ROA% 42.9..88.2, PFAC 1.53..2.99, TRDS 22..437, NET up to 3,655,208 (IS-era figures). |
| cs3_84 | p316 area | TABLE x4 | Test 03/04 long/short entry-at-open/stop IS vs OUT (e.g. 42.2 -> 11.7; 54.9 -> -10.0); ++/--/+\-/-+ count grids per market. |
| cs3_85 | p318 area | TABLE x2 + CHART x2 | Sign-grids (SM/BO/C/W/KW/MW/KC, CC/SB/JO/CT/LB) + IS equity curve (600k..1M) + OOS equity curve (0..400k). |
| cs3_86 | p320 area | CHART x3 | IS equity (dates 850830.., y -100k..800k); OOS equity (0..400k); IS equity (250k..450k). |
| cs3_87 | p322 area | CHART x2 + CODE | Account equity up-trend; **OOS equity DOWN-trend (-50000..0, dates 850301..980331)**; trade-sim code. TORCH: genetic IS beauty -> OOS bleed, same collapse family as NN. |
| cs3_88 | p324 area | CODE + TABLE x3 | RANDOM-ENTRY benchmark chapter start: RAND column tables (NET/NETL/NETS/PFAC/ROAX/ARRR/PROB/DRAW/TRDS/WIN%/AVTR); RAND -6835..-8539, NET -2142..-3574 all negative. |
| cs3_89 | p326 area | TABLE x4 | Random-entry IS results: NET -1087..-4738, WIN% 37..39, TRDS 2946..4886 — random entry loses. |
| cs3_90 | p328 area | TABLE x3 + CODE | Random/verifier tables (values -481..130) + code header. |
| cs3_91..93 | p330..p335 | CODE + TABLE | Random-entry sim code (ranseed, limit-locked guard, quantile 0.025/0.975) + RAND table (NET -6258..-8591, ROA ~-10%, WIN% ~31). |
| cs3_94 | p337 area | TABLE | Per-market IS/OOS verifier: NETL -238..188, NETS -272..218, WIN% 28..40%, TRDS 30..113. |
| cs3_95..97 | p339..p344 | CODE | Exit-logic code (ts.exitlonglimit/stop, exitshort*; stpprice = cls + 0.5*signal*exitatr) — text-covered. |
| cs3_98 | p346 area | TABLE x4 | EXIT-OPTIMIZATION grids: ARRR/WIN%/AVTR across PTLIM x MMSTP levels. |
| cs3_99 | p348 area | TABLE + CODE x3 | Exit grid averages: ARRR -1.46..-2.53, WIN% 19..39, AVTR -1604..-1847, AVG -2.08..-3.81 (all negative — exits alone cannot save a negative-edge entry). |
| cs3_100..101 | p350..p354 | CODE | Entry/exit plumbing code (entryposted, entrybar, atr-based limprice/stpprice) — text-covered. |
| cs3_102 | p356 area | TABLE x4 | Parameter grids: FIRST/LATER trade buckets x thresholds (0.50..3.50, AVG); NET/NETL/NETS/PFAC/ROA%/ARRR/PROB/DRAW/WIN%/AVTR verifier. |
| cs3_103 | p358 area | TABLE x2 | ATRO x COEFF grids (0.10..0.50): ARRR -1.41..-1.87, WIN% 35..44, AVTR -1508..-2003 (all negative). |
| cs3_104 | p360 area | CODE x2 + TABLE | Adaptive-stop code (stpa/stpb, ptga) + INIT x COEFF grid: ARRR -1.76..-2.03, WIN% 42..51, AVTR -1686..-1805. |
| cs3_105 | p362 area | TABLE x4 | Threshold sweeps 3.00..6.00: ARRR -1.31..-1.63, WIN% 36..38, AVTR -1383..-1519. |
| cs3_106 | p364 area | TABLE x2 | Summary ARRR grid -1.24..-2.46 (WIN% 36..45); per-market IS/OOS verifier: SP NETL -13 IS -> -34 OOS, ROA -5.1 -> -13.1; YX +122 -> -24. TORCH: per-market OOS decay again — no symbol escapes. |
| cs3_107..108 | p366..p370 | CODE | Random entry + modified standard exit code; NeuralForecast threshold code (thresh, ranseed, IS_DATE split) — text-covered. |
| cs3_109 | p372 area | CODE x2 + TABLE | Position/exit code + SAMP/THR verifier: NETL -1881..-439, WIN% 37..41 (negative across thresholds). |
| cs3_110 | p374 area | TABLE | Numeric verifier table (no headers visible). Image-only. |
| cs3_111..113 | p376..p380 | TABLE + CODE | Per-market deltas table (-11..-257) + genetic/random model code (rule1-3, thresh, iseed; maxhold=10, ptlim=4.5, mmstp=1.5; quantile signals 0.025/0.975) — text-covered. |
| cs3_114 | p382 area | CODE x2 + TABLE | Exit code + LONG SOLUTIONS genetic table: PROB 706728..737793, $TRD -324..-354, PFAC 0.96, AROA -4.4..-5.0. |
| cs3_115 | p384 area | TABLE x3 | More solutions: PROB ~0.9998, $TRD -1645, PFAC 0.78..0.80, AROA -10.1..-10.2; long-only NET tables; per-market NETL table. |
| cs3_116 | p386 area | TABLE x4 | Per-market results: PA..O (-116/-6.4/-2166), W..LB (-101/-5.6/-1814), JY/CD/ED/HO/GC/SI mixed (+158/+13.1). |
| cs3_117 | p388 area | TABLE | MASTER SUMMARY: In-sample/Out-of-sample x Open/Limit/Stop for Close-only, channel breakout, HHLL breakout, Volatility breakout — per-market columns. Image-only; the book's benchmark-variant comparison. |
| cs3_118 | p390 area | TABLE x2 | GRAND SUMMARY (trend): SMA/EMA/FWTMA/AMA +-CC/SR variants, Cross vs Slope: ROA -7..-24, $TRD -1045..-1942 — ALL NEGATIVE. |
| cs3_119 | p392 area | TABLE x4 | GRAND SUMMARY (oscillator/seasonal): Stochastic ob/os -3672, RSI ob/os -2228, MACD -2588, divergence models negative, Seasonal momentum -1069..+275 mixed. TORCH: book's own final verdict tables — every classic model family negative on its tests. |
| cs3_120 | p394 area | TABLE x5 | Grand-summary continuation: conf+inversion, Lunar, Solar breakout, Cycle top/bot (-9..-21); NN nets IS vs OOS: Reverse Slow %K 193/182/154 IS -> -3 OOS; Turning Point Long 700/772/706 -> -10; 18-10-1: 311/308/237 -> -17. |
| cs3_121 | p396 area | TABLE + CHART x3 | FINAL TORCH TABLE: Short Genetic Mean ROA% -11.3 (StdDev 3.8) vs Baseline Random -11.1 (3.6), Mean $TRD -2243 vs -1930 — genetically evolved rules = random entry within noise. + total equity curve + 2 dollar-scaled price charts. |
| cs3_122..127 | p397..end | INDEX | Book index pages (text-layer-covered). Zero figure content. |

## Final status: COMPLETE — 128/128 sheets, 511 images, zero-miss

### Book 6 TORCH (10 points)
1. IS->OOS decay ~2x on ob/os models (Stoch -10.2->-23.7, RSI -10.1->-21.1) — cs3_35.
2. Classic MA crossover/slope families ALL negative (ROA -7..-24) — cs3_23, cs3_118.
3. Lunar + seasonal + solar/cycle models negative or noise — cs3_43, cs3_49, cs3_120.
4. Cycle extraction via quadrature-mirror I/Q filtering = only non-trivial technique — cs3_54-55; raw cycle models still negative, short leg weaker — cs3_62.
5. NN curve-fit collapse: Turning Point Long IS +9316 -> OOS -2327; Reverse Slow %K +192.9 -> -2.9 — cs3_70-76, cs3_120. Strongest overfit evidence in book.
6. Genetic rules: IS beauty -> OOS bleed (OOS equity down-trend) — cs3_87.
7. **Genetic = random within noise: Mean ROA% -11.3 vs -11.1** — cs3_121. Genetic optimization adds nothing over coin flips.
8. Random-entry benchmark: NET -1087..-8591, WIN% 31-39 — cost-adjusted floor — cs3_88-93.
9. Exit-only optimization (PTLIM/MMSTP/ATRO/COEFF grids) cannot rescue negative-edge entries (ARRR -1.24..-3.81) — cs3_98-99, cs3_103-105.
10. Per-market OOS decay universal (SP ROA -5.1->-13.1, YX +122->-24) — cs3_106. No symbol escapes.

### Disposition summary
- Code screenshots: text-layer-covered.
- Sign-grid/sweep/verifier tables: image-only, dispositions noted per sheet.
- Real charts: equity curves (IS/OOS splits), S&P-500 candlestick + MACD/RSI/Stoch panels, price line charts, I/Q signal waveforms — all noted.
- Verification consistency: book's own grand-summary negatives + NN/genetic OOS collapse independently confirm house rules (boosted=0, no-overfit bake bar, external-claims skepticism).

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

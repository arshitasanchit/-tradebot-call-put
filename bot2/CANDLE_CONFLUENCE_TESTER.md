# Standalone candle-confluence proxy tester

Ye standalone OHLCV tester hai. Isko existing Bot2 strategy, runner, live broker, ya kisi dusre PR se connect nahi kiya gaya hai. Har closed candle par volume, momentum, trend, prior levels, aur unka synchronized confluence score nikalta hai. Transparent red/green SVG overlay aur JSON records same per-candle data se bante hain.

**Yeh genuine order flow nahi hai.** OHLCV se buyer/seller aggressor side, real L2 depth, ya proven trading edge recover nahi hota. `edge_proxy` ek heuristic confluence score hai; backtest ka `realized_edge_bps` sirf us particular sample ka measurement hai, future edge ki guarantee nahi.

## Input

CSV columns: `timestamp,open,high,low,close,volume`.

- Bars strictly increasing timestamps ke saath hone chahiye.
- Naive timestamps UTC maane jate hain.
- `volume` required hai; missing volume ko zero ya dummy value se replace nahi kiya jata.
- OHLC, positive prices, finite values, aur non-negative volume validate hote hain.

## Per-candle proxy formula

Har ready closed bar `i` par:

- ATR: previous true ranges ka `atr_period` average.
- Candle score: close location within high-low range, clamped to `[-1, 1]`.
- Volume ratio: current volume / previous `volume_lookback` bars ka average volume.
- Volume confirmation: ratio ke upar threshold se scaled `0..1`; volume score us confirmation ko candle score se multiply karta hai.
- Momentum score: current close minus `momentum_period`-bars-pahle ka close, ATR se normalize aur clamped.
- Trend score: fast EMA minus slow EMA, ATR se normalize aur clamped.
- Level score: current close ke position ko previous `level_lookback` bars ke support/resistance range ke midpoint aur half-range se normalize karke clamped. Support, resistance, aur ATR-distance bhi record hote hain.
- `edge_proxy`: candle, volume, momentum, trend, aur level scores ka equal-weight average. `break_even_component` enabled hone par six components ka average hota hai.
- Break-even component (optional): current bar ke open se cost-adjusted candidate level banata hai—green candle ke liye `open × (1 + round_trip_cost)`, red candle ke liye `open × (1 - round_trip_cost)`. Green score tab positive hota hai jab high us level tak pahunche; red score tab negative hota hai jab low us level tak pahunche. Na reach hone ya doji par score zero rahta hai. Ye current-bar-open ka causal proxy hai, actual agle bar ke entry price ka future prediction nahi.
- Positive `edge_proxy` green overpower, negative red overpower, threshold ke neeche neutral. `aligned_indicators` batata hai kaunse components us direction ke saath hain. Poori 6-component sync ke liye `min_aligned_indicators=6` use karein.

Warmup, zero ATR, zero volume baseline, ya flat prior level range par record `not_ready` rahta hai aur signal nahi deta. Future bars ka data kisi pehle candle ke features mein use nahi hota.

## Standalone backtest

- Signal closed bar `i` par banta hai.
- Entry bar `i+1` ke **open** par hota hai.
- Exit entry bar se `forward_bars - 1` baad ki bar ke **close** par hota hai.
- Open position ke andar overlapping naya trade nahi hota; exit bar ke close par naya signal agle open par allowed hai.
- Optional `cost_bps_per_side` round-trip cost ke roop mein do sides par subtract hota hai. Har trade record mein actual entry se `break_even_price` bhi store hota hai: long = `entry × (1 + round_trip_cost)`, short = `entry × (1 - round_trip_cost)`.
- `break_even_exit=True` hone par entry se scheduled exit tak price us actual break-even level ko touch kare to pehle exit hota hai. Agar bar ka open already level ke paar ho to open par exit, warna level touch par exit. Zero-cost entry bar ko immediate break-even exit se bachane ke liye check next bar se shuru hota hai; warna scheduled forward exit rahta hai.
- OHLC high/low intrabar sequence prove nahi karte, isliye break-even exit ek OHLC proxy assumption hai, genuine fill/order-flow proof nahi.
- Returns underlying price proxy ke hain, option premium/P&L ke nahi.
- `cumulative_return_pct` per-trade net percentage returns ka sum hai, compounded equity nahi.
- `break_even_exits` scheduled exit se pehle level-touch exits ki count hai; `break_even_trades` approximately zero-net trades (`abs(net_return_pct) <= 1e-8`) ki separate count hai. Purana win/loss classification (`net > 0` win, else loss) preserve kiya gaya hai, isliye zero-net trades ko separately bhi dekhein.
- `realized_edge_bps = average_return_pct * 100`, sample-only measurement.

## Run standalone

Repo root se:

```bash
cd bot2
PYTHONPATH=. python3 -m tradebot.candle_confluence \
  --csv /tmp/bars.csv \
  --output /tmp/candle_confluence.json \
  --svg /tmp/candle_confluence.svg \
  --forward-bars 3 \
  --min-edge-proxy 0.35 \
  --min-aligned-indicators 6 \
  --cost-bps-per-side 1 \
  --break-even-component \
  --break-even-exit
```

Baseline five-component/forward-only run ke liye dono break-even flags omit karein; default `min_aligned_indicators=5` rahta hai.

JSON mein `candles` (har bar ke OHLCV, indicator scores, red/green overpower, alignment, signal) aur `backtest` (trade records aur sample metrics) hote hain. SVG transparent candle overlay deta hai; har candle ka tooltip volume ratio, momentum, trend, level, aur edge proxy retain karta hai.

Python API:

```python
from tradebot.candle_confluence import (
    CandleConfluenceConfig,
    backtest_candle_confluence,
    candle_confluence_series,
    load_bars_csv,
    render_confluence_svg,
)

config = CandleConfluenceConfig(
    forward_bars=3,
    cost_bps_per_side=1.0,
    break_even_component=True,
    break_even_exit=True,
    min_aligned_indicators=6,
)
bars = load_bars_csv("/tmp/bars.csv")
records = candle_confluence_series(bars, config)
result = backtest_candle_confluence(bars, config)
svg = render_confluence_svg(records)
```

## Verification

```bash
python3 -m unittest tests.test_bot2_candle_confluence -v
python3 -m pytest -q
```

Focused standalone tests: 8 passed. Full regression suite: 189 passed, 5 subtests passed. Tests cover causal features, next-open entry, long/short break-even prices, earlier break-even exits, zero-cost behavior, and CLI JSON/SVG output. Real NIFTYBEES day CLI smoke: 375 bars, 34 signals, 33 trades, 23 break-even exits.

Genuine-data retest: [xxparthparekhxx/indian-stock-market-minute-data](https://huggingface.co/datasets/xxparthparekhxx/indian-stock-market-minute-data), NIFTYBEES ETF 1-minute OHLCV, source calendar + weekday + 09:15–15:30 IST filtering. The cost-0 five-component baseline matched the previous year-wise results exactly. The full six-component + break-even-exit run used an illustrative `cost_bps_per_side=1` (2 bps round trip), not option transaction costs:

| Year | Trades | Break-even exits | Approximately zero-net trades | Win rate | Sum of net returns | Average edge |
|---|---:|---:|---:|---:|---:|---:|
| 2022 | 8,439 | 5,719 | 5,676 | 24.26% | -170.2732% | -2.0177 bps |
| 2023 | 6,532 | 4,035 | 4,007 | 21.63% | -122.1758% | -1.8704 bps |
| 2024 | 6,998 | 4,712 | 4,694 | 24.62% | -127.1579% | -1.8171 bps |
| 2025 | 6,988 | 4,626 | 4,617 | 25.74% | -118.8872% | -1.7013 bps |
| 2026 (partial) | 6,635 | 4,474 | 4,467 | 26.86% | -114.7383% | -1.7293 bps |

Sum of net returns is not compounded equity. Win/loss labels preserve the original `net > 0` versus otherwise convention, so approximately zero-net trades are also separately counted. These are underlying-ETF OHLCV proxy measurements, not option P&L, genuine order flow, out-of-sample proof, or a profitable-edge claim.

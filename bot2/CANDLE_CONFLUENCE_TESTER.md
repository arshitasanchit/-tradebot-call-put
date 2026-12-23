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
- `edge_proxy`: candle, volume, momentum, trend, aur level scores ka equal-weight average.
- Positive `edge_proxy` green overpower, negative red overpower, threshold ke neeche neutral. `aligned_indicators` batata hai kaunse components us direction ke saath hain.

Warmup, zero ATR, zero volume baseline, ya flat prior level range par record `not_ready` rahta hai aur signal nahi deta. Future bars ka data kisi pehle candle ke features mein use nahi hota.

## Standalone backtest

- Signal closed bar `i` par banta hai.
- Entry bar `i+1` ke **open** par hota hai.
- Exit entry bar se `forward_bars - 1` baad ki bar ke **close** par hota hai.
- Open position ke andar overlapping naya trade nahi hota; exit bar ke close par naya signal agle open par allowed hai.
- Optional `cost_bps_per_side` round-trip cost ke roop mein do sides par subtract hota hai.
- Returns underlying price proxy ke hain, option premium/P&L ke nahi.
- `cumulative_return_pct` per-trade net percentage returns ka sum hai, compounded equity nahi.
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
  --min-aligned-indicators 5 \
  --cost-bps-per-side 0
```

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

config = CandleConfluenceConfig(forward_bars=3, cost_bps_per_side=1.0)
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

Focused standalone tests: 5 passed. Full regression suite: 186 passed, 5 subtests passed. Synthetic CLI smoke: 40 bars, 20 signals, 9 trades, next-open entry verified, 2 bps round-trip cost verified. Real repo SPY 5-minute sample (4,505 bars): 619 signals, 401 trades, 35.16% win rate, -11.11% cumulative return, -2.77 bps average sample edge after 2 bps round-trip cost; max cumulative drawdown 11.74%. Ye ek single real-sample measurement hai, out-of-sample proof ya profitable edge ka claim nahi. Synthetic trending data par 100% win rate milna bhi real-market edge ka proof nahi hai.

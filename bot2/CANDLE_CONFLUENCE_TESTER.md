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
- `edge_proxy`: candle, volume, momentum, trend, aur level scores ka equal-weight average. `loss_rate_component` enabled hone par six components ka average hota hai.
- Loss-rate component (optional): `loss_rate_lookback` (default 100) previous closed **forward-only baseline trades** ko green/buyer aur red/seller separately track karta hai; `net_return_pct <= 0` loss mana jata hai. Green/buyer loss strict `> loss_rate_threshold_pct` (default 55) par seller/red winning ka negative score, aur red/seller loss strict `>55%` par buyer/green winning ka positive score banta hai. Dono active, dono inactive, ya kisi direction ki history kam par signal fail-closed rahta hai. Sirf current bar tak close ho chuke trades use hote hain.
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
  --loss-rate-component \
  --loss-rate-lookback 100 \
  --loss-rate-threshold-pct 55 \
  --break-even-exit
```

Baseline five-component/forward-only run ke liye `--loss-rate-component` aur `--break-even-exit` omit karein; default `min_aligned_indicators=5` rahta hai. Loss-rate history ke liye baseline forward-only trades direction-wise use hote hain, taake bootstrap aur lookahead dono avoid hon.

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
    loss_rate_component=True,
    loss_rate_lookback=100,
    loss_rate_threshold_pct=55.0,
    min_aligned_indicators=6,
)
bars = load_bars_csv("/tmp/bars.csv")
records = candle_confluence_series(bars, config)
result = backtest_candle_confluence(bars, config)
svg = render_confluence_svg(records)
```

Day-independent runners `candle_confluence_series`/`backtest_candle_confluence` mein optional `loss_rate_values` bhi pass kar sakte hain: bars ke length ke barabar sequence, har entry mein `green_loss_pct`, `red_loss_pct`, `green_samples`, aur `red_samples`. Isse cross-day direction-wise history carry karte hue bhi har din ke features causal rahte hain.

## Verification

```bash
python3 -m unittest tests.test_bot2_candle_confluence -v
python3 -m pytest -q
```

Focused standalone tests: 11 passed. Full regression suite: 192 passed, 5 subtests passed. Tests cover causal features, next-open entry, direction-specific prior-trade loss history, strict 55% threshold and insufficient-history behavior, long/short break-even exits, zero-cost behavior, and CLI JSON/SVG output.

Genuine-data retest: [xxparthparekhxx/indian-stock-market-minute-data](https://huggingface.co/datasets/xxparthparekhxx/indian-stock-market-minute-data), NIFTYBEES ETF 1-minute OHLCV, source calendar + weekday + 09:15–15:30 IST filtering. The cost-0 five-component baseline matched the previous year-wise results exactly. Loss history used prior 100 closed forward-only baseline trades per direction with cross-day carry; only trades closed by the current bar were eligible. Across 1,188 days, green/buyer and red/seller loss rates both ranged from 37% to 72%:

| Year | Loss-rate active candles | New signals | Trades (green/red) | Sum of net returns | Average edge |
|---|---:|---:|---:|---:|---:|
| 2022 | 42,760 | 3,537 | 2,418 (1,746/672) | -0.8784% | -0.0363 bps |
| 2023 | 34,878 | 2,753 | 1,916 (1,334/582) | -0.4442% | -0.0232 bps |
| 2024 | 43,582 | 3,606 | 2,513 (1,985/528) | -1.7378% | -0.0692 bps |
| 2025 | 45,867 | 3,456 | 2,423 (1,252/1,171) | +1.4490% | +0.0598 bps |
| 2026 (partial) | 34,464 | 2,849 | 1,897 (1,222/675) | +2.0513% | +0.1081 bps |

Sum of net returns is not compounded equity. Buyer/green and seller/red are strategy-direction proxies, not genuine order-flow initiation. These are underlying-ETF OHLCV proxy measurements, not option P&L, genuine order flow, out-of-sample proof, or a profitable-edge claim.

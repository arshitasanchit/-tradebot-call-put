# Bot 2 — Microstructure Indicators

## Status

Optional, default-off module. Is PR mein genuine historical backtest result claim nahi kiya gaya hai kyunki repo/current datasets mein L2 order-book, buyer/seller-initiated tick order-flow aur timestamped news sentiment data nahi hai.

## Modules

- `bot2/tradebot/microstructure.py` — genuine input functions, optional entry filter, aur clearly labelled proxies.
- `bot2/tradebot/backtest.py` — optional `entry_filter` callback; `None` par existing baseline unchanged.
- `bot2/tradebot/runner.py` — optional paper/live `entry_filter` callback; `None` par existing behavior unchanged.

## Genuine inputs

### Order book

```python
snapshot = {
    "bids": [{"price": 100.0, "quantity": 150}, {"price": 99.0, "quantity": 50}],
    "asks": [{"price": 101.0, "quantity": 50}, {"price": 102.0, "quantity": 100}],
}
```

`(price, quantity)` tuples bhi accepted hain. Provider ko `as_of` timestamp milta hai aur us time available snapshot return karna chahiye.

### Order flow

Har trade mein timestamp, quantity aur explicit initiation side honi chahiye:

```python
{
    "timestamp": "2026-01-05T10:00:00+05:30",
    "quantity": 100,
    "aggressor_side": "buy",  # ya "sell"
}
```

`buyer_initiated: true/false` bhi accepted hai. OHLCV se buyer/seller side infer nahi ki jati; missing side par error/fail-closed behavior hai.

### News

```python
{
    "timestamp": "2026-01-05T10:00:00+05:30",
    "title": "Nifty rallies on strong growth",
    "sentiment": 0.8,  # optional, -1 se 1 tak
}
```

Default mein sirf provided sentiment scores use hote hain. Missing score par filter entry block karta hai. Free lexicon proxy explicitly enable karne ke liye:

```python
MicrostructureConfig(
    min_news_sentiment=0.1,
    allow_lexicon_news_proxy=True,
)
```

Lexicon output genuine ML/news sentiment nahi hai; ye sirf free proxy hai.

### OHLCV proxy

`ohlcv_pressure_proxy(closed_bars)` volume-weighted close-location pressure deta hai. Ye order-flow indicator nahi, sirf OHLCV proxy hai. Backtest/live call mein sirf closed bars pass karein.

## Usage

Bot 2 runtime se (repo ke `bot2/` folder ya `PYTHONPATH=bot2` ke saath):

```python
from tradebot.microstructure import MicrostructureConfig, MicrostructureEntryFilter
from tradebot.backtest import run_backtest

entry_filter = MicrostructureEntryFilter(
    config=MicrostructureConfig(
        min_book_imbalance=0.1,
        min_flow_imbalance=0.2,
        min_news_sentiment=0.1,
    ),
    order_book_provider=lambda as_of: load_snapshot(as_of),
    trade_provider=lambda as_of: load_trades(as_of),
    news_provider=lambda as_of: load_news(as_of),
)

result = run_backtest(bars, strategy=strategy, entry_filter=entry_filter)
```

Paper/live runner bhi same callback accept karta hai:

```python
runner = Runner(..., entry_filter=entry_filter)
```

`MicrostructureConfig()` default disabled hai. Enabled filter mein missing genuine data par entry block hoti hai (fail-closed).

## Verification

```bash
python3 -m unittest tests.test_bot2_microstructure -v
python3 -m py_compile bot2/tradebot/microstructure.py bot2/tradebot/backtest.py bot2/tradebot/runner.py
```

Focused tests: 12 passed. Bot 2 backtest aur runner smoke checks bhi default/block/allow paths par pass hue.

## Data limitation

Genuine historical L2/order-flow data ke liye NSE/broker feed ya subscription chahiye. Free OHLCV aur lexicon proxies ko genuine order-flow/news signals ke saath mix na karein. Is change ka purpose optional infrastructure aur verification hai, na ki profit/win-rate guarantee.

# Bot 2 — Microstructure Indicators

## Status

Optional, default-off module. Is PR mein genuine historical backtest result claim nahi kiya gaya hai kyunki repo/current datasets mein ready-made L2 order-book snapshots, market-wide buyer/seller-initiated tick order-flow aur timestamped news sentiment values nahi hain.

Is update mein missing canonical columns ke liye source adapters, schema documentation aur fail-closed tests add kiye hain. Kisi bhi parquet/CSV mein dummy ya invented historical values nahi bhare gaye hain.

## Modules

- `bot2/tradebot/microstructure.py` — canonical input functions, optional entry filter, aur clearly labelled proxies.
- `bot2/tradebot/microstructure_adapters.py` — Upstox, NSE FAO tabular rows aur GDELT ke official field mappings.
- `bot2/tradebot/backtest.py` — optional `entry_filter` callback; `None` par existing baseline unchanged.
- `bot2/tradebot/runner.py` — optional paper/live `entry_filter` callback; `None` par existing behavior unchanged.

## Canonical columns aur current gaps

| Indicator | Required canonical columns | Useful optional columns | Current OHLCV datasets mein missing |
|---|---|---|---|
| Order book | `timestamp`, `bids`, `asks`; har level mein `price`, `quantity` | `source`, instrument/sequence metadata | L2 bid/ask levels aur unka snapshot timestamp |
| Order flow | `timestamp`, `quantity`, aur explicit `aggressor_side` ya `buyer_initiated` | `price`, `trade_id`, `order_id`, `side_method`, contract metadata | Market-wide aggressor/initiation side |
| News | `timestamp`, aur `sentiment` in `[-1,1]` jab proxy disabled ho | `title`, `text`, `description`, `url`, `sentiment_source` | Timestamped news sentiment values |
| OHLCV proxy | `timestamp`, `open`, `high`, `low`, `close`, `volume` | — | Is proxy ke liye missing nahi; ye order-flow signal nahi hai |

Artist-23/rissin files mein OHLC, volume/OI aur option metadata ho sakta hai, lekin un columns se L2 depth ya market aggressor side recover nahi hoti. Spot 2026 file bhi OHLCV-only hai. Isliye in files mein naye columns add karke unhe genuine L2/news data nahi kaha ja sakta.

## Adapters

### Upstox Market Data Feed V3

`order_book_from_upstox(feed)` direct feed, `fullFeed/marketFF`, ya single-instrument `feeds` envelope accept karta hai. Multiple instruments ke liye `instrument_key` dena zaroori hai.

| Upstox field | Canonical field |
|---|---|
| `currentTs` (epoch milliseconds string) | `timestamp` (UTC datetime) |
| `marketLevel.bidAskQuote[].bidP`, `.bidQ` | `bids[].price`, `bids[].quantity` |
| `marketLevel.bidAskQuote[].askP`, `.askQ` | `asks[].price`, `asks[].quantity` |
| `firstDepth.bidP`, `.bidQ`, `.askP`, `.askQ` | Best-level fallback |

```python
from tradebot.microstructure_adapters import order_book_from_upstox

snapshot = order_book_from_upstox(feed)
```

Ye live WebSocket/Protobuf feed ka adapter hai; ye khud historical archive nahi banata. Missing bid/ask, incomplete quote ya missing timestamp par error aata hai.

### Upstox order/trade history

`order_flow_from_upstox_order_history(trades)` in fields ko map karta hai:

- `exchange_timestamp` → `timestamp` (naive broker timestamp ke liye IST assumption explicit hai)
- `quantity` → `quantity`
- `average_price` → `price`
- `transaction_type` → `order_side`
- `trade_id`, `order_id`, `exchange_order_id`, `trading_symbol`, `instrument_token` → metadata

**Important:** Upstox `transaction_type` user/order ka side hai, market-wide aggressor side nahi. Adapter usse `aggressor_side` nahi banata. Aise record ko `order_flow_features` pass karne par error aata hai; fail-closed behavior intentional hai. Sirf separately supplied genuine `aggressor_side`/`buyer_initiated` preserve hota hai.

### NSE FAO historical orders/trades

Official layout: [NSE Historical Data Order and Trade Specification v1.15](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/NSE_Hist_Order_Trade_Data_1.15.pdf); newer version: [v1.19](https://nsearchives.nseindia.com/web/mediaattachment/2026-09/NSE_Hist_Order_Trade_Data_1.19_20260902144045.pdf).

`order_flow_from_nse_fao_trades(rows, epoch_timezone, quantity_unit)` tabular rows accept karta hai:

- `Trade Time (Jiffies)` → `timestamp`; conversion `1 Jan 1980 + jiffies / 65536` seconds.
- `Trade Price`, `Strike Price` (paise) → rupees `price`, `strike`.
- `Trade Quantity` → `quantity`; `quantity_unit` (`shares` ya `lots`) mandatory hai kyunki full/trim layouts ka unit different ho sakta hai.
- `Trade Number`, `Buy Order Number`, `Sell Order Number`, buy/sell algo aur client identity → metadata.
- `Symbol`, `Instrument`, `Expiry Date`, `Option Type` → contract metadata.

`order_events_from_nse_fao(rows, epoch_timezone, quantity_unit)` order events ke liye `Order Number`, `Transaction Time (Jiffies)`, `Buy / Sell Indicator`, `Activity Type` (`1` entry, `3` cancel, `4` mod), `Volume Original Order Qty`/`Buy/Sell Order Quantity`, `Volume Disclosed`, `Limit Price`/`Buy/Sell Price` aur remaining order flags map karta hai.

Do important limitations:

1. NSE trade record mein buy aur sell dono order numbers hote hain. Isse aggressor side infer nahi ki jati; explicit genuine initiation data ke bina order-flow filter block rahega.
2. Order events ready-made `bids`/`asks` snapshot nahi hain. L2 reconstruct karne ke liye orders + trades ka replay, fills/cancels/mods aur quantity units handle karne honge. Raw fixed-width DAT decoder aur complete replay is update mein implement nahi kiye gaye hain.

`epoch_timezone` bhi mandatory hai: cited layout epoch define karta hai, lekin timezone ko silently assume karna lookahead risk ban sakta hai. Source-verified timezone pass karein.

### GDELT DOC 2.0

Official background: [GDELT DOC 2.0 API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/).

`news_from_gdelt(items)` in mappings ko handle karta hai:

- `seendate` (`YYYYMMDDHHMMSS`, UTC) → `timestamp`; `timestamp_basis` record hota hai kyunki ye GDELT ke dekhne ka time ho sakta hai, necessary publication time nahi.
- `title`, `url`, available `text`/`description` → news metadata.
- `tone` on GDELT's `-100` to `+100` scale → `sentiment = tone / 100`, with `sentiment_source = "gdelt_tone_scaled"`.
- Already normalized `sentiment` in `[-1,1]` bhi accepted hai; raw tone ko silently `[-1,1]` nahi माना jata.

GDELT art-list output full article text nahi deta. Lexicon proxy sirf `allow_lexicon_news_proxy=True` par use hoga. API ki rolling coverage window aur desired historical range verify karna zaroori hai; adapter se 2017–2026 archive guarantee nahi milta.

## Canonical input examples

### Order book

```python
snapshot = {
    "timestamp": "2026-01-05T10:00:00+05:30",
    "bids": [{"price": 100.0, "quantity": 150}, {"price": 99.0, "quantity": 50}],
    "asks": [{"price": 101.0, "quantity": 50}, {"price": 102.0, "quantity": 100}],
}
```

`(price, quantity)` tuples bhi accepted hain. Provider ko `as_of` timestamp milta hai aur us time available snapshot return karna chahiye.

### Order flow

```python
{
    "timestamp": "2026-01-05T10:00:00+05:30",
    "quantity": 100,
    "aggressor_side": "buy",
}
```

`buyer_initiated: true/false` bhi accepted hai. `order_side` alone kaafi nahi hai; OHLCV se buyer/seller side infer nahi ki jati.

### News

```python
{
    "timestamp": "2026-01-05T10:00:00+05:30",
    "title": "Nifty rallies on strong growth",
    "sentiment": 0.8,
    "sentiment_source": "provided",
}
```

Default mein sirf provided sentiment scores use hote hain. Missing score par filter entry block karta hai. Free lexicon proxy explicitly enable karne ke liye:

```python
MicrostructureConfig(
    min_news_sentiment=0.1,
    allow_lexicon_news_proxy=True,
)
```

Lexicon output genuine ML/news sentiment nahi hai; ye sirf free proxy hai. GDELT tone scaling bhi source-tone transformation hai, iska source label output mein retained rahega.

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

`MicrostructureConfig()` default disabled hai. Enabled filter mein missing genuine data par entry block hoti hai (fail-closed). Future-dated trades/news `as_of` ke baad exclude hote hain; order-book snapshot ke liye bhi timestamp missing ya `as_of` se future hone par entry block hoti hai.

## Verification

```bash
python3 -m unittest tests.test_bot2_microstructure -v
python3 -m py_compile bot2/tradebot/microstructure.py bot2/tradebot/microstructure_adapters.py bot2/tradebot/backtest.py bot2/tradebot/runner.py
```

Focused tests: 23 passed. Bot 2 backtest aur runner smoke checks bhi default/block/allow paths par pass hue.

## Data limitation / next input needed

Genuine historical columns populate karne ke liye approved NSE/broker L2 snapshot ya order+trade dataset, explicit market initiation data, aur timestamped news sentiment dataset chahiye. Is change ka purpose optional infrastructure, schema mapping aur verification hai; ye profit/win-rate guarantee ya genuine historical backtest result nahi deta.

# Bot 2 — Microstructure Indicators

## Status

Optional, default-off module. Genuine historical L2/order-flow backtest result abhi claim nahi kiya gaya hai: ready-made NSE L2 snapshots aur market-wide aggressor-side data abhi data-gated hain.

Is update mein Upstox/NSE/GDELT source adapters, NSE full/trim fixed-width decoders, GDELT 2.0 ka verified raw sample, schema documentation aur fail-closed tests add kiye hain. GDELT sample ek 15-minute global update hai, complete backtest archive nahi. NSE ka official public F&O order/trade sample bhi local verification ke liye mila; uski raw ZIP/extracted records repo mein commit nahi kiye gaye kyunki NSE agreement publication/redistribution ko restrict karta hai. Kisi bhi dataset mein dummy ya invented historical values nahi bhare gaye hain.

## Modules

- `bot2/tradebot/microstructure.py` — canonical input functions, optional entry filter, aur clearly labelled proxies.
- `bot2/tradebot/microstructure_adapters.py` — Upstox, NSE FAO tabular rows aur GDELT DOC field mappings.
- `bot2/tradebot/gdelt_v2.py` — GDELT 2.0 61-column schema, raw ZIP/CSV loader, MD5 check aur AvgTone mapping.
- `bot2/tradebot/gdelt_geg.py` — GDELT GEG GCNLAPI JSONL/gzip article loader, per-file MD5 downloader, article-level score mapping aur entity validation.
- `bot2/tradebot/gdelt_gkg.py` — official GDELT GKG 1.0 daily ZIP/nameset parser with pinned SHA-256 downloads, six-value tone validation aur day-only metadata; exact timestamps/article text nahi banata.
- `bot2/tradebot/times_of_india_headlines.py` — CC0 Times of India headline CSV iterator with optional SHA-256/date/keyword filters; day-only timestamps aur missing sentiment ko invent nahi karta.
- `bot2/tradebot/nse_decoder.py` — NSE full/trim FAO fixed-width order/trade decoders with explicit specification version and quantity units.
- `bot2/tradebot/nse_sample.py` — pinned official NSE sample ZIP SHA-256/size/member verification, local download, aur ZIP stream decoder; raw sample commit nahi hota.
- `bot2/tradebot/contract_master.py` — dated contract-identity/lot-size master; explicit exchange trade date ke saath NSE lots ko shares mein convert karta hai, default lot size nahi.
- `bot2/tradebot/nse_lot_size.py` — official NSE `fo_mktlots` CSV parser, expiry-month master, pinned historical downloader; raw CSV commit nahi hota.
- `bot2/tradebot/nse_market_activity.py` — official NSE F&O market-activity ZIP verifier/parser; `TRD_QTY / NO_OF_CONT` se exact per-contract lot size nikalta hai, raw ZIP commit nahi hota.
- `bot2/tradebot/nse_udiff_bhavcopy.py` — official NSE UDiFF F&O bhavcopy ZIP verifier/parser; `NewBrdLotQty` se dated per-contract lot-size master banata hai, raw ZIP commit nahi hota.
- `bot2/tradebot/nse_fo_contract.py` — official NSE `NSE_FO_contract_DDMMYYYY.csv.gz` verifier/parser; mandatory snapshot date/timezone, NSE-1980 epoch aur paise-strike decoding ke saath dated lot-size master banata hai.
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
2. Order events ready-made `bids`/`asks` snapshot nahi hain. `nse_decoder.py` full FAO 111/112-byte orders, 123/124-byte trades aur trim 91/103-byte records decode karta hai. `spec_version` mandatory hai: v1.15 full FAO fields shares kehte hain, jabki v1.19 section 5.5 derivative volumes ko contract units/lots kehta hai. Decoder record length se unit guess nahi karta; delivered specification ke according version pass karein. Complete L2 replay abhi alag validated matching-engine ka kaam hai: fills/cancels/mods, market/IOC/stop orders, iceberg aur auction rules handle karne honge. [nsetick](https://github.com/arnav127/nsetick) (MIT) ek open-source parser/replay reference hai, lekin usme NSE data included nahi hai.

`epoch_timezone` bhi mandatory hai: cited layout epoch define karta hai, lekin timezone ko silently assume karna lookahead risk ban sakta hai. Source-verified timezone pass karein.

Raw fixed-width file se:

```python
from tradebot.nse_decoder import decode_nse_fao_file

orders = decode_nse_fao_file(
    "FAO_Orders_DDMMYYYY_01.DAT.gz", "orders", epoch_timezone,
    spec_version="1.19",
)
trades = decode_nse_fao_file(
    "FAO_Trades_DDMMYYYY_01.DAT.gz", "trades", epoch_timezone,
    spec_version="1.19",
)
```

Decoder canonical order/trade records deta hai, ready-made order-book snapshots nahi. Trim records ke liye `quantity_unit="lots"` hota hai; full records ka unit explicit `spec_version` par depend karta hai.

### Official NSE public sample (verified, local-only raw data)

NSE ke [historical-data page](https://www.nseindia.in/static/market-data/eod-historical-data-subscription) par official `Sample_FOsegment.zip` available hai. Iska pinned SHA-256 `9d3eb704a03935b8a3c831c62a161a6070228dd17cce4f7320f400ab63062f85` hai; ZIP mein 112-byte order aur 124-byte trade records hain. `nse_sample.py` size, SHA-256, ZIP members, member sizes aur CRC verify karke hi stream karta hai.

```bash
PYTHONPATH=bot2 python3 -m tradebot.nse_sample /path/Sample_FOsegment.zip --download
```

Raw ZIP/extracted records aur sample-derived output is repo mein commit nahi kiye gaye: [NSE agreement](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/NDAL-v.2024-Historical%20Order%20and%20Trade%20Data%20Agreement.docx) publication/reproduction/redistribution ko prior written consent ke bina restrict karta hai. Source metadata: `bot2/harness/data/nse_fao/manifest.json`.

Ye sample order/trade messages deta hai, ready-made L2 snapshots ya explicit market-wide aggressor side nahi. Isse complete L2 replay ya NIFTY backtest coverage claim nahi ki jayegi; sample ke timestamps/symbols bhi backtest se pehle quality-check hone chahiye.

### Dated contract lot-size conversion

v1.19 mein derivative volumes lots/contract units ho sakte hain. Unhe shares mein convert karne ke liye approved contract master ke dated rows chahiye; koi default NIFTY/BANKNIFTY lot size assume nahi kiya jata.

```python
from tradebot.contract_master import ContractLotSizeMaster
from tradebot.microstructure_adapters import order_flow_from_nse_fao_trades

master = ContractLotSizeMaster(approved_contract_master_rows)
converted = order_flow_from_nse_fao_trades(
    rows,
    epoch_timezone,
    "lots",
    contract_master=master,
    trade_date=exchange_trade_date,
)
```

Har master row mein canonical `symbol`, `instrument`, `expiry`, rupees `strike`, `option_type`, positive integer `lot_size`, `effective_from`, optional `effective_to`, aur source label hona chahiye. Official NSE `Strike Price` paise ko rupees mein normalize kiya jata hai. `trade_date` explicit exchange date ya record ka `trade_date` field hona chahiye; UTC timestamp se date infer nahi ki jati. Quantity aur disclosed quantity dono shares mein convert hote hain, saath mein `lot_size`, `lot_size_source`, `lot_size_trade_date` metadata bhi rehta hai. Missing, future-only, ya overlapping/ambiguous mapping par error aata hai.

`order_flow_features` ab `quantity_unit="lots"` wale trade ko explicit valid `lot_size` ke bina reject karta hai; unconverted lots ko shares ke saath aggregate nahi kiya ja sakta.

### Official NSE market-lot files (verified acquisition)

NSE ke official `fo_mktlots` CSV files se index/stock sections, expiry-month columns aur positive lot sizes parse kiye ja sakte hain. Verified sources: [latest](https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv), [31-10-2023](https://nsearchives.nseindia.com/content/fo/fo_mktlots_31102023.csv), [28-09-2023](https://nsearchives.nseindia.com/content/fo/fo_mktlots_28092023.csv), aur [2019 inline file](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/fo_mktlots%20(2)_3.csv). Pinned hashes: `bot2/harness/data/nse_fao/lot_size_sources.json`.

```python
from tradebot.nse_lot_size import NseFoMktLotsMaster, download_nse_fo_mktlots

path = download_nse_fo_mktlots("31102023", "/tmp/fo_mktlots_31102023.csv")
master = NseFoMktLotsMaster.from_csv(
    path.read_bytes(),
    effective_from=verified_effective_date,
    source="https://nsearchives.nseindia.com/content/fo/fo_mktlots_31102023.csv",
)
```

Filename/download date ko effective date na banaye: circular/file ke verified effective date ko explicit `effective_from` dena zaroori hai. Zero/blank values unavailable hain; unhe positive lot size nahi banaya jata. Raw CSV files repo mein commit nahi kiye gaye; official terms aur source retain karein. Ye verified files complete 2017–2026 effective-date history nahi hain.

### Official NSE F&O market-activity reports (exact daily lot observations)

NSE ke official market-activity ZIP files mein contract-wise options file `opDDMMYYYY.csv` hoti hai. Usmein `TRD_QTY` traded quantity aur `NO_OF_CONT` number of contracts deta hai, isliye exact lot size `TRD_QTY / NO_OF_CONT` se derive ho sakta hai. `bot2/tradebot/nse_market_activity.py` is ZIP ko SHA-256 se verify karke sirf usi report date ke liye canonical contract rows banata hai; non-integer, duplicate, missing ya invalid values par fail-closed error deta hai.

```python
from datetime import date
from tradebot.nse_market_activity import build_contract_lot_size_master

master = build_contract_lot_size_master(
    "/tmp/fo01042015.zip",
    date(2015, 4, 1),
    expected_sha256="verified-file-sha256",
)
```

Raw NSE ZIP/extracted files repo mein commit nahi kiye jate. Har downloaded file ka hash verify karna zaroori hai; ek report ke rows ko baaki dino par automatically apply mat karo. Ye exact daily observations hain, reconstructed ya complete historical lot-size archive ka claim nahi.

### NSE UDiFF F&O bhavcopy contract lot sizes (verified acquisition)

Official NSE UDiFF F&O bhavcopy mein har contract row par `NewBrdLotQty` hota hai. Isliye dated contract-level lot-size master direct official ZIP se ban sakta hai; koi default lot size assume nahi hota. URL pattern: `BhavCopy_NSE_FO_0_0_0_YYYYMMDD_F_0000.csv.zip`. Parser `STO/IDO/STF/IDF` ko `OPTSTK/OPTIDX/FUTSTK/FUTIDX` map karta hai, futures ka blank option type `FF` banata hai, aur har row ka `TradDt` verify karta hai. Duplicate contracts, invalid/zero/non-integer lots, wrong dates aur hash mismatch par fail-closed error deta hai.

```python
from tradebot.nse_udiff_bhavcopy import download_nse_udiff_fno, build_contract_lot_size_master

path = download_nse_udiff_fno(
    "2024-08-29",
    "/tmp/BhavCopy_NSE_FO_20240829.zip",
    expected_sha256="0b250acea48d6f0ba7eb802ab3d650dd5015eacee16b184816556a49d6fc5b08",
)
master = build_contract_lot_size_master(
    path, "2024-08-29", expected_sha256="0b250acea48d6f0ba7eb802ab3d650dd5015eacee16b184816556a49d6fc5b08"
)
```

Verified official example: **37,647 unique contract rows / 1,310,955-byte ZIP**, SHA-256 `0b250acea48d6f0ba7eb802ab3d650dd5015eacee16b184816556a49d6fc5b08`. NSE ke all-reports page ke according old F&O bhavcopy 2024-07-08 se discontinued hokar UDiFF par switch hua; phir bhi har date/file ka coverage aur hash independently verify karna hoga. Ye complete pre-2024-07-08 history ya har contract/day guarantee nahi deta. Raw ZIP/CSV commit nahi kiye gaye. Source manifest: `bot2/harness/data/nse_fao/udiff_bhavcopy_sources.json`.

### NSE F&O contract-master CSV.GZ (verified acquisition)

Official `NSE_FO_contract_DDMMYYYY.csv.gz` files mein contract identity, expiry, strike, option type, minimum lot aur board lot (`NewBrdLotQty`) milte hain. Verified files 150-column CSV schema use karti hain. URL pattern: `https://nsearchives.nseindia.com/content/fo/NSE_FO_contract_DDMMYYYY.csv.gz`. Parser snapshot date aur source-verified `epoch_timezone` mandatory leta hai; NSE Masters Data specification ke according time fields 1980-01-01 epoch hain, FO strikes paise hain, aur futures strike `-1` hai. Placeholder aur NSETEST dummy rows exclude hote hain; deleted, duplicate, invalid lot/strike/expiry rows fail-closed reject hote hain. `PrtdToTrad` metadata rahta hai, eligibility filter nahi banata kyun verified futures rows bhi `0` hain.

```python
from tradebot.nse_fo_contract import download_nse_fo_contract_master, build_contract_lot_size_master

path = download_nse_fo_contract_master(
    "2024-08-29",
    "/tmp/NSE_FO_contract_29082024.csv.gz",
    expected_sha256="1c7625e4f5cec2407da337cbed68aaccd277a2c7f2c233ffc151ae1b4936b3df",
)
master = build_contract_lot_size_master(
    path,
    "2024-08-29",
    epoch_timezone="UTC",
    expected_sha256="1c7625e4f5cec2407da337cbed68aaccd277a2c7f2c233ffc151ae1b4936b3df",
)
```

Verified official files: **2024-04-15 (81,400 parsed rows)**, **2024-06-28 (77,307)** aur **2024-08-29 (78,919)**. 2024-08-29 par UDiFF ke **24,663 overlapping contracts** mein lot-size mismatch **zero** tha. Circular `FAOP61157` confirm karta hai ki `fo_mktlots.csv`/`Qtyfreeze.csv` 2024-04-15 se discontinu hue; 2024-04-14, 2023-04-15 aur 2015-04-01 URL probes 404 hue. Ye complete pre-2024-04-15 ya har contract/day history guarantee nahi deta; har file ka hash, snapshot date aur timezone independently verify karna hoga. Raw GZIP/CSV/PDF commit nahi kiye gaye. Source manifest: `bot2/harness/data/nse_fao/fo_contract_master_sources.json`.

### NSE index lot-size circular catalog (verified metadata)

Official NSE circulars se index-derivative lot-size revisions ke exact observations aur effective/transition dates verify kiye gaye hain. Catalog: `bot2/harness/data/nse_fao/lot_size_circular_sources.json`. Ismein FAOP56233, FAOP61415, FAOP64625, FAOP67372 aur FAOP70616 ke pinned PDF size/SHA-256, present/revised lots aur contract-specific transition notes retained hain. Raw PDFs commit nahi kiye gaye.

Ye catalog provenance aur verified observations deta hai, complete contract-level 2017–2026 history nahi. Har revision ko har contract par automatically apply mat karein; official circular ke expiry-, contract- aur index-specific transition rules check karne honge. Complete stock-derivative history ke liye official contract files ya market-activity reports abhi bhi zaroori hain.

### GDELT DOC 2.0

Official background: [GDELT DOC 2.0 API](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/).

`news_from_gdelt(items)` in mappings ko handle karta hai:

- `seendate` (`YYYYMMDDHHMMSS`, UTC) → `timestamp`; `timestamp_basis` record hota hai kyunki ye GDELT ke dekhne ka time ho sakta hai, necessary publication time nahi.
- `title`, `url`, available `text`/`description` → news metadata.
- `tone` on GDELT's `-100` to `+100` scale → `sentiment = tone / 100`, with `sentiment_source = "gdelt_tone_scaled"`.
- Already normalized `sentiment` in `[-1,1]` bhi accepted hai; raw tone ko silently `[-1,1]` nahi माना jata.

GDELT art-list output full article text nahi deta. Lexicon proxy sirf `allow_lexicon_news_proxy=True` par use hoga. API ki rolling coverage window aur desired historical range verify karna zaroori hai; adapter se 2017–2026 archive guarantee nahi milta.

### GDELT 2.0 Event files (verified raw source)

GDELT ke [raw data page](https://gdeltproject.org/data.html) ke according event/graph datasets free/open hain. Actual GDELT 2.0 `/gdeltv2/` file verify kiya gaya: headerless tab-delimited **61 fields**, `AvgTone` field 35, `DATEADDED` field 60 (`YYYYMMDDHHMMSS`, UTC), `SOURCEURL` field 61. `/events/` wala 58-field daily file GDELT 2.0 ke is schema se different hai; use is loader se parse na karein.

```python
from tradebot.gdelt_v2 import iter_gdelt_v2_events

items = iter_gdelt_v2_events(
    "bot2/harness/data/gdeltv2/20261223191500.export.CSV.zip",
    expected_md5="90c7937c5ce8321f1fb0006ea16992d0",
)
for item in items:
    ...
```

Historical file ke liye verified timestamp aur per-file MD5 dena zaroori hai:

```python
from tradebot.gdelt_v2 import download_gdelt_v2_event_file

path = download_gdelt_v2_event_file(
    "20261223191500",
    "/tmp/20261223191500.export.CSV.zip",
    expected_md5="90c7937c5ce8321f1fb0006ea16992d0",
)
```

Downloader SHA/MD5 mismatch par file retain nahi karta. Ye sirf verified file acquisition hai; poora date-range archive ya NIFTY-specific coverage automatically nahi banta.

`AvgTone / 100` ko `sentiment` banata hai aur `sentiment_source="gdelt_v2_avg_tone_scaled"` retain karta hai. Ye event-level source tone hai, full article-level ML sentiment nahi. Event file mein article title/full text nahi hota; empty text par lexicon proxy neutral score nahi banata. Repo mein added sample sirf **1,136 rows / ek 15-minute global update** hai; NIFTY-specific ya complete historical backtest ke liye poore date-range files download aur coverage verify karne honge. Source manifest: `bot2/harness/data/gdeltv2/manifest.json`; citation: GDELT Project.

### GDELT GEG GCNLAPI article-level sentiment (verified acquisition)

[GDELT ke official GEG announcement](https://blog.gdeltproject.org/announcing-the-global-entity-graph-geg-neural-sentiment-dataset/) ke according ye dataset 103 million se zyada English-language articles ka article-level neural sentiment deta hai (official described coverage: 2016-07-17 se 2019-10-04). Har row mein `date`, `url`, `lang`, `polarity`, `magnitude`, `score` aur `entities` ho sakte hain. Full dataset 5.7GB compressed / 21GB uncompressed hai ya BigQuery mein available hai; isliye ye complete NIFTY archive guarantee nahi deta.

Official v3 file list se per-file acquisition possible hai. Har download par timestamp aur expected MD5 mandatory hai:

```python
from tradebot.gdelt_geg import download_gdelt_geg_file, iter_gdelt_geg_articles

path = download_gdelt_geg_file(
    "20160717144500",
    "/tmp/20160717144500.geg-gcnlapi.json.gz",
    expected_md5="13ca574d766a2dd8b96aada5233613d0",
)
for item in iter_gdelt_geg_articles(path, expected_md5="13ca574d766a2dd8b96aada5233613d0"):
    ...
```

`score` ko canonical `sentiment` banata hai aur `sentiment_source="gdelt_geg_gcnlapi_score"` retain karta hai. Earliest records mein score missing ho sakta hai; un records ko neutral/zero sentiment nahi banaya jata, unka `sentiment_source="unavailable"` rehta hai. Entity name, mention count aur salience validate hote hain. Verified local sample: **1,647 rows / 636,167 bytes**, MD5 `13ca574d766a2dd8b96aada5233613d0`; is sample mein NIFTY mention nahi mila. Raw GEG files repo mein commit nahi kiye gaye. Source manifest: `bot2/harness/data/gdelt_geg/manifest.json`.

### GDELT GKG 1.0 daily namesets (verified partial news/tone acquisition)

Official GKG codebook ke according har daily ZIP mein 11 tab-separated fields hote hain: `DATE`, `NUMARTS`, `COUNTS`, `THEMES`, `LOCATIONS`, `PERSONS`, `ORGANIZATIONS`, `TONE`, `CAMEOEVENTIDS`, `SOURCES`, `SOURCEURLS`. `TONE` ke chhe values ka order `tone`, `positive`, `negative`, `polarity`, `activity density`, `self/group density` hai; tone scale **-100…+100** hai. Parser har row ka date, member, row width, positive `NUMARTS`, six numeric tone values aur ranges validate karta hai. Keyword filter optional hai, lekin complete NIFTY coverage guarantee nahi deta.

```python
from tradebot.gdelt_gkg import download_gdelt_gkg_file, iter_gdelt_gkg_namesets

path = download_gdelt_gkg_file(
    "2024-01-01",
    "/tmp/20240101.gkg.csv.zip",
    expected_sha256="9645ff3b7c2d7817446bb8f696b9fba53d1291a3bb67016ae193fd83992145de",
)
rows = iter_gdelt_gkg_namesets(
    path,
    "2024-01-01",
    expected_sha256="9645ff3b7c2d7817446bb8f696b9fba53d1291a3bb67016ae193fd83992145de",
    keywords=["NIFTY"],
)
```

Verified official example: **21,381,087-byte ZIP / 53,795 nameset rows / 57 NIFTY-keyword rows / 6,356 India-related rows / 60,623 source-URL entries**, SHA-256 `9645ff3b7c2d7817446bb8f696b9fba53d1291a3bb67016ae193fd83992145de`; real downloader bhi same hash par pass hua. `DATE` source news media ka publication day hai, exact article timestamp nahi; output mein `timestamp=None` rahta hai. Pehla tone value `/100` karke `sentiment` diya jata hai with `sentiment_source="gdelt_gkg_nameset_tone_scaled"` aur `sentiment_basis="nameset_average_daily_not_article_level"`; headline text ya article-level sentiment invent nahi hota. Raw ZIP commit nahi kiya. Source manifest: `bot2/harness/data/gdelt_gkg/manifest.json`.

### Times of India CC0 headlines (partial, day-only acquisition)

Hugging Face ka official dataset card/API `community-datasets/times_of_india_news_headlines` ko **CC0-1.0** label karta hai; card ke according **3,297,173 examples / 260,939,306 bytes**, 2001 se mid-2020 tak aur fields `publish_date`, `headline_category`, `headline_text` hain. Raw CSV wahan hosted nahi hai; loader manual Harvard Dataverse download maangta hai aur sandbox mein Dataverse requests HTTP 403 return hue. Isliye raw file fetch/commit nahi ki gayi aur real-file row count/hash claim nahi kiya.

`bot2/tradebot/times_of_india_headlines.py` manually supplied header/headerless three-column CSV ko stream karta hai, optional SHA-256 aur inclusive date/keyword filters deta hai. Har record mein `timestamp=None`, `timestamp_basis="day"`, `sentiment=None`, `sentiment_source="unavailable"` rahta hai; exact publication time ya sentiment invent nahi hota. Ye single-outlet English headlines archive hai, keyword filter complete NIFTY coverage guarantee nahi deta, aur canonical exact-time sentiment filter ke liye separately genuine data zaroori hai. Source manifest: `bot2/harness/data/news/times_of_india_headlines_sources.json`.

## Deep-search source verdict

| Source | Verdict |
|---|---|
| NSE Historical Order & Trade Data | Official full order/trade product subscription/SFTP/cloud ke peeche hai. Official public F&O sample ZIP verify hua aur local decoder support add hua; raw sample commit nahi kiya. Ye ready-made L2/aggressor archive nahi hai. |
| `arnav127/nsetick` | MIT-licensed parser/replay reference aur layout specs verify hue; NSE dataset khud include nahi. |
| Quantsapp Order Flow | Second-by-second buyer/seller-initiated flow ka claim hai (28 Feb 2024+), lekin login/OTP aur provenance/license verify nahi hue; isliye is PR mein use nahi kiya. |
| GDELT 2.0 raw events | Official, free/open, actual file aur 61-field schema verify hua; verified sample + mandatory-MD5 historical downloader add kiya. |
| GDELT GEG GCNLAPI | Official article-level neural-sentiment schema aur public v3 file list verify hue; mandatory-MD5 loader/downloader + 1,647-row local sample add kiya. Global/random English coverage hai, complete NIFTY history nahi. |
| GDELT GKG 1.0 daily namesets | Official daily ZIP/codebook verify hue; pinned-SHA-256 downloader/parser + real 2024-01-01 sample add kiya. Day-only nameset tone/entities/source URLs milte hain; exact article timestamps, headline text, article-level sentiment ya complete NIFTY history nahi. |
| GDELT DOC 2.0 ArtList | Official documentation ke according default window last 3 months hai aur `seendate` publication time nahi, seen time hai. Live smoke unavailable raha; naya DOC downloader ya complete archive claim nahi kiya. |
| Times of India News Headlines (CC0) | HF card/API license aur schema verify hue; day-only headlines ka partial parser + metadata add kiya. Raw Dataverse file access-blocked thi, isliye real archive, exact timestamps, sentiment ya complete NIFTY history claim nahi kiya. |
| NSE `fo_mktlots` CSV | Official latest/2019/2023 files verify hue; parser, expiry-month master aur pinned downloader add kiye. Effective-date history abhi complete nahi. |
| NSE index lot-size circulars | FAOP56233/61415/64625/67372/70616 ke official PDFs, exact revisions, effective dates aur transition notes verify hue; pinned metadata catalog add kiya. Complete contract-level history abhi missing hai. |
| NSE F&O market-activity ZIP | Official `opDDMMYYYY.csv` se `TRD_QTY / NO_OF_CONT` exact daily lot observations verify hue; SHA-256 verifier/parser add kiya. Raw files commit nahi kiye; har report ka hash verify karna zaroori. |
| NSE UDiFF F&O bhavcopy | Official 34-column UDiFF ZIP verify hua; `NewBrdLotQty` se 37,647 unique dated contract rows aur real master lookup pass hue. SHA-256 downloader/parser add kiya; raw files commit nahi kiye. |
| NSE F&O contract-master CSV.GZ | Official 150-column files 2024-04-15/06-28/08-29 verify hue; NSE-1980 epoch, paise strikes, placeholders/NSETEST handling aur pinned downloader add kiye. 24,663 UDiFF-overlap contracts mein zero lot mismatch; complete earlier/every-date history abhi prove nahi. |
| `ShabbirHasan1/NSE-Data` tick CSV | Actual files ka schema `timestamp,ltp,volume` hai; L2 bid/ask ya aggressor side nahi, isliye missing inputs ke liye use nahi kiya. |
| NSE order-number aggressor research | arXiv method useful lead hai, lekin official FAO buy/sell field semantics passive/aggressive order ko uniquely define nahi karte; inferred side ko genuine aggressor data nahi mana. |
| `djjain21` market-depth repo | Tick-depth ka claim hai, lekin full data paid/no clear license aur vendor provenance unverified; use nahi kiya. |
| GitHub tick/L2 candidates (`anshkumar/nse-tick-data`, `Ar11-kgp/...Orderbook...`, `Moka-max/...`, Fyers depth recorders) | Kuch files timestamp/price/volume ya notebooks hain, kuch mock/live-credential frameworks; verified genuine historical L2 snapshot archive nahi mila. Inferred/replayed depth ko source data nahi mana. |
| GitHub aggressor-side candidates (`lobtox`, `tickrecorder`, `VenomCandle`, `Hawkes_Modeling`, OneTick/vendor paths) | Lee-Ready/order-side/timestamp inference, live vendor access ya commercial authorization chahiye; verified free historical market-wide aggressor archive nahi mila. `Hawkes_Modeling` ke result CSVs model outputs hain, raw DAT dataset included nahi; inferred labels genuinely initiated flow nahi banate. |
| GitHub NIFTY/news-sentiment candidates (`ridham1102/nlp-sentiment-risk-filter`, `RatnaAnimesh/nifty-sentiment-trading`, `LARRYDMO/news-sentiment`, `dishankj100/indian-news-sentiment-analyzer`, `DenC16/Indian-News-Sentiment-Analysis`, `Dwarak18/indian_express_articles`, `naraharisrivatsa/India-Headlines-News-Dataset`, `XProtocol0/L3Cube-IndicNews-Classifier-Summarizer`) | Aggregated/unlicensed parquet, missing raw CSV, live NewsAPI/LLM/RSS app, ya external Kaggle/Dataverse dataset; complete timestamped NIFTY news/sentiment history verify nahi hui. CC0 TOI card ka partial parser alag add kiya; in repos ka raw dataset is PR mein add nahi kiya. |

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
    "quantity_unit": "shares",
    "aggressor_side": "buy",
}
```

`buyer_initiated: true/false` bhi accepted hai. `order_side` alone kaafi nahi hai; OHLCV se buyer/seller side infer nahi ki jati. Quantity shares mein honi chahiye; lots ke liye dated contract-master conversion zaroori hai.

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
python3 -m unittest tests.test_bot2_microstructure tests.test_bot2_gdelt_v2 tests.test_bot2_gdelt_geg tests.test_bot2_gdelt_gkg tests.test_bot2_nse_decoder tests.test_bot2_nse_sample tests.test_bot2_contract_master tests.test_bot2_nse_lot_size tests.test_bot2_nse_circular_sources tests.test_bot2_nse_udiff_bhavcopy tests.test_bot2_nse_fo_contract tests.test_bot2_times_of_india_headlines -v
python3 -m py_compile bot2/tradebot/microstructure.py bot2/tradebot/microstructure_adapters.py bot2/tradebot/contract_master.py bot2/tradebot/gdelt_v2.py bot2/tradebot/gdelt_geg.py bot2/tradebot/gdelt_gkg.py bot2/tradebot/nse_decoder.py bot2/tradebot/nse_sample.py bot2/tradebot/nse_lot_size.py bot2/tradebot/nse_udiff_bhavcopy.py bot2/tradebot/nse_fo_contract.py bot2/tradebot/times_of_india_headlines.py bot2/tradebot/backtest.py bot2/tradebot/runner.py
```

Focused tests: 70 passed. Full suite: 204 passed, 5 subtests passed. Bot 2 backtest aur runner smoke checks bhi default/block/allow paths par pass hue. Official NSE sample ke 300,000 orders aur 300,000 trades local format verification mein parse hue; official NSE lot-size CSV, GDELT ZIP, GDELT GEG sample (1,647 rows), GDELT GKG 2024-01-01 sample (53,795 nameset rows; 57 NIFTY-keyword rows; 60,623 source-URL entries), five NSE circular PDFs, UDiFF bhavcopy ZIP (37,647 rows) aur teen NSE contract-master files (81,400/77,307/78,919 parsed rows; 24,663 UDiFF-overlap contracts mein zero lot mismatch) bhi pinned-hash smoke tests mein verify hue. CC0 TOI parser ke synthetic tests bhi pass hue; raw Dataverse file access-blocked tha, isliye uske liye real archive verification claim nahi hai. Ye sample-derived backtest result nahi hai.

## Data limitation / next input needed

Genuine historical L2/order-flow columns populate karne ke liye abhi bhi approved NSE/broker order+trade dataset aur explicit market initiation data chahiye. Official NSE public sample local format verification ke liye use ho sakta hai, lekin ready-made L2 ya aggressor data nahi hai. Official market-lot CSV files verified dates tak lot-size acquisition dete hain; naya circular catalog five index-derivative revisions verify karta hai. UDiFF parser ne 2024-08-29 ke 37,647 unique contract rows verify kiye; naya contract-master parser ne 2024-04-15, 2024-06-28 aur 2024-08-29 files bhi verify kiye, lekin complete pre-2024-04-15/every-date/contract-day effective-date history abhi missing hai. GDELT v2 downloader har file ka verified MD5 mangta hai; added v2 sample sirf ek 15-minute global update hai. GEG loader article-level score aur entities preserve karta hai, lekin source global/random English coverage hai. GKG loader day-only nameset tone/entities/source URLs deta hai; exact article timestamps, headline text, article-level sentiment ya complete NIFTY history abhi missing hai. CC0 TOI archive day-only/headline-only aur unscored hai; GDELT DOC API ka default window last 3 months hai. Isliye complete timestamped NIFTY news/sentiment history abhi missing hai. Is change ka purpose optional infrastructure, verified source mapping, raw decoding, acquisition aur verification hai; ye profit/win-rate guarantee ya complete genuine historical backtest result nahi deta.

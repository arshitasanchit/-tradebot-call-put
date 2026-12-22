# Historical Options Dataset: SPY, QQQ, IWM (2008–2025)

End-of-day options chains for three major US equity ETFs, as yearly Parquet files:

| Ticker | Coverage | Rows |
|---|---|---|
| SPY (S&P 500) | 2008–2025 | 24,681,665 |
| QQQ (Nasdaq-100) | 2011–2025 | 15,345,882 |
| IWM (Russell 2000) | 2008–2025 | 13,379,573 |

**53.4 million contract-day rows, ~1.6 GB.** One row per option contract per trading day (4:00 PM ET snapshot). Underlying daily prices included per ticker (`underlying_prices.parquet`).

## Schema

`contract_id, symbol, expiration, strike, type, last, mark, bid, bid_size, ask, ask_size, volume, open_interest, date, implied_volatility, delta, gamma, theta, vega, rho, in_the_money`

Full methodology in [dataset_description.pdf](dataset_description.pdf).

## Usage

```python
import pandas as pd
df = pd.read_parquet("spy/options_2024.parquet")
```

```python
import duckdb
duckdb.sql("SELECT * FROM 'spy/options_*.parquet' WHERE expiration = DATE '2024-06-21'")
```

Files are plain git blobs (no LFS) — `git clone` gets everything.

## Provenance

This is a preservation mirror. The dataset was created and published by
[Philipp D. Dubach](https://philippdubach.com) as `philippdubach/options-dataset-hist`
under the MIT license. The original repository and its file host went offline in 2026.
This copy was recovered on 2026-07-15 from the Git LFS storage of a surviving fork;
every file was verified byte-for-byte against its LFS pointer hash before republication.
`ORIGINAL_README.md` is the author's README, unmodified.

Credit for the dataset belongs to the original author. This mirror exists so the data
stays available for research and education.

## License

MIT — see [LICENSE](LICENSE) (© 2025 Philipp D. Dubach). Underlying market data is
factual information originating from US options exchanges; this dataset is provided
for research and educational use, as-is, with no warranty.

**Takedown:** if you hold rights to this data, or you are the original author and want
this mirror removed or changed, open an issue in this repository and it will be
handled promptly.

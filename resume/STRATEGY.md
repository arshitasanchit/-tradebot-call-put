# Expiry-Day Short Put Strategy

## Core rule

- Instrument: NIFTY expiry-day **short put**.
- Entry time: **11:00 IST**.
- Target strike:

```text
F × (1 - 0.0075)
```

  where `F` is the 11:00 spot/forward price.
- Strike selection: nearest available PE strike to the target.
- Entry premium: selected PE strike ka **11:00 close premium**.
- Baseline payoff at expiry:

```text
payoff = max(strike - settlement, 0)
P&L = (entry premium - payoff) × lot size
```

## Lot sizes used

- 2020–2023: **50**.
- 2024:
  - before `2024-04-26`: **50**
  - `2024-04-26` until `2024-11-20`: **25**
  - from `2024-11-20`: **75**

## Tested variants

- `baseline`: hold till expiry settlement.
- `time_15:00:00`: exit at 15:00 using available premium at/before that time.
- `sl_5.0`: if premium after 11:00 reaches `5 × entry premium`, exit at next available premium; otherwise settlement fallback.

## Data and settlement assumptions

- Option symbols use two-digit year, e.g. `NIFTY02JAN2012150PE` = `02JAN20` + strike `12150` + `PE`.
- Spot filenames use `nifty_spot02_01_2020.csv` format.
- EOD expiry dates can be `02-Jan-2020` or ISO `2024-09-12`; both are handled.
- Some EOD rows have `settle=0`. Current script uses official settlement only when `settle > 1000`; otherwise verified spot close is used.
- Current reproduction uses **zero transaction costs**.

## Result

No universal stop-loss was found across 2020–2024. Position sizing is the cleanest way to reduce rupee drawdown without changing win rate. See `backtest/RESULTS.md` for exact numbers.

# Standalone fixed-51 dominance strategy

Ye existing Bot2 strategy, runner, live broker, candle-confluence tester, ya PR #15 se connect nahi kiya gaya hai. Ye previous fine-sweep mein selected fixed-51 rule ka standalone implementation hai.

## Rule

1. Har closed one-minute candle ka baseline direction `long` hai agar `close >= open`, warna `short`.
2. Baseline trade ka entry agle bar ke open par aur exit usi entry bar ke close par hota hai. Baseline trades direction-wise separately store hote hain.
3. Har signal bar par sirf wahi baseline trades eligible hote hain jo current bar tak close ho chuke hon. Cross-session history carry hoti hai, lekin overnight position nahi hoti.
4. Dono directions mein `lookback` (default 100) closed baseline trades hone par unka win rate nikalta hai. Baseline win rate gross one-bar P&L par based hai; `pnl > 0` win mana jata hai.
5. Jis direction ka win rate zyada ho woh winning party hai. Tie, insufficient history, ya winning direction ka win rate threshold se kam ho to trade nahi hota. Default threshold `51%` hai aur equality allow hoti hai.
6. Signal closed bar `i` par banta hai; entry bar `i+1` ke open par hota hai. Open position ke andar naya trade nahi hota.
7. Optional gross target `₹100` ya `₹150` entry ke baad ke bars ke **closes** par check hota hai. Target hit na ho to session ke last available close par exit hota hai. OHLC high/low intrabar sequence prove nahi karte.
8. Default transaction/borrow cost zero hai. `cost_per_share` optional hai aur har strategy trade ke net P&L se ek baar subtract hota hai; baseline history win rates cost-inclusive nahi hain.

`order_flow_genuine=false` rahta hai. OHLCV se genuine L2, aggressor side, buyer/seller initiation, ya option premium recover nahi hota. P&L ek underlying futures-labelled price proxy hai, option P&L ya verified one-lot result nahi. Cumulative P&L per-trade values ka sum hai, compounded equity nahi.

## Input aur run

Standard CSV columns: `timestamp,open,high,low,close,volume`. Timestamps strictly increasing hone chahiye; naive timestamps UTC maane jate hain. Volume required hai aur missing volume ko dummy value se replace nahi kiya jata.

```bash
cd bot2
PYTHONPATH=. python3 -m tradebot.dominance_strategy \
  --csv /tmp/bars.csv \
  --output /tmp/dominance.json \
  --lookback 100 \
  --threshold-pct 51 \
  --target-rupees 100 \
  --timezone Asia/Kolkata \
  --session-start 09:15 \
  --session-end 15:30
```

`--target-rupees` omit karne par session-end exit use hota hai. `--include-records` har bar ka causal record bhi output mein daalta hai; default output trades aur summary hai.

Python API:

```python
from tradebot.dominance_strategy import (
    DominanceConfig,
    backtest_dominance,
    load_bars_csv,
    sessions_from_bars,
)

bars = load_bars_csv("/tmp/bars.csv")
sessions = sessions_from_bars(bars, "Asia/Kolkata")
result = backtest_dominance(
    sessions,
    DominanceConfig(lookback=100, threshold_pct=51, target_rupees=100),
)
print(result["overall"])
```

`initial_long` aur `initial_short` optional hain sirf tab jab unmein previous closed baseline trades hon. Naye data ke liye normally inko omit karein; strategy apni history khud causal tareeke se build karti hai.

## Verification

Focused tests: 7 passed. Full regression suite: 199 passed, 5 subtests passed.

```bash
python3 -m unittest tests.test_bot2_dominance_strategy -v
python3 -m pytest -q
```

The module was also reconciled against the previous genuine NIFTYBEES fixed-51 run. Both implementations produced exactly 809 trades, 440 wins, 54.388133% win rate, +91.119873 ₹/share net proxy P&L, profit factor 1.259949, and max drawdown 13.510010 ₹/share. Target exits were zero in that ETF sample, so its exits were session-end exits.

## Oldest-history exploratory run

Source: [aeron7/nifty-banknifty-intraday-data](https://github.com/aeron7/nifty-banknifty-intraday-data), `NIFTY_F1` one-minute files. Ye futures-labelled proxy hai, verified contract-level data ya options data nahi.

**License/data warning:** README claims MIT, lekin GitHub API `license: null` report karta hai aur repository mein `LICENSE` file nahi mili. Isliye redistribution permission verify nahi hoti. Raw aeron7 data is repo mein commit nahi kiya gaya. Raw date/time ko IST maana gaya kyunki source mein NSE session times hain; source mein timezone metadata nahi hai. Results exploratory research hain, genuine-data proof, out-of-sample proof, ya live-trading recommendation nahi.

Audit aur cleaning:

- 51 files, 907,235 raw rows; 2008-01-01 through 2017-12-29.
- 7,125 exact duplicate rows remove kiye; 2016 July file mein duplicate block tha.
- 3,271 rows 09:15–15:30 IST session se bahar the; 1,013 rows eight weekend dates par the. Dono explicitly exclude kiye.
- 895,826 clean rows, 2,448 sessions; zero invalid OHLCV rows, zero duplicate clean timestamps, 11 zero-volume rows.
- Kuch 2015–2016 files mein ninth open-interest column tha; strategy ke liye pehle eight OHLCV fields use hue.
- Days with fewer than three bars: zero. No holiday calendar was invented; weekday/session cleaning hi apply hua.

Overall results, zero cost, one futures-labelled unit per trade:

| Exit rule | Trades | Win rate | Net ₹/unit | Avg ₹/unit | Profit factor | Max DD ₹/unit | Target exits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Session end | 2,418 | 49.2142% | -1,263.40 | -0.5225 | 0.9767 | 3,657.50 | 0 |
| ₹100 gross target | 2,597 | 50.1733% | -1,377.95 | -0.5306 | 0.9762 | 3,694.90 | 193 |
| ₹150 gross target | 2,466 | 49.0268% | -1,393.80 | -0.5652 | 0.9750 | 3,742.20 | 49 |

Session-end year-wise results:

| Year | Trades | Win rate | Net ₹/unit | Profit factor |
|---|---:|---:|---:|---:|
| 2008 | 237 | 45.1477% | -877.35 | 0.9040 |
| 2009 | 233 | 45.9227% | -636.70 | 0.8942 |
| 2010 | 246 | 54.4715% | +1,320.35 | 1.3425 |
| 2011 | 245 | 53.8776% | +1,069.75 | 1.2034 |
| 2012 | 244 | 45.4918% | -1,401.25 | 0.7091 |
| 2013 | 244 | 51.2295% | -749.30 | 0.8568 |
| 2014 | 241 | 53.1120% | +1,075.10 | 1.2662 |
| 2015 | 244 | 45.9016% | -1,692.15 | 0.7680 |
| 2016 | 243 | 49.3827% | +578.90 | 1.1188 |
| 2017 | 241 | 47.3029% | +49.25 | 1.0130 |

Independent implementation ne target ₹100 aur ₹150 ke overall metrics ko exact reconcile kiya. NIFTYBEES 2022–2026 par positive result is older NIFTY_F1 sample par repeat nahi hua. Isliye fixed-51 ab bhi universal edge nahi hai: ye regime-dependent exploratory proxy hai aur isko live ya official strategy mein bake nahi karna chahiye. Actual options validation ke liye verified dated premiums, lot sizes, expiry mapping, aur transaction costs abhi bhi chahiye.

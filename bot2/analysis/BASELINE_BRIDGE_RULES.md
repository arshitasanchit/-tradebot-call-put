# Bot 2 — Baseline: Bridge Rules (TE Exit Only)

## Baseline Metrics (2017–2026, CE only)

```
Total Trades:     382
Total Net PnL:    +Rs 1,31,512
Win Rate:         47.9%
Avg Trade:        +Rs 344
Profit Factor:    > 1.0 ✅
```

## Baseline Rules

```
ENTRY:
  - Morning move >= 0.1% (09:16 to 09:20)
  - Direction: UP only (CE)
  - Entry at 09:20
  - No big gap (> 1.5%)

EXIT:
  - TE at 11:30 (PRIMARY)
  - NO tight SL (-20% removed)
  - PT uncapped
  - EOD at 15:25 (last resort)
```

## Year-wise Baseline

| Year | Trades | Net PnL | Win Rate |
|------|--------|---------|----------|
| 2017 | 29 | +Rs 24,077 | 55.2% |
| 2018 | 52 | +Rs 25,848 | 55.8% |
| 2019 | 42 | +Rs 35,090 | 52.4% |
| 2021 | 73 | +Rs 2,897 | 51.7% |
| 2022 | 69 | +Rs 303 | 49.3% |
| 2023 | 37 | -Rs 105 | 45.9% |
| 2024 | 33 | -Rs 11,647 | 18.2% |
| 2025 | 38 | -Rs 8,091 | 28.9% |
| 2026 | 9 | +Rs 63,142 | 77.8% |

## What Was Removed (Prohibited)

| Removed | Trades | Loss Avoided |
|---------|--------|-------------|
| SL trades | 153 | -Rs 3,53,637 |
| EOD trades | 129 | -Rs 16,567 |
| **Total** | **282** | **-Rs 3,70,204** |

## Improvement Areas (Baseline se aage)

### 1. Weak Years (2024, 2025)
- 2024: -Rs 11,647 | 18.2% WR
- 2025: -Rs 8,091 | 28.9% WR
- **Issue:** TE exit bhi kaam nahi kar raha in years mein
- **Possible fix:** Market regime filter (sideways markets mein trade na karo)

### 2. Low Win Rate (47.9%)
- Target: 55-60% WR
- **Possible fix:** Zyada strict entry filters

### 3. 2026 Outlier (+Rs 63,142 from 9 trades)
- Avg trade: +Rs 7,016 (bahut bada!)
- **Issue:** Chhota sample, outlier ho sakta hai
- **Possible fix:** Zyada trades chahiye 2026 ke liye

### 4. Costs Impact
- ~2.5% costs har trade par
- Chhote wins costs se eat ho jate hain
- **Possible fix:** Zyada bade moves par trade karo (> 0.3% morning move)

### 5. No Position Sizing
- Har trade same qty (50)
- **Possible fix:** Risk-based position sizing

## Next Steps

1. Market regime filter add karo (trending vs sideways)
2. Morning move threshold optimize karo (0.1% vs 0.3% vs 0.5%)
3. Exit time optimize karo (11:30 vs 12:00 vs 13:00)
4. 2024/2025 weak years ka reason nikalo
5. Position sizing add karo

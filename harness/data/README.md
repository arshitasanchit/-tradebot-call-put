# harness/data — harness data repo-copies

Yahan do files aate hain jab data fetch hota hai (`harness/setup_data.py --fetch`
inhe khud save karta hai):

- `spy_60d_5m.csv`   — SPY 60-day 5-minute bars, ET timestamps, hours 9-15
- `breadth_5m.json`  — 12 breadth ETFs (XLK XLF XLE XLV XLI XLY XLP XLB XLU XLRE IWM SMH) 5m closes

**DUTY (house rule):** pehle successful fetch ke baad ye dono files
COMMIT karo — tabhi sandbox reset / fresh chat me
`python harness/setup_data.py --from-repo` se GUARANTEED same baseline
milega. In files ke bina baseline reproduce NAHI hota (Alpaca keys
missing theek hai, par in files ke bina numbers shift ho jaate hain).

CURRENT STATUS: **KHALI** — original /tmp data (spy_60d_5m.csv +
breadth_5m.json) sandbox reset me gaya, Alpaca keys abhi available nahi.
Jab tak ye populate nahi hota, resume = fresh fetch + NAYA baseline.

## 10y files (exp156)
- `spy_10y_5m.csv` — SPY 5m 210,622 bars, 2016-12-05..2026-11-25 (Alpaca, canonical-end trim)
- `breadth_10y.json.gz` — 12 ETF breadth closes, 2016-2026 (raw 116MB GitHub 100MB-limit se bada tha — GZIP commit; restore: `gunzip -k breadth_10y.json.gz`)
- `y10_chunk_results.json` — exp156 30-chunk audit per-chunk detail (COMBINED 894t net -155.18 WR 32.1% 13/30 = era-specific verdict)
- `y10_fast120_results.json` — exp157 120-chunk fast re-run (~21d chunks, 6-parallel, ~4.5 min; COMBINED 869t net +803.04 59/120 = verdict same, chunk-sum granularity artifact dekho CHECKPOINT exp157)
- 60d canonical (`spy_60d_5m.csv` + `breadth_5m.json`) UNTOUCHED — baseline +5598.75 wahi hai.

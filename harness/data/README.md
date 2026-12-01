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

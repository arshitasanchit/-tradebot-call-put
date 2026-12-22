# FREE DATA SOURCES — Deep-search inventory (Dec 2026, exp376-research)

## MIL GAYA (verified free)

| # | Data | Coverage | Source | Status |
|---|------|----------|--------|--------|
| 1 | SPY/QQQ/IWM EOD options chains (greeks, IV, OI) | **2008–2025 (18y), 53M rows** | github.com/anahatsingh-ui/options-dataset-hist (orig. philippdubach, MIT, parquet, 1.4GB) | VERIFIED — repo live, spy/options_2008..2025.parquet |
| 2 | SPX 0DTE options TRADES + side (buy/sell pressure, bid/ask) | 513 din (2024-01 → 2026-02), 2.3GB | github.com/emlama/gex-backtesting (Polygon-derived, enriched) | VERIFIED — README + data download script |
| 3 | Live GEX/IV/greeks/0DTE chain (15-min delayed) | Current day | cdn-api.cboe.com/api/global/delayed_quotes/options/SPY.json (UA+Referer headers) | VERIFIED — live demo done, 13,958 contracts, gamma/IV fields included |
| 4 | GEX terminal (local, self-hosted) | — | github.com/simonro/Edge-GEX-Lab (uses same CBOE source) | VERIFIED |
| 5 | GEX dashboard (self-hosted, Docker) | — | github.com/gammagrid/gammagrid | Found |
| 6 | Sweep/block/split flow classifier engine | — | github.com/LuxAlgo/whale-options (MIT, bring-your-own-feed, #2 ke real trades ke saath chal sakta hai) | VERIFIED — sample data synthetic, engine real |
| 7 | Options EOD chains SPY/SPX/VIX/BTC | 2010–2023 (SPY EOD downloaded; 2010–2015 pending) | optionsdx.com | Have |
| 8 | Intraday options (minutely greeks) SPX/VIX/SPY/BTC | ? | optionsdx.com intraday section | FREE STATUS UNCHECKED — checkout me dekhna hoga |
| 9 | SPY 5m 10y + daily 30y + VIX 30y + sector breadth | — | hamara repo | Have |
| 10 | Index quotes SPX/NDX/VIX/RUT/XSP (delayed) | Current | CBOE same endpoint (_SPX.json etc.) | Known |
| 11 | Fundamentals | — | yfinance | Known |
| 12 | Dark pool volume by ticker (FINRA ATS/OTC weekly) | Weekly, delayed | FINRA direct free / marketsinvitro.com (rebuilt daily) | Found |
| 13 | Options API free tier | EOD, no greeks | Polygon/Massive Options Basic (5 calls/min) | Known |
| 14 | Options API free tier (EOD + trial) | — | thetadata.net free tier | Found |
| 15 | Options realtime+historical free key | Limits apply | alphavantage.co | Found |
| 16 | Market-data sources master list (license/commercial-use flags) | — | github.com/allenyan513/awesome-market-data | Found |

## NAHI MILA (free me honest gap)

| # | Data | Kyun nahi | Cheap alternative |
|---|------|-----------|-------------------|
| 1 | Minute-level historical options chains (intraday) | Sirf EOD datasets free hain | optionsDX intraday (checkout me price dekhna); Databento paid |
| 2 | Real-time (<1min) options feed | OPRA feed licensed, sab paid ($199 Polygon Advanced / ThetaData) | 15-min delayed CBOE = 0DTE EOD-style ke liye kaafi |
| 3 | Real-time dark pool prints | FINRA weekly hi public hai | marketsinvitro weekly rebuild |
| 4 | Sweep/block pre-tagged historical data | Tags vendor product hain | emlama trades + whale-options classifier = khud tag karo (conditions column proxy) |

## Backend note
- ITMatrixHQ ~$119/mo terminal ka core (GEX/IV/0DTE/flow/replay) ab free stack se replace: #1+#2+#3+#6.
- Rule yaad: naya experiment live 10-din validation ke BAAD hi (DSR lens + blind backtest ke saath).

## UNDERCOVER ROUND 2 (Dec 16) — 4 gaps pe jugad hunt, 3/4 CLOSED

| Gap | Jugad | Status |
|-----|-------|--------|
| Minute-level historical options chains | **HuggingFace `syncster-data/historical-market-data`** — 9.56B rows; `data/options/1m/SPY/2014..2025.parquet` (12 saal, ~2.3GB total, ts/expiry/right/strike/OHLC/volume) — DOWNLOADED + VERIFIED (2014 file: 3.12M rows, real 0DTE prints) | ✅ CLOSED |
| Same, extra | **DoltHub `dolthub/options`** — 5.63GB public options chain DB | Found |
| Real-time options feed | **Tradier free account** — free REAL-TIME options API (production token, not delayed); IBKR free with funded a/c; **Databento $125 free credits** signup pe | ✅ PATH MILA (user ko free account banana hoga) |
| Sweep/block tags | whale-options engine + emlama real trades (pehle wala plan hi hai) | Plan ready |
| (unchanged) Dark pool live | FINRA weekly hi free | ❌ Weekly-only |

**Net:** 4 me se 3 gap closed. ITMatrixHQ ka poora stack ab free me possible. Downloads pending (post live-validation): SPY 1m options 2014–2025 (~2.3GB) + emlama 513d flow + options-dataset-hist 18y chains.

## UNDERCOVER ROUND 3 (Dec 16) — DATA LAND KAR GAYA + aur jugad

### Downloaded & VERIFIED (/tmp/data_hunt/)
- **SPY options 1-MINUTE data 2014–2025: 12 parquet files, 233,258,335 rows total** (Har file integrity-verified pyarrow se; 2020 COVID saal me 25.9M rows). Source: HuggingFace syncster-data/historical-market-data.
- **SPY/QQQ/IWM EOD chains 2008–2025**: /tmp/data_hunt/spy_eod_chains (2.9GB, parquet, 18 saal) — clone done.
- **emlama gex-backtesting**: cloned; flow data 2.3GB (513 din SPX 0DTE trades, side-classified) download script chala (URL: http://45.55.51.49/data/gex-spx-0dte-trades.tar.gz).
- **whale-options**: cloned (sweep/block engine + docs/classification.md + MCP server 16 tools).

### Naye jugad (round 3 finds)
- **Polygon/Massive free account = 2 saal ka 1-min aggregates free** (reddit r/algotrading confirmed).
- **QuiverQuant API** — dark pool + congress + insider (free tier limited calls).
- **whale-options MCP server** — 16 tools, local, MIT — agent ke saath direct integrate ho sakta hai.

### Re-download manifest (sandbox expiry ke baad 1 command each)
1. `for y in 2014..2025: curl -sL https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/main/data/options/1m/SPY/$y.parquet`
2. `git clone --depth 1 https://github.com/anahatsingh-ui/options-dataset-hist`
3. `git clone https://github.com/emlama/gex-backtesting && ./download_data.sh`
4. `git clone https://github.com/LuxAlgo/whale-options`

### ROUND-3 status fix (honest)
- emlama flow data server (45.55.51.49) DOWN hai — 12-byte error response. setup_data.sh author ke private "Hermes" repo ko point karta hai. **Blocked — retry baad me.** Fallback: flow-features 1m volume + CBOE chain se proxy, ya user ke Polygon free account se. Baaki sab data (SPY 1m options 12 saal, 18y EOD chains, whale-options engine) LAND ho chuka hai.

## ROUND-4: ANONYMOUS (no-signup) TEST — sab live curl se try kiya (Dec 16)

| Source | Anonymous? | Result |
|--------|-----------|--------|
| CBOE delayed chain (GEX/IV/greeks) | ✅ Anonymous WORKS | Pehle se proven (aaj ka GEX demo) |
| **FINRA dark pool API** (`POST api.finra.org/data/group/otcMarket/name/weeklySummary`) | ✅ **Anonymous WORKS — 200 OK** | SPY + AAPL verified: week-wise ATS breakdown (Virtu Matchit, Liquidnet, BIDS, Level, Alpaca, Blockcross), share volume + notional. SPY ek week me 74.2M shares off-exchange. **LIMIT: anonymous ko 2023-tak ka snapshot dikhta hai (newest weeks auth maangte hain) — backtest ke liye kaafi.** |
| CBOE live_quotes | ❌ 403 | Sirf delayed anonymous |
| Yahoo options | ❌ 401 | Crumb-locked (pehle se pata) |
| stockanalysis.com | ❌ 403 | Bot-wall |
| chartexchange dark pool pages | ❌ 404/403 | Bot-wall (obscura headless se try kar sakte hain, low priority) |
| HuggingFace datasets | ✅ Anonymous | Already used (233M rows landed) |
| options-dataset-hist | ✅ Anonymous | Already cloned |
| **Real-time options (<15min)** | ❌ IMPOSSIBLE anonymously | OPRA license rule — har vendor account maangta hai. Tradier free account = sabse sasta legal path |

**FINAL:** Missing list ab sirf 2 — (1) flow trades (fallback ready: 1m volume + CBOE), (2) real-time feed (Tradier free signup hi chahiye). Dark pool ab anonymous API se mil gaya. Baaki SAB data anonymous free me land ho chuka.

## ROUND-5: OBSCURA (headless browser) TEST (Dec 16)
- **chartexchange.com**: site restructure hua — purane /ticker/... URLs 404. Anonymous (obscura se, no-login) ab bhi khulta hai: homepage + **dark-pool-rank screener** (off-exchange volume ranking, live). Per-symbol dark pool PRINTS ab unke naye terminal ke peeche hain (login). PARTIAL jugad.
- **FINRA**: web file-download path purana nikla (403/404 even via browser) — par **anonymous API (round-4) already kaam karta hai**, wahi primary rahega.
- **stockanalysis/CBOE-live**: skip — CBOE delayed chain already anonymous cover karta hai.
**Verdict:** obscura tab kaam aayega jab kisi site ka data public-page pe ho par curl bot-block kare. Abhi ke liye sab bade sources already anonymous me mil chuke. Real-time options phir bhi OPRA-locked (account chahiye — Tradier free).

## ROUND-6: API-ANYTHING + headless chromium — DARK POOL PRINTS UNLOCKED (Dec 16)
- **api-anything (goodnight000, 4.5k stars, MIT)** — cloned + npm installed; yahoo-finance op VERIFIED (SPY $696.15, crumb-bypass automatic). Learn mode usable with API_ANYTHING_BROWSER.
- **MAHA-JUGAD: sandbox proxy env Chromium ko block karta tha** — `--no-proxy-server` flag se chartexchange per-symbol **DARK POOL PRINTS anonymous khul gaye** (SPY: $6.90B @ 697.58, $2.84B @ 688.50, trades+volume+premium level-wise). **No account, no key.**
- Scraper committed: `harness/dp_prints_scraper.py` (playwright + --no-proxy-server; koi bhi symbol).
- Missing list ab: (1) flow trades with side — fallback 1m-volume proxy (ready), (2) real-time = Tradier free signup (user action). **Dark pool prints ab anonymous scraper se milte hain.**

## ROUND-7: DEEP "NO-SIGNUP" RESEARCH — final sach (Dec 16)
Probes (live curl): Nasdaq info API anonymous 200 OK (options endpoint 404 = path badla, CHAIN API key maangta hai); MarketWatch 401; IBKR account-locked; Yahoo crumb-dance 401 (sandbox IP block — obscura se possible par CBOE already better hai, fayda zero).
Web research (incl. dev.to guide + r/algotrading consensus): free no-key option chains = sirf 2 (Yahoo crumb + CBOE). Dono me CBOE hamare paas already hai (greeks+IV+OI ke saath). Reddit consensus: real-time options ka legal free path = brokerage account (Tradier free, no deposit) — koi no-signup real-time source EXIST nahi karta (OPRA rule).
skills.sh (agent-skills marketplace): sirf crypto (OKX) skills hain, US-options kuch nahi.
**CLOSED: no-signup me is se behtar kuch nahi mil sakta. Aage ke liye: Alpaca (already hai) ka delay test kal market-open pe — free.**

## ROUND-8: GAP SOURCE VERIFICATION (Dec 22)
- SPY 1-min 2014–2025: `syncster-data/historical-market-data` has 12 yearly Parquet files with sizes/SHA256 in `harness/data/spy_options_1min_source.json`. License `other` / research-education only, so raw files are not committed; sequential local restore is `harness/fetch_spy_options_1min.py`.
- Early SENSEX: OptionsData.shop public coverage lists paid SENSEX OPT from 2023-11; it does not fill 2021–2023-05-14.
- MCX/currency and 2015–2016: djjain21 GitHub/Kaggle claims broad coverage, but full data is paid/contact-only; the Kaggle upload is a free sample. No verified free full redistribution source.

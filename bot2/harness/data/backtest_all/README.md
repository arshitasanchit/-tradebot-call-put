# Bot2 backtest data hub

Ye folder Bot2 ke backtest data ka single ordered entry point hai. Raw datasets apni existing repo paths par hi rahenge taaki existing backtest scripts ke paths na tootein. Is folder mein duplicate raw data nahi daala gaya; `manifest.json` exact inventory, restore order, research corpora, local-only files aur known gaps rakhta hai.

## Quick start

Repo root se verify-only:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py" --verify-only
```

Full restore bhi sequential hoga—pehle verify-only zaroor karo:

```bash
python3 "bot2/harness/data/backtest_all/restore_all.py"
```

`--output-root /path` aur `--overwrite` bhi supported hain. `restore_all.py` teen packaged datasets restore karta hai: `hf_all_1min_package`, phir `back test bank`, phir `kaggle_futures_1min_package`. Baaki committed datasets repo mein hi available hain; baaki known gaps auto-restore nahi hote.

## A–Z audit summary

Audited branch: `vibe/remove-bot2-day-stop-0a116b`.

- `bot2/harness/data` + `harness/data` mein **24,950 tracked files / 11,042,471,340 bytes** mile. Ye total packages, raw data, experiment results, books aur research transcripts ka hai—sirf raw data ka total nahi.
- HF overlap verify hua: `hf_stocks_1min` ke **321/321** files aur local `hf_index_1min` ke **480/480** manifest records `hf_all_1min_package` mein present hain.
- **Kaggle futures gap local package mein close ho gaya:** `back test bank` ke 4,812 options/spot CSV ke alawa ab `kaggle_futures_1min_package` mein **2,406 futures CSV** hain—**1 part / 18,503,680 bytes**. Verify-only aur temporary restore dono pass hue; zero missing, zero size mismatch.
- Source ZIP ke saare **7,218 entries** verify hue. ZIP aur naya futures package abhi untracked/local hain; commit ya push nahi kiya.
- `yt_transcripts` branch mein **23,343 files** hain, jabki purana `yt_mining` README **1,672** kehta hai. Counts reconcile karne zaroori hain; inhe same denominator na maano.

## Ordered backtest data map

1. `bot2/harness/data/hf_all_1min_package/` — HF index/options/MCX-futures/stocks-options 1-minute Parquet; **3,335 source files, 44 parts**.
2. `bot2/harness/data/back test bank/` — Kaggle options/spot + Dhan rolling; **4,812 CSV + 1,828 gzip, 22 parts**.
3. `bot2/harness/data/kaggle_futures_1min_package/` — missing Kaggle NIFTY + BANKNIFTY futures 1-minute CSV; **2,406 files, 1 part**. Local untracked package; restore ke liye `restore_kaggle_futures.py`.
4. `bot2/harness/data/india_eod_options/` — NIFTY + BANKNIFTY EOD options, **2015–2026; 288 data gzip files**.
5. `bot2/harness/data/india_options_2023/` — BANKNIFTY full-chain 1-minute, **2023; 12 monthly gzip files**.
6. `bot2/harness/data/hf_stocks_1min/` — 11 stocks, **321 Parquet files**. File names 2021–2026 span karti hain; DATA_MAP ka 2022–2026 claim verify karna hoga.
7. `bot2/harness/data/stocks_eod/` — 12 stocks EOD options, **2015–2026; 12 yearly gzip files**.
8. `bot2/harness/data/currency_eod/` — currency options EOD, **2024–2026; 3 yearly gzip files**.
9. `bot2/harness/data/kaggle_stocks_sample/` — stock-option 1-minute sample, **1 CSV**.
10. `harness/data/india_1min/` — NIFTY + BANKNIFTY spot 1-minute, **2015–2026; 40 files**.
11. `bot2/harness/data/exp436_expiry_days/` — derived expiry-day dataset, **454 NIFTY + 478 BANKNIFTY days**.
12. `bot2/harness/data/zenodo_2017_2020/` — Zenodo NIFTY 2017–2020; branch mein **sirf README**, raw data external gap hai.
13. `bot2/harness/data/kaggle_2020_2024/` — branch mein **sirf README**; options/spot `back test bank` se aur futures `kaggle_futures_1min_package` se restore hote hain.
14. `harness/data/spy_60d_5m.csv`, `spy_4y_5m.csv`, `spy_10y_5m.csv` — SPY spot intraday bars.
15. `harness/data/spx_1min_2010_2015/` — SPX 1-minute, **2010-11-15–2015-12-31; volume=0**, SPY proxy chahiye.
16. `harness/data/odx_eod_2010_2015/` — SPY EOD option chains, **2010–2015; 6 archive files**.
17. `harness/data/spy_opt_feats.json.gz`, `spy_optmin_r2.json.gz`, `spy_odx_eod_feats.json.gz`, `odx_sample_20200306.csv.gz`, `spy_prem_curve.json`, `spy_theta_close_curve.json` — SPY options features/samples; raw chain archives ka substitute nahi.
18. `harness/data/nifty_5m_60d_yahoo.csv`, `banknifty_5m_60d_yahoo.csv` — India Yahoo 60-day 5-minute samples.
19. `harness/data/` daily history — NIFTY/BANKNIFTY Yahoo daily, SPX daily/historical, SPY daily files.
20. `harness/data/` volatility files — VIX/VIX3M/VIX6M/VIX9D/VVIX/SKEW aur related features.
21. `harness/data/fred_dxy.csv`, `fred_wti.csv`, `cnn_fng_daily.json`, `fomc/`, `pelosi/` — macro/event data.
22. `harness/data/breadth_5m.json`, `breadth_10y.json.gz` — 12-sector ETF breadth.

Machine-readable exact paths, byte counts aur statuses: `manifest.json`.

## Research corpora — raw market data nahi

- `bot2/harness/data/yt_mining/` — derived YouTube rule-mining artifacts.
- `harness/data/yt_corpus/` — corpus manifest + 4 tar.gz parts; manifest `have=17,006`, `tarred_have=17,078`.
- `harness/data/yt_transcripts/` — **23,343 tracked files**; old README count se reconcile karna hoga.
- `harness/data/yt_missing/` — 1,665 no-caption videos ka runbook; paid Apify/Whisper job nahi chala.
- `harness/data/chat_transcripts/` — chat research archive.
- `harness/data/book_pages/` aur `book*` — book research/page maps; backtest raw input nahi.

Experiment outputs (`exp*`, `era*`, `nature*`, etc.) apni existing paths par hain; unhe raw market data mein duplicate nahi kiya.

## Known gaps aur recovery

Full machine-readable list `manifest.json -> known_gaps` mein hai. Key items:

- **Early SENSEX options 2021–2023-05-14 missing.** Dhan archive check mein first non-empty SENSEX file `2023-05-15` hai; report: `early_index_report.json`.
- **Kaggle futures 1-minute:** 2,406 CSV ab local `kaggle_futures_1min_package` mein packaged aur verified hain. Package abhi untracked hai; deliver hone ke baad `restore_all.py` se restore hoga.
- **Zenodo 2017–2020 raw data** PR2 branch mein nahi hai; only README tracked hai.
- **SPY options 1-min 2014–2025 (~2.1 GB, 12 parquet)** aur **SPY/QQQ/IWM EOD chains 2008–2025 (~2.9 GB)** `BACKUP_MANIFEST.md` ke mutabiq Git mein kabhi nahi the; raw bytes session-temporary the.
- **MCX options/currency 1-minute** HF source mein nahi; currency EOD alag present hai.
- **2015–2016 1-minute options** free source documented nahi; EOD coverage available hai.
- `exp468_manifest.jsonl` aur `exp403_candidates.json` documented missing metadata hain.

## Local-only files — PR2 branch par claim mat karo

Ye files audit ke waqt untracked/local worktree mein the; inhe PR2 branch ka tracked data na samjho:

- Main worktree `bot2/harness/data/hf_index_1min/`: **481 files / 1,626,171,729 bytes**; 480 data records HF package se overlap karte hain.
- Main worktree Kaggle ZIP + `download_manifest.jsonl`: **2 files / 1,179,948,868 bytes**; ZIP listing 7,218 entries verify hui.
- PR2 `kaggle_futures_1min_package/`: **5 files / 20,144,407 bytes** (tar part, manifests aur scripts); 2,406 futures CSV packaged aur verified, but untracked.
- PR2 `hf_all_1min_package/` ke untracked Dhan early tar folder: **3 files / 187,428,864 bytes**; hashes early report mein hain.
- PR2 `hf_backup_options_check/`: **2 NIFTY sample files / 64,037 bytes**, early SENSEX data nahi.

Koi raw file move/delete nahi kiya. Ye hub/package updates local untracked files hain; **commit ya push nahi kiya**.

## Rule

Is hub mein bade raw files duplicate mat karo. Existing paths, manifests aur restore scripts source of truth hain. Naya dataset aaye to `manifest.json` update karo; missing data ko `known_gaps` mein exact count ke saath track karo.

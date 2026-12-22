# Tradebot — EMA9 / VWAP Cross Call/Put Automation

## 🔴 FRESH CHAT / RESET? PEHLE YE (A-to-Z AUTO-SETUP)

**AGENT HO TO `AGENTS.md` padho — standing rules wahan hain (apne-aap
apply hone wali file).**

```
python harness/bootstrap.py
```

Ye EK command apne aap: dependencies install, data restore/check, OFFICIAL
baseline verify (STATE.json se match), pytest, aur **exact resume point**
(last exp, next action, pending items, read-order) print karta hai.

Manually padhna ho to READ ORDER:
1. `harness/STATE.json` — current state + resume point (machine-readable)
2. `RESTORE.md` — kya missing/blocked hai + har cheez ka restore-raasta
3. `JOURNEY.md` — **pichli saari chat ka poora record** (exp1→exp112, har
   round ke numbers, 69%-era context preserved, covered-concepts list)
4. `CHECKPOINT.md` — poori journey + OFFICIAL BAKE BAR (8 steps) +
   **ROUND-CLOSE RULE** (har round ke end me STATE.json + docs update + push)
5. `harness/README.md` — verify/scan gotchas + data setup
6. `config.example.yaml` — har bake/reject ka poora data-curve record

Branch: **master** (default `main` purana hai). Push: full-URL —
`git push https://github.com/arshitasanchit/-tradebot-call-put.git master`

---

Automated options trading bot implementing the strategy from the source video:

- **Indicators:** EMA(9, source: Close) + VWAP (anchor: Session, source: OHLC-4) on the **3-minute** timeframe
- **Entries:**
  - BUY **PUT** when EMA 9 crosses **below** VWAP
  - BUY **CALL** when EMA 9 crosses **above** VWAP
- **Exits:**
  - Exit when a candle breaches the EMA 9 on the 3-minute chart
  - Cut the position at **−27% (configurable 25–30%)** if the cross is a fake-out
- **Risk controls:** per-trade risk budget, daily loss cap, max trades per day

## Project layout

```
tradebot/
  indicators.py    EMA, session-anchored VWAP (OHLC-4), cross detection
  strategy.py      entry signals (call/put) and exit rules
  risk.py          position sizing, daily loss cap, trade limits
  runner.py        bar polling loop, order orchestration
  broker/
    base.py        broker interface
    paper.py       simulated broker (default, no credentials needed)
    alpaca.py      Alpaca US options — paper & live
    kite.py        Zerodha Kite Connect stub (requires subscription)
run.py              entrypoint
config.example.yaml default configuration
```

## Quick start (paper mode)

```bash
pip install -r requirements.txt
python run.py --config config.example.yaml
```

Paper mode requires no API keys and simulates fills using an option-leverage model
(`leverage_proxy`). It is for strategy validation only — simulated premium does not
match real option pricing (no Greeks, no IV, no decay modeling).

## Live / paper broker: Alpaca (US — SPY, QQQ)

1. Create an account at [alpaca.markets](https://alpaca.markets)
2. Generate API keys (paper keys first)
3. Set environment variables:

```bash
export ALPACA_KEY_ID="your_key"
export ALPACA_SECRET_KEY="your_secret"
```

4. In `config.example.yaml` set:

```yaml
market:
  broker: alpaca
  symbol: SPY
  expiry: "YYYY-MM-DD"
alpaca:
  mode: paper
```

Only switch `mode: live` after running in paper mode for weeks and being
satisfied with the results.

## India: Zerodha Kite (NIFTY/BANKNIFTY)

Requires a [Kite Connect](https://developers.kite.trade) app subscription.
The `kite.py` adapter is a documented stub — wire it once you have API access:

```python
from tradebot.broker.kite import KiteBroker

bot = KiteBroker(underlying="NIFTY")
bot.connect(api_key="...", access_token="...")
```

## Smart exit (baked from backtest experiments)

Real-data experiments (60d SPY) showed entry filters barely move win rate,
but exit tuning improves results. `smart_exit: true` (default ON) layers on
top of confluence:

- **take-profit**: book at +9% premium instead of waiting for EMA breach
- **time-stop**: exit a dead trade after 18 bars without +2% gain
- optional **trailing stop** (`smart_trail_arm_pct` / `smart_trail_give_pct`)

Entry trend gates (default ON): ADX(14) >= 20 — only trade when a real
trend exists — and MACD histogram must agree with trade direction.

Anti-profit gate (default ON): an RSI(14) "loss-detector" — when RSI is
above 75 the bot refuses CALL entries (overbought chase) and below 25 it
refuses PUT entries (oversold chase). Loss forensics showed exactly those
entries ran at 25% win rate and negative expectancy.

Profit-zone sizing (default ON):

- `after_loss_mult: 1.5` — winners cluster right after a loss (the trend
  re-asserts), so the next trade after a loss takes 1.5x size.
- `event_day_mult: 1.5` + `strategy.event_days` — news events (FOMC, CPI,
  NFP, PCE) produce the strongest trends; event-day trades netted +155 vs
  +162 for all other days, so they get boosted size, never skipped.
  Update `event_days` monthly from the BLS and Federal Reserve calendars.
- `vol_rising_mult: 2.0` — entries on rising volume (current bar volume
  above previous bar) win at 52% vs 44% and carry most of the profit.
- `vol_dry_mult: 0.5` — dead-volume entries (below 0.7x the 20-bar
  average) win at only 27%; half size there.
- `or_break_mult: 1.5` — entries breaking the first-30-minute opening
  range in the trade direction win at 70%; boosted size.
- `range_middle_mult: 0.5` — entries in the middle of the day's range
  (35-65%) are chop; half size there.
- `chop_mult: 1.25` — counterintuitive but measured: entries during
  trendline-chop (20-bar regression R2 < 0.25) carried most of the profit;
  clean-trendline entries were late. Modest size boost in chop.
- `block_sweep_fades: true` — liquidity sweep fades (bar takes out the
  12-bar high/low then closes back inside) ran at 25% win rate; blocked.
- `bos_mult: 1.5` — Break of Structure entries (close beyond the 12-bar
  extreme, direction-aligned) ran at 61% win rate; boosted size with zero
  extra drawdown.
- `breadth_strong_mult: 1.25` — market breadth from 12 sector ETFs
  (`market.breadth_symbols`): when ≥70% of them move 3-bar with our
  direction, entries ran at 62.5% win rate; boosted size with drawdown
  unchanged. Requires a broker that can fetch bars for other symbols
  (alpaca/dual); paper-only mode ignores it.
- `high_vol_mult: 1.1` — risk-off regime (previous day's range >= 11% of
  open, the VIX-20+ equivalent without needing VIX data): those days ran
  62.5% win rate on 8 trades. Small size boost, drawdown unchanged.
- `round_near_mult: 1.25` — the oldest rule in the book: round numbers
  (`round_number_dist`, $5 grid): entries within 0.5 ATR of a round number
  ran at 66.7% win rate on 9 trades. Boost with drawdown exactly unchanged;
  robust across thresholds 0.35-0.70 ATR (all positive).
- `dead_zone_mult: 1.5` — range volume profile (`volume_at_price_ratio`,
  60-bar swing, 24 buckets): the reverse of the classic volume-profile
  lesson. Entries at dead prices (volume-at-price < 15% of peak, the
  FVG-like low-activity zones) ran at 75% win rate — early entries; entries
  at the busy POC band around 15-30% ran at 33% (a fragile knife-edge band,
  not blocked). Dead-zone entries get 1.5x size.
- `block_call_after: 13.5` — late-day call block from the SEBI/institutional
  desk story ("desk pumps at open, dumps 2 hours later"): new CALL entries
  at/after 13:30 ET are skipped. Calls at 13:30+ ran 0% win rate (n=4) while
  puts at 13:30+ ran 66.7% (+465) — block is call-side only. Verified across
  thresholds 12:30/13:00/13:30/14:00/14:30, all same sign, drawdown
  unchanged/better. Net +1524 -> +1548.
- `consec_loss_mult: 1.5` (with `consec_loss_th: 2`) — Chanakya DAND
  ("punish"): after 2+ consecutive losses the next entry gets one
  measured 1.5x bump (single bump, NOT geometric martingale). 6 boosted
  trades; net +1548 -> +1690 in the production harness (the pre-bake
  experiment showed +1693; -3 is int-truncation order in production
  position_size), drawdown -17.64 -> -17.58 (BETTER), win rate unchanged
  55.3%. Robust across the family: 2x @ 2-losses +303 (dd -18.09
  slightly worse - rejected, 1.5x chosen), 2x/1.5x @ 3-losses also
  positive (dd same) - no knife-edge. The other three Chanakya upays
  (Saam: block wild candles; Daam: hard ADX>=25 gate; Bhed: gap-day
  blocks) all REJECTED - wild candles and gap-down days are where the
  bot's biggest winners live.
- `crook_up_mult: 2.0` — hook-or-crook round (exp66): a "crook" bar
  breaks the previous bar's low but closes green (failed down-move).
  CALL entries within 1 bar of a crook bar get 2x size. 7 boosted
  trades; net +1690 -> +1710 (+20), drawdown EXACTLY unchanged (-17.58);
  multiplier family monotonic (3x also +40 with dd unchanged, no
  knife-edge) - conservative 2x baked. REJECTED from the same round:
  PUT-2x after crook-DOWN (net +4 but dd EXPLODES to -28.49) and
  hook-up boost (bot overlap n=1, no-op). Standalone: hook-up 30m
  drift +0.014% (54% up, n=150), crook-up 60m +0.033% (n=683) -
  weak alone but real at the bot's entry moments.
- Bhagwad Gita round (exp67): Gita's teachings as testable rules, all
  tested against the fully-baked stack. NISHKAMA KARMA (no profit
  target, tp=0): +1703.96 vs +1710.03 - detachment from fruit costs
  almost nothing (-6, dd same) because only 4/38 exits hit TP, but it
  does not improve either - not baked. SAMATVAM (2.48 equanimity, all
  sizing mults flat): +248.84, dd -14.32 - proof that the baked sizing
  mults earn +1461 of the profit (85%); equanimity is expensive here.
  KRODHA (2.62-63 anger chain) challenged bake #16 directly: cooling
  0.5x after 2 losses +1383.50, skipping next entry +1564.48 - BOTH
  lose to the measured 1.5x Dand bump (+1690); on this data the
  Chanakya answer beats the Gita answer after consecutive losses.
  VAIRAGYA (0.75x after a win): net -275 (+1435.39) BUT win rate up to
  57.1% and drawdown much better (-13.04) - fails the net bar, strongest
  observe-list candidate yet. YUKTA moderation (big boosts capped 1.5x):
  +983.96 - the boosts ARE the money; capping them cuts net -726.
  Nothing baked from this round.
- Param Satya / X-ray round (exp68): har entry bar ka "truth score" 0-5
  (close location in range, body direction, volume vs prev bar, close vs
  prev bar) - candle kitni "transparent" hai. FILTER ke roop me kaam
  karta hai: opaque entries (score<=2) skip karne se WR 55.3% -> 61.3%
  (+6 pts), dd unchanged -17.74, 38 -> 31 trades, net +1710 -> +1599
  (opaque trades me kuch winners bhi the, isliye net thoda kam). SIZER
  ke roop me TRAP: high-score (>=3) par 2x size net 1.9x (+3232) par dd
  DOUBLE -34.7 - risk-adjusted (net/dd) baseline se neeche, leverage ka
  illusion. Best balanced (block<=2 + 1.5x boost): WR 61.3%, +2384, dd
  -26 - risk-adjusted still slightly worse than baseline. VERDICT: sirf
  filter baked (min_truth_score=3, bake #18); boost sizing rejected.
- Creator-replication round (exp69): "operator footprint" = top-decile
  (rolling 200-bar) volume + directional body >= 60% of range.
  Standalone market study: after these bars price FADES (60m fwd
  -0.18%/-0.25%, up-rate ~35% both directions; 90m after down-sigs 30.6%
  up) - the creator's playbook repeats as a fade, 15th inversion lesson.
  BUT the bot's entries in the 30-min shadow of a footprint are its BEST
  trades: 5/5 winners, +887 (avg +177) vs clean-zone entries 53.8% WR
  (+712/26) - the fresh-cross engine enters the continuation/pullback
  AFTER the operator move, never chases the bar itself. Boost family
  monotonic: 1.5x -> +1836, 2x -> +2045, 3x -> +2414 with dd IMPROVING
  each step (-17.57/-17.47/-17.34) - boosted trades are all winners so
  they raise equity without deepening drawdown. Baked 2x
  (operator_mult=2.0, bake #19) - conservative, no knife-edge.
  Balance-aware affordability clamp added to position_size (a 2x-boosted
  entry previously got REJECTED whole when cost > balance, losing a +197
  winner; now it fills floor-to-afford), wired through runner.py.
- 10-concepts round (exp70): heat map, time & sales, gamma exposure,
  footprint, delta, VWAP, order flow, AMT, volume profile, market
  profile - EACH tested separately via best-possible OHLCV proxy (real
  order-book/options-chain/tick feed paid hai, honest proxies):
  heatmap_hvn n=2 (no data), fp_stack n=0 (no overlap), tape_fast
  block REJECT (dd -27.84 explode), of_dom3 boost REJECT (+3171 par dd
  -34.95 double, risk-adjusted worse), vp_prevpoc block REJECT
  (winners removed, net -918), mp_trendday block REJECT (net -82, no
  WR gain), vwap_far block: dd -17.47 -> -6.50 par net -876 -
  observe-list risk-reduction option, not dominant. THREE PASS:
  gamma_friday (expiry-day entries 83.3% WR n=6), delta_fade (entry
  AGAINST 6-bar cumulative delta, 71.4% WR n=7 - 16th inversion),
  va_breakout (entry outside prev-day 70% value area, 100% WR n=4).
  TRIPLE STACK 2x each BAKED (bake #20): +2045 -> +3435 (+68%), dd
  -17.47 -> -17.22 BETTER, WR 61.3% unchanged, 13/31 boosted;
  production verify byte-perfect. Caveat: proxies, not real GEX/
  delta/tape - 10-year validation pending.
- Tom Hougaard "School Run" opening-range breakout video (tested 3 ways):
  (1) standalone strategy on SPY 60d (OR = first 30 min, first close outside,
  SL opposite end, TP 5/10/15 pts, one trade/day) ran 42-44% win rate and
  +9 to +37 POINTS total over 60 days (+0.16-0.63 pts/day) - 34 of 59 trades
  exit at EOD with almost nothing; weak here, nothing like the video's
  claims (likely ES/NQ-futures specific or period-specific); (2) bot-entry
  agreement buckets: agreed-beyond-range entries are strong (calls >OR-high
  100% WR n=3, puts <OR-low 80% n=5) but 28 of 38 bot entries are INSIDE the
  range carrying +992 of the +1548 net - blocking them is fatal; (3) gates:
  strict beyond-range gate 90% WR but net collapses +1548 -> +521, right-
  side-of-mid gate -448 with dd -24. The bot's OR logic already sizes
  breakouts 1.5x (baked earlier). Nothing baked.
- Mindset-list round (business/trader/CEO/billionaire/tycoon, holiday,
  crash, market-rich, company profit/loss/loan/bankrupt): psychology
  mindsets are not numeric - skipped honestly. The 4 testable dimensions
  all degenerate or harmful: short/holiday sessions - 1 such day in 60d,
  bot already takes 0 trades there (block variant identical); crash days
  (price <= -1% from prev close) - bot's SINGLE BEST trade (+520) came on
  a crash day, blocking it cuts net +1548 -> +1028 (crash days are where
  the money is, not the danger); market-rich (20-day-high entries) - bot
  NEVER enters at a 20d high (0 blocks, rule inert); big-gap days
  (>=0.3%) - blocking removes 19/38 trades, net +466, WR 40%, dd -23.
  Company-level mindsets (earnings/loans/bankruptcy) need fundamentals
  data we don't have for an index. Nothing baked.
- Large-cap -> mid/small-cap rotation video (crypto BTC->ETH->XRP story,
  tested with SPY/IWM + 12 sector ETFs): day-level lead-lag INVERTED -
  when IWM (small caps) is near its 20d high, next-day SPY averaged
  -0.421% (n=13); when IWM lags far below its high, next-day SPY averaged
  +0.087% (n=13) - the opposite of the catch-up story on this period.
  Bot entries cluster when IWM is far below its high (29/38 trades, calls
  there 81.8% WR) - the bot already trades the lagging-rotation side.
  Boost variants: calls-2x-when-IWM@high is an artifact (PaperBroker
  balance cap silently rejects the 122-contract buy, deleting the trade);
  puts-2x-when-IWM-far +2095 but drawdown explodes -17.64 -> -35.28
  (just doubling exposure on 18 trades); block-puts-when-IWM@high n=1.
  Also noted: PaperBroker buy_option silently rejects orders when cost
  exceeds balance (filled=False, no error) - boost studies must check
  fill, production real brokers do this properly. Nothing baked.
- Equal Highs/Lows (EQH/EQL) liquidity sweep-fade video: detector
  (two equal highs/lows in 40-bar base zone, wick sweep within 6 bars,
  close back inside) fires 275/308 times on 4661 bars, but bot entries
  coincide with it only n=1-2 per bucket (EQH-call 1, EQH-put 2, EQL-call
  2, EQL-put 1) - the EMA9xVWAP engine simply never enters at these
  reversal moments. Blocks: call-at-EQH +4.3 (n=1, noise), put-at-EQL
  removes the +368 winner (reject). Boosts: puts-2x-at-EQH-sweep +74
  with dd -17.51 (slightly better) and calls-2x-at-EQL-sweep +37 - real
  direction but n=2, too small to bake. Observe-list with the trap
  second-breakout bucket, pending Alpaca 10-year validation. Nothing
  baked.
- Shakuni trap / SMC model (composite: 20-bar extreme swept by wick,
  close back inside, confirmed by reversal extension within 2 bars): 325
  events on 4661 bars. Standalone forward returns: bull_traps (fake
  breakouts) genuinely reverse - 4h favored return +0.125% at 59.4% win
  (n=138); bear_traps (fake breakdowns) weak (+0.03%, ~50%). Bot
  overlap tiny: only 9/38 entries near traps. Block calls-after-bull-trap
  +15.4 (n=1 noise); block puts-after-bear-trap -9.8 (reject);
  boost CALLS-after-bear-trap +9.4 (n=1). Boost PUTS-2x-after-bull-trap
  +441 with dd -17.51 (BETTER) on 4 boosted trades - direction matches
  the video's fade-the-fake-breakout and drawdown improves, but n=4 is
  below our bake bar (same bar as double-top-broken calls). Observe-list
  for Alpaca 10-year validation. Nothing baked.
- Chakravyuh strategy (layered formation; Abhimanyu = entry without exit
  plan): counted stacked opposing swing layers within 2 ATR of entry.
  Video's fear INVERTED on our data: 1-layer-ahead calls were the best
  bucket (85.7% WR, +737 on 7 trades) and the biggest put (+368, n=2) sat
  3+ layers deep inside the formation - the "impossible escape" trades
  paid. Blocking 2+/3+ layers cuts net -468/-364 (removes those winners).
  "Krishna" 0-layer clean-path boost 2x passed at span 2.5-3.0 ATR
  (+1735, dd unchanged) but at span 1.5 ATR drawdown EXPLODES to -35.29
  (a doubled loser enters the set) - knife-edge on the span parameter,
  same reason as DIA-confirm and dispersion-block rejections. Nothing
  baked.
- Lakshagraha fire-exit (pre-planned emergency escape exits: Pandav
  tunnel out of the burning house): velocity fire-exit (adverse move >=
  0.5/1.0/1.5 ATR within 2-3 bars -> exit immediately instead of waiting
  for the time-stop) and breadth fire-exit (sector breadth neg_frac >=
  0.8/0.9 while holding -> exit). ALL variants rejected: vel 0.5 ATR
  +504.82, vel 1.0 ATR +734.22, vel 1.0/3 bars +1423.51 with dd -26.44;
  breadth neg>=0.9 +1063.20 dd -27.19, neg>=0.8 WR 57.9% (up from 55.3%)
  but dd EXPLODES to -36.42; combo +728.75 dd -28.87. Only vel 1.5 ATR
  'passed' at +1548.69 but that is 1 fire in 38 trades (+0.73 net) =
  pure noise, non-binding. Confirms the secure-algo (exp53) finding:
  emergency/protection exits fire after the damage is done and cut net -
  protection lives in entry filters, not exit stops. Nothing baked.
- Girgit smart-switch (flip the bet when the indicator combo flips
  direction mid-trade): tested exit-on-opposite-signal and
  exit-and-reverse variants. Result: the combo NEVER flips mid-trade -
  0 opposite signals in 316 held bars across 38 trades, because our
  engine signals on a fresh EMA9xVWAP cross (a one-bar event), not a
  standing bullish/bearish state; a fresh opposite cross never happened
  inside an 18-bar hold. Loosening to the raw regime flip (EMA9 vs VWAP
  relation reversing while holding) fired only 3 times - all at the
  09:30 open bar on puts held OVERNIGHT (session VWAP resets, EMA9 is
  window-scale), all with positive premium (+117.48, +21.55, +22.22):
  net +1593.06 vs +1547.96 (+45), dd -17.57 vs -17.64. That is an
  overnight-hold/session-reset artifact of the PaperBroker premium sim,
  not a real intraday direction flip, and n=3 - observe-list, nothing
  baked. Side discovery: the bot CAN hold a position overnight (the
  18-bar time stop spans sessions); a day-end-flat exit rule is the
  natural follow-up experiment.
- "Ek ek run" strategy (300 balls, 300 runs: many small booked profits,
  no big swings): lowered take-profit TP 6/5/4/3% and time-stop 12/10/8
  bars - ALL variants produced byte-identical results to baseline
  (+1547.96, 55.3%, dd -17.64, same 32 ema_breach / 4 take_profit / 2
  time_stop exits). Reason: the PaperBroker premium proxy moves in
  ~8%-per-1%-SPY-move steps, so a 3-9% TP all bind on the same bar
  (premium jumps past +9% in one bar). Small-TP grinding is UNTESTABLE
  on the current sim - it needs finer premium resolution (1-min bars or
  a tick-level premium model) to distinguish TP3 from TP9. Not a
  failure of the idea - a limitation of the instrument. Day-end flat
  exit (the exp62 follow-up) REJECTED: forces open trades closed at
  15:50, cuts net -100.64 (+1447.32) and dd slightly worse (-17.77) -
  the overnight-held positions were net contributors in the sim.
  Note: the bot ALREADY trades the ek-ek-run spirit on the loss side:
  32/38 exits are fast small cuts (avg loss -5.28) while winners run to
  avg +77.99 - the profile is already cut-loss-fast / let-winners-run.
- Ghar ka bhedi / insider-footprint round (effort-vs-result, Wyckoff):
  absorption bars (vol >= 2x avg, tiny body, n=132) drift mildly up
  (+0.018%/30m) - weak signal alone; blocking bot entries within 3/6
  bars of absorption cuts net -77/-447 and 6-bar version explodes dd
  to -24.11 (those rare entries were winners) - reject. The REAL
  secret found: IGNITION bars (vol >= 2.5x, big body, n=30 up / 48
  down) are followed by FADES, not continuation - after big green
  high-volume bars the market falls (fwd 60m mean -0.161%, only 30%
  up); chasing the boom is the crowd-trap, INVERTED like 13+ earlier
  video lessons. But the bot NEVER enters on/after ignition bars (0/38
  overlap) - the fresh-cross entry engine already refuses to chase -
  so no block/boost is even applicable. Nothing baked; bot is already
  standing on the right side of the mole's secret.

Measured on 60d real SPY data: net PnL +89 -> +1710 (TP 9%, time-stop 18
bars, skip first bar, ADX confidence sizing: half size below ADX 25,
double above 30, RSI anti-profit gate, 1.5x size after loss, 1.5x size on
news-event days, 2x on rising volume, 0.5x on dry volume, 1.5x on opening-
range breakouts, 0.5x mid-range, 1.25x in trendline chop, 1.5x on BOS,
1.25x on strong sector breadth, 1.5x on dead price zones, 1.1x after
high-vol sessions, 1.25x near round numbers, late-day call block,
sweep-fade block, 1.5x after 2+ consecutive losses, 2x calls after
failed-down-move crook bars), max drawdown -40 -> -17.6, win rate
33% -> 55%.
The edge is the win/loss ratio plus trend filtering, not win rate. No
indicator combo reaches 80% win rate; anyone claiming that is selling
something.

### Rejected after testing (era-completion round)
- Dow Theory two-average confirmation (DIA vs SPY, 1880s original rule):
  first pass looked good (+26 net, drawdown unchanged), but re-verification
  with production code showed the result is a knife-edge on the lookback
  (4-bar +1407, 6-bar +1537, 7-bar +1444, 8-bar +1542 vs +1524 baseline).
  Rejected, same reason as the sector-dispersion block. On observe-list
  pending validation with real 3-minute DIA data (Alpaca).
- Stochastic %K: inverted on our data (K>80 ran 70% win rate, K<20 36.8%).
- Bollinger %B: inverted (%B>1 ran 61.5% win rate, %B<0 42.1%).
- Volatility targeting (high ATR% boost): drawdown worsened (-18.45).
- DIA-momentum size boost: drawdown exploded (-32.7).
- Pre-market routine video (Indian market, tested via US equivalents):
  Nasdaq-prev-day alignment (QQQ): require cuts net +1524 -> +810, dd
  -26.3 - the bot's best trades come AFTER QQQ-red days (31 trades,
  51.6% WR, +1352), inverted vs the video; Dow alignment (DIA): require
  +1306, dd -22.3 - directionally right (57.1% after green days) but
  net/dd worse; India-VIX-15 threshold (real VIX): blocking VIX<15 days
  removes 1 trade (+2) - calm days already produce no entries; VIX>=15
  boost 1.5x: +1986 but dd -39.2 explode. Advances/declines already
  baked (breadth_strong_mult 1.25). Singapore Nifty: no free overnight
  futures data. Nothing baked.
- Support/Resistance 3-method video: (1) breakout->retest->rejection
  entries ran 50.0% (calls) / 42.9% (puts) - no edge; (2) rejection
  reversal at resistance - n=2, too small; (3) trap second-breakout
  calls (the video's "most powerful") ran 58.3% WR / +731 on 12 trades
  but boosting them explodes drawdown in every variant (1.5x: -26.3,
  2x: -31.3, 3x: -46.2 vs -17.65 baseline) - net gain is real but
  concentrated risk. Observe-list. Nothing baked.
- Dumb Money Concepts (DMC) video strategy, all 4 core concepts + early
  exit rule tested separately: (1) untested HTF daily-body levels - only
  1 bot entry ever near one (entries never land at these levels);
  (2) regained zones - n=2, too small; (3) failed-break wicks at prior-day
  high/low - 0 bot entries; (4) HTF daily alignment - degenerate: the bot
  already takes ZERO trades after red days (34 red-prev days, 0 trades),
  and its 25 puts after green days ran 44% WR / +619 - blocking them
  removes +619; (5) fail-to-extend early exit (6-10 bars, <0-3% gain) -
  every variant loses money (best: net -4.5, worst: -280 with dd -22).
  Nothing baked.
- Double top / double bottom (classic chart patterns, swing pivots k=3,
  120-bar lookback): ZERO bot entries occur at a double-tested swing level
  (calls at double-bottom, puts at double-top) — the EMA9+VWAP entries just
  never land in those zones. Direction-split also exposed the mixed-bucket
  trap: the naive 75% win-rate bucket was call breakout trades, not pattern
  trades. double-top-broken calls ran 100% WR but n=4 — too small to bake.
  Calls entering far from the swing low ran 62.5% WR vs 38.9% near it, but
  boosting them exploded drawdown (-18 -> -26/32). Nothing baked.
- Secure-algo / capital-protection layer (21 variants): premium stop-loss
  10-35% (all identical to baseline - no trade's premium ever drops 10%
  below entry before another exit fires), trailing stops (arm4-8/give2-5 -
  only arm5/give2 binds and it CUTS net +1524 -> +1175 by exiting winners
  early), daily loss cap 1-5% (identical - worst day never loses $100),
  equity drawdown circuit breaker 0.15-5% (identical or worse; a binding
  0.15% breaker is sticky - it never resets and blocks 34 of 42 trades,
  net collapses to +226). The existing protection (TP9, time-stop 18 bars,
  daily cap 5%, max 10 trades/day) plus entry filters already contains
  risk: dollar drawdown is ~$18 on $10k capital and the hard stop never
  binds. Protection comes from not entering bad setups, not from exit
  stops. Nothing baked.
- Volume x Delta x TPO stack video (exp71): "volume hai kahan, delta hai
  kaun, TPO hai kitni der" - teeno sawaal ALAG ALAG test hue, leg
  volume profile (78 bars, 0.25-price bins) par: lvn_thin (entry at a
  low-volume node, n=19, 57.9% WR, avg +35 vs +84) boost REJECT -
  dd -34.45 (2.3x worse, risk-adjusted fatal); delta_wall (high delta
  at entry price) block REJECT - n=6, 50% WR par avg +6.3 vs +135.9,
  block karne se net -72 (yeh "wall" trades actually winners hain -
  17th inversion); tpo_single (entry-price bin me <=2-bar time
  coverage = single prints / fast-rejection zone) PASS - n=6, 66.7%
  WR, avg +222 vs +84. Boost family monotonic 1.5x/2x/3x ->
  +3532.78/+3616.18/+3634.01 with dd EXACTLY -17.22 in sab me (no
  knife-edge) - conservative 2x BAKED (bake #21, tpo_single_mult=2.0):
  +3435 -> +3616, WR 61.3% unchanged, dd unchanged -17.22, 6/31
  boosted; production verify byte-perfect. Full any-2+ stack boost
  bhi reject (dd -19.83). Naya official baseline: +3616 / 61.3% /
  dd -17.22 / 31 trades / 21 bakes.
- Vardan round (exp72) - "chart se hi vardan manglo": koi external
  video/concept nahi, raw OHLCV se hi 22 features har entry par mine
  kiye (body/wick shape, vol ratio, day position, session-VWAP
  distance, momentum, streak, open gap, time-of-day...) aur win/loss
  separation scan (31 trades 19W/12L, buckets n>=5). Strongest signal
  vwap_dist nikla - losses session VWAP se FAR BELOW cluster (bucket
  vwap_dist < -1.67 ATR: n=4, 0% WR; win-mean +0.14 vs loss-mean
  -0.97 ATR). Par harness ne ulta bola - block family SAB
  net-negative: -1.5 -> +3255.87/dd -15.94, -1.7 -> +3557.18,
  -2.0 -> +3569.94, -2.2 -> +3605.51 vs baseline +3616.18 (zone ke
  chhote losses ke beech bada winner hai; WR follow karna paise khota
  - 18th inversion). Profit-zone boost (vwap_dist>=0, jahan wins
  cluster) har mult par dd bigaadta hai: 1.25x +3765.68/dd -17.33
  (marginal fail, 0.11 worse), 1.5x +3911.36/-20.98, 2x
  +4215.79/-28.47, 3x +4776.51/-41.27 - leverage illusion (exp68
  jaisa); tighter thresholds (>=0.5/1.0/1.5 @2x) bhi dd -28.4.
  Gap-up-open block catastrophic (+2215.39, net -1400) - bot ke
  sabse bade winners gap-up open days par hain (crash-day finding ka
  mirror). NOTHING BAKED - chart ka vardan ye nikla ki bake #21
  stack is 60d dataset ka available edge extract kar chuka hai;
  2 observe-list candidates 10-year validation ke liye.
- Noise-remover round (exp73) - "kaan ki maal nikalo, asli cheez
  dekho": entry engine ke aas-paas ka noise alag-alag measure kiya -
  whipsaw cross count (last 12/24 bars me EMA9-VWAP crosses), signal
  strength (EMA9-VWAP separation, direction-aligned, ATR units),
  spike bars, cross age. Distractor maal: n_cross12/n_cross24 aur
  spike_atr me win/loss separation ZERO (whipsaw count noise NAHI
  hai). Asli maal: sep_align_atr - tight (fresh) entries vs extended:
  sep <= 0.092 ATR -> n=15, 86.7% WR, avg +189.94; sep >= 0.094 ->
  n=16, 37.5% WR, avg +47.94; smooth monotonic gradient (0.015 ->
  100%, 0.071 -> 90%, 0.094 -> 37.5%) - knife-edge nahi. Block side
  reject (net -1250, extended entries bhi paise kamate hai) par
  risk-reduction profile observe-list (WR 81.2%, dd -7.13). BOOST
  side PASS: tight-cross (sep <= 0.092) 1.5x BAKED (bake #22):
  +3616.18 -> +3963.93, WR 61.3% unchanged, dd EXACTLY -17.22;
  engine-side family 1.25x/1.5x/2x/3x -> +3871.76/+3963.93/+4061.28/
  +4232.40 - 2x dd 0.01 worse (bar fail), 3x dd -19.88, isliye
  conservative 1.5x (harness-side numbers +3882/+3977/+4079/+4272
  dd -17.20 the, engine SMA-seed EMA se boundary trade flip -
  official numbers engine-side). Naya official baseline: +3964 /
  61.3% / dd -17.22 / 31 trades / 22 bakes.
- Festival-rush round (exp74) - mandi/machi market ka dhakka-mukki
  crowd effect, 4 rush concepts alag-alag: crowd density (last-5-bar
  volume vs 20-bar avg), escalation streak (consecutive rising
  volume bars), rush climax (entry bar = 30-bar volume max), day
  pace (aaj ka volume typical din ke schedule se kitna aage).
  Distractors: escal/climax n chhota, day_pace zero separation.
  ASLI SIGNAL crowd density (rush5): heavy rush (>= 1.386 = density
  39% above normal) entries 100% WR (n=5, avg +255.74) vs baaki
  53.8%; empty mandi (<= 0.62) 20% WR (n=5, avg +11) - gradient
  consistent (0.72 -> 70.8%, 1.39/1.93 -> 100%), knife-edge nahi.
  BLOCK empty-mandi REJECT (net -229/-485 - 20th WR-vs-money case:
  kam-WR trades bhi net positive); boost PASS - crowd-rush 2x BAKED
  (bake #23, crowd_rush_th 1.386 + crowd_rush_mult 2.0):
  +3963.93 -> +4114.56, WR 61.3% unchanged, dd -17.22 -> -17.20
  BETTER, 4/31 boosted; engine-side family 1.5x/2x/3x ->
  +4053.82/+4114.56/+4175.03 sab me dd -17.20; thresholds @1.184/
  @1.6 identical (no knife-edge). Naya official baseline: +4115 /
  61.3% / dd -17.20 / 31 trades / 23 bakes.
- IPO round (exp75): asli IPO calendar/lockup data is dataset ke liye
  available nahi (dates future-mapped, koi free feed match nahi karta;
  IPO effect single-stock hota hai, bot index entries leta hai) -
  isliye testable proxies scan kiye: month-start inflow (n=3, honest
  reject - n too small), big gap-up "IPO-pop" days (extreme bucket 40%
  WR par avg +9.87, block net -49 - reject, exp72 consistent), aur
  scan ne ek ASLI candidate diya: big gap-DOWN days (supply
  absorption). Gap-down boost PASS - BAKE #24 (gap_dn_boost_th
  -4.567 ATR + gap_dn_mult 2.0): engine-side full-stack +4114.56 ->
  +4647.45, WR 61.3% unchanged, dd EXACTLY -17.20, 7/31 boosted;
  threshold family -5.845/-4.567/-3.195 @2x -> +4644.51/+4647.45/
  +4652.27 monotonic with dd same har step (no knife-edge), 1.5x
  +4375.23; exp65 se known tha ki gap-down-day entries bot ke sabse
  bade winners hai (+854) - ab sizing me confirm. Naya official
  baseline: +4647 / 61.3% / dd -17.20 / 31 trades / 24 bakes.
  NOTE: real IPO-calendar/lockup study paid data + single-stock
  trading ke saath hi possible - pending list me.
- Gas+matchstick round (exp76): compression (gas accumulate) + chhota
  ignition (matchstick) = boom effect. 5 features scan kiye: 12-bar
  box height ATR me (gas), last-10 vs prior-30 volume ratio
  (ignition), trigger bar range (matchstick), box-edge ignition close,
  triple gas_leak combo. Triple combo (tight box + dry vol + small
  match) N=0 - hypothesis inverted: volume DRY hone se boom nahi,
  ignition VOLUME SURGE se boom milta hai. Do asli signal mile:
  tight box smooth gradient (box_h <= 3.434: n=16 WR 87.5% avg
  +215.82 vs loose 33.3% avg +34.05, thresholds 2.57-3.56 sab 77-87%
  - no knife-edge) aur ignition surge (vol ratio >= 1.235: n=8 WR
  100% avg +379, >= 1.001: 90%). Dono same time (gas + matchstick
  dono) harness-side n=6 sab wins avg +452. Block side REJECT
  (loose-box 15 trades net +510.82 positive money, 21st WR-vs-money
  case). Boost PASS - BAKE #25 (gas_box_th 3.434 + ignite_vol_th
  1.235 + gas_ignite_mult 2.0): engine-side full-stack +4647.45 ->
  +4736.85, WR 61.3% unchanged, dd EXACTLY -17.20, 4/31 boosted;
  family 1.5x/2x/3x -> +4720.06/+4736.85/+4763.91 sab me dd -17.20;
  threshold neighbors box 3.063/3.562 @2x identical +4736.85, ign
  1.001 same, 1.641 +4647.45 (no regression kahin bhi). Wiring:
  SmartExitConfig gas_box_th + ignite_vol_th, strategy gas_ignite
  flag, AdaptiveRiskManager gas_ignite_mult, run.py +
  config.example.yaml plumbing, 2 tests added (74 pass); README +
  CHECKPOINT updated (official baseline now +4737 / 61.3% / -17.20,
  25 bakes)
- Silent-guard round (exp77, "kutta chor ko dekh ke na bhoonke =
  kutta chor ka dost"): threat bar (entry direction ke against bada
  body, pichle 3 bars) ka guard-response scan kiya - volume bark,
  RSI displacement, silent flag. Metaphor ne data me haan maari:
  clean-tape entries (koi threat nahi, n=17) avg +219.26 vs threat
  ke baad entries (n=14) avg +72.10; aur threat CHUP ho (kam volume
  bark <= 0.95, n=11) to avg sirf +33.12 vs bhoonka threat (n=4)
  +160.58 - chupachaap accepted threat hi sabse kharab. Par koi
  action bake bar pass nahi kar paya: silent-threat block positive
  money kaata hai (net +364), loud-threat/RSI-silent buckets n=3
  (too small), clean-tape boost engine-side net badhata hai (+4851
  @1.1x se +5353 @2x tak) par dd -17.20 -> -18.77/-21.37/-25.55/
  -34.41 blast - dd bar har multiplier par FAIL, wiring revert.
  Official baseline unchanged: +4737 / 61.3% / -17.20 / 25 bakes
- Curtain/shadow round (exp78, "hathi ke dant khane ke aur,
  dikhane ke aur - parde ke piche shadow see-through"): entry-bar
  anatomy ka 7-feature scan (close position, direction-aligned
  honest/anti close, body fraction, adverse wick, 10-bar extreme,
  RSI confirmation, shadow flag). Curtain ka raaz INVERTED nikla:
  shadow-heavy candles (chhota body, bada wick - parde ke piche ka
  asli elephant) par entries 75% WR avg +210.28 (n=16, smooth
  plateau 0.65-0.71, no knife-edge) jabki full-body conviction
  candles (dikhane ke dant - crowd ke liye display) 46.7% WR avg
  +91.50, extreme pe 37-44% WR avg +35-45. RSI confirmation bhi
  inverted: RSI quiet (le) 90% WR par avg +97, RSI confirmed (ge)
  47.6% WR par monsters (+1224/+1039) usi side. Par koi action
  bake bar pass nahi kar paya: shadow boost engine-side +4827 @1.5x
  se +4914 @2x tak net badhata hai par dd -21.13/-29.05/-29.28/
  -34.41 (bar -17.20) - har multiplier pe FAIL; full-body block
  positive money kaata hai (net +307); RSI-ge block catastrophic.
  Wiring revert. Official baseline unchanged: +4737 / 61.3% /
  -17.20 / 25 bakes
- Greedy-day round (exp80, "crazy day" video - fat profit protect karo, revenge mat karo):
  3 concepts. Early booking (gain >= 6%/7% ya 6% + 0.5 ATR reversal bar) monsters ko early
  kaat deta hai (net +3452/+4104/+3921 vs +4737) - REJECT. Anti-revenge cooldown (big-win
  ke baad 0.5x): win>=300 kabhi trigger nahi, win>=150 par 2 trades net +4.21 = noise -
  bake nahi. Violent-reversal-day 0.5x guard (day swing >= 3 ATR): 24/31 trades, net
  +3143 par dd -8.55 - paisa aadha, dd aadha; risk-reduction observe profile, bake bar
  fail. Koi bake nahi, baseline unchanged +4737/61.3%/-17.20/25 bakes.
- FVG-differentiation round (exp79): FVG ke teen types video ke
  rules se classify kiye (third candle bar2 ki wick ke andar close
  = pullback expected, wick se upar = breakaway, body ke andar =
  IFVG) direction-FVG lookback-10 par. Data video se INVERTED:
  breakaway FVG entries ("buyers strong, no pullback" claim) WR
  sirf 42.9% (n=7); IFVG/body-close type money-heavy (net +2817.58,
  59% of total) par WR flat 63.6% aur monsters (+1224/+1039) usi
  bucket me; small-gap gradient real tha (size <= 0.243 ATR: n=7
  WR 71.4% avg +356.20, smooth decay) par engine-side boost dd bar
  fail — 1.5x +4721.14/dd -21.13, 2x +4702.48/dd -28.17, @0.354
  +5211.44/dd -34.41 (bar -17.20). Lagataar TISRI baar: WR-driven
  boost dd phodta hai. Wiring revert. Official baseline unchanged:
  +4737 / 61.3% / -17.20 / 25 bakes

## Backtesting — test the strategy on past data first

Before paper or live trading, replay historical bars through the exact same
strategy/risk code used in production:

```bash
# from a CSV (timestamp,open,high,low,close,volume)
python3 backtest.py --csv my_data.csv --balance 10000

# fetch 30 days of 3-minute bars from Alpaca (needs ALPACA_KEY_ID / ALPACA_SECRET_KEY)
export ALPACA_KEY_ID=...
export ALPACA_SECRET_KEY=...
python3 backtest.py --symbol SPY --days 30
```

For Bot 2 India backtests, data restore steps, exact commands, and known gaps, see [BACKTEST.md](BACKTEST.md).

The report shows total trades, win rate, total PnL, final balance, max
drawdown and the worst losing streak. Backtesting is instant and free — run
it before committing weeks to paper trading. Remember: past results never
guarantee future performance.

## Important risks — read before running

- This strategy was described in a social-media video. Past or claimed returns
  (the "$255K October" claim) are not evidence of future performance and cannot
  be verified.
- EMA/VWAP crosses on a 3-minute chart produce **many fake-outs**. The 25–30%
  stop on option premium means most losing trades lose that full amount; the
  edge, if any, comes entirely from the rare trend that follows a genuine cross.
- Options can go to zero. Never risk capital you cannot afford to lose.
- The bot defaults to **paper trading**. Moving to `live` is entirely your
  decision and your risk.
- Nothing here is financial advice.

## Configuration reference

| Key | Meaning |
| --- | --- |
| `strategy.ema_length` | EMA period (video uses 9) |
| `strategy.stop_loss_pct` | fake-out stop on premium (25–30 range) |
| `strategy.exit_on_ema_breach` | exit when close crosses back over EMA9 |
| `risk.risk_per_trade_pct` | % of capital risked per trade |
| `risk.daily_loss_cap_pct` | halt trading for the day after this loss |
| `risk.max_trades_per_day` | hard daily trade limit |
| `market.broker` | `paper`, `alpaca`, or `kite` |

## Tests

```bash
python -m pytest tests/ -q
```

## 24/7 hands-free deployment

The bot auto-trades on its own: it polls for new 3-minute bars, enters on
EMA9/VWAP crosses, exits on EMA-breach or the fake-out stop, halts itself on
the daily loss cap, and resets its daily limits at UTC midnight. Its position
and daily P&L survive restarts via `state.json`. Market closed? It idles and
resumes automatically — no manual action needed.

Run it on any always-on machine (a $5 VPS is enough).

### Option A — Docker (recommended)

```bash
docker build -t tradebot .
docker run -d --name tradebot --restart always \
  -v $(pwd)/config.yaml:/app/config.yaml \
  -v $(pwd)/state:/app/data \
  --env ALPACA_KEY_ID=your_key \
  --env ALPACA_SECRET_KEY=your_secret \
  tradebot
```

`--restart always` brings it back after crashes and server reboots.

### Option B — systemd (Linux VPS)

```bash
sudo cp -r tradebot-call-put /opt/tradebot
sudo cp deploy/tradebot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now tradebot      # starts now + on every boot
journalctl -u tradebot -f                 # watch live logs
```

Make sure your real API keys are in `/etc/systemd/system/tradebot.service`
or better, in a protected env file.

### What "24/7" really means

- **US options (SPY/QQQ):** trades only during US market hours (9:30–16:00 ET).
  Options simply cannot trade 24/7 — the bot idles outside hours and resumes
  automatically.
- **India (NIFTY):** 9:15–15:30 IST on Zerodha.
- If you want true 24/7 trading, that means crypto options (e.g., Deribit BTC/ETH)
  — a new adapter can be added to `tradebot/broker/`.

## Paper + real money side-by-side (dual mode)

Set `market.broker: dual` and the bot runs both at once on every signal:

- **primary** = Alpaca (`alpaca.mode`: `paper` first, `live` later) — real orders
- **paper mirror** = simulated fill of the exact same trade, for comparison

```yaml
market:
  broker: dual
  symbol: SPY
  expiry: "YYYY-MM-DD"
alpaca:
  mode: paper
```

Dual mode with `alpaca.mode: paper` is also fully simulated — start there.
Every entry/exit is logged with `MIRROR` lines so you can compare real vs
simulated fills over time.

### Switching on real money — safety gate

Real-money mode (`alpaca.mode: live`) is blocked by default. The bot refuses
to start until you explicitly opt in:

```bash
export TRADEBOT_CONFIRM_LIVE=yes
```

Plus a strict daily guard: `risk.daily_loss_cap_pct` (default 5%) halts all
trading for the rest of the day once hit.

Known limitation: after a restart, if the primary is mid_position, the paper
mirror does not rebuild its shadow position for that trade — the comparison
resumes from the next complete trade.

## Confluence mode — both setups must agree before trading

The second strategy from the source video is implemented as **confluence
mode** (`tradebot/confluence.py`). When enabled, a trade is only taken when
both conditions meet at the same time:

1. **Cross:** EMA(9) crosses above VWAP (call) / below VWAP (put)
2. **Confirmation:** a candle **closes** beyond the EMA in the trade direction
   (close above EMA9 for calls, below EMA9 for puts)

The confirmation must arrive within `max_confirmation_bars` (default 3) of the
cross bar, otherwise the signal is discarded. Exits are unchanged: EMA-breach
close plus the fake-out stop loss.

```yaml
strategy:
  confluence_mode: true      # require cross + candle-close confirmation
  max_confirmation_bars: 3   # confirmation must land within N bars of the cross
```

Set `confluence_mode: false` for the original immediate-cross behavior. The
confirmation filter typically reduces the number of trades (fewer fake-outs
get through) — expect fewer entries than plain cross mode.

## Security & correctness notes

- Monitor API binds to `127.0.0.1` by default. For phone access from outside,
  never open a public port without auth: start with
  `python run.py --api-port 8080 --api-host 0.0.0.0 --api-token YOUR_LONG_TOKEN`
  and in the Android app enter the URL as `http://IP:8080|YOUR_LONG_TOKEN`.
  Better: keep loopback and use an SSH tunnel or reverse proxy with TLS.
- Bars used for signals are **closed 3-minute bars only** — the in-progress bar
  from the feed is discarded before any entry/exit decision.
- Live option orders use `client_order_id: tradebot-*` and position sync only
  adopts the contract the bot itself traded — manual positions in the same
  account are never touched by the bot.
- Exit P&L in live mode uses the actual order fill price (polled after
  submission), not the initial quote.
- If the option premium feed fails, EMA-breach exit still evaluates (P&L-only
  stop is skipped until quotes recover) instead of freezing the position.
- Option multiplier and stop-loss % are configurable (`market.option_multiplier`,
  e.g. 75 for NIFTY) and used consistently in P&L and position sizing.

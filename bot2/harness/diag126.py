"""exp126 ROOT-CAUSE AUDIT — kyun naye bakes nahi mil rahe (exp108-125: 18
rounds, ZERO bakes). 26 trades ka micro-autopsy: time-of-day, day-spread,
monster-concentration, entry-context, statistical power."""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from collections import defaultdict
from official_stack import RX, BASE, run_official

run_official()

from verify84b import bars, naive, fracs_for, EV_DAYS
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker

cfg = SmartExitConfig(**{
    **dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
           tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
           block_sweep_fades=True, event_days=EV_DAYS,
           dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
           stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
           gamma_expiry_weekdays=(4,), tight_cross_sep=0.092,
           gas_box_th=3.434, ignite_vol_th=1.235, gap_dn_boost_th=-4.567,
           crowd_rush_th=1.386, flash_th=1.986, monop_th=0.0,
           ghost_vol_th=0.8, ghost_rng_th=1.2),
    **BASE})
strat = SmartExitStrategy(cfg)
risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), strat,
                           adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                           after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                           vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                           chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                           dead_zone_mult=1.5, high_vol_mult=1.1,
                           gas_ignite_mult=2.0, flash_sale_mult=2.0,
                           monopoly_mult=1.0, ghost_mult=1.0, **RX)

trades = []   # (date, exit_time, dir, pnl)
window, day = [], None
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
cur_dir = None
entry_time = None
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.reset_day()
    window.append(bar)
    broker.feed_bars(window)
    pos = broker.open_position()
    if pos:
        q = broker.get_option_premium(pos.contract)
        reason = strat.should_exit(pos, window, q.premium)
        if reason:
            res = broker.sell_option(pos.contract, pos.qty)
            if res.filled:
                pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                risk.record_trade_close(pnl)
                trades.append((ts.date(), ts.time(), cur_dir, round(pnl, 2)))
    else:
        pf, nf = fracs_for(bar.timestamp)
        strat.breadth_pos_frac = pf
        strat.breadth_neg_frac = nf
        d = strat.entry_signal(window)
        if d and risk.can_enter():
            cur_dir = d.value
            entry_time = ts.time()
            c2 = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2, qty, qt.premium).filled):
                cur_dir = None

net = sum(t[3] for t in trades)
wins = [t for t in trades if t[3] > 0]
losses = [t for t in trades if t[3] <= 0]
print(f"TOTAL: {len(trades)} trades net {net:+.2f} WR {100*len(wins)/len(trades):.1f}%")
print()

# ---- 1. MONSTER CONCENTRATION ----
srt = sorted(trades, key=lambda t: -t[3])
cum = 0.0
print("MONSTER CONCENTRATION (sorted desc):")
for i, (d, tm, dr, p) in enumerate(srt[:6], 1):
    cum += p
    print(f"  #{i} {d} {tm} {dr} {p:+9.2f} | top-{i} = {100*cum/net:.1f}% of net")
print(f"  Top-4 share: {100*sum(t[3] for t in srt[:4])/net:.1f}% | "
      f"baaki 22 trades: {net - sum(t[3] for t in srt[:4]):+.2f}")
print()

# ---- 2. DAY SPREAD ----
day_map = defaultdict(list)
for t in trades:
    day_map[t[0]].append(t[3])
print(f"DAY SPREAD: {len(day_map)} distinct days out of 58 "
      f"({100*len(day_map)/58:.0f}% of days) | avg trades/day {len(trades)/len(day_map):.2f}")
multi = {d: v for d, v in day_map.items() if len(v) > 1}
print(f"  Multi-trade days: {len(multi)}")
print()

# ---- 3. TIME OF DAY ----
tod = defaultdict(lambda: [0, 0.0])
for t in trades:
    h = t[1].hour
    tod[h][0] += 1
    tod[h][1] += t[3]
print("TIME-OF-DAY (entry hour): ")
for h in sorted(tod):
    n, tot = tod[h]
    print(f"  {h}:00-{h+1}:00  n={n:2d} net {tot:+9.2f}")
print()

# ---- 4. DIRECTION ----
dirs = defaultdict(lambda: [0, 0, 0.0])
for t in trades:
    g = dirs[t[2]]
    g[0] += 1
    g[1] += 1 if t[3] > 0 else 0
    g[2] += t[3]
for k in dirs:
    n, w, tot = dirs[k]
    print(f"DIR {k:5s} n={n} WR {100*w/n:.0f}% net {tot:+.2f}")
print()

# ---- 5. STATISTICAL POWER ----
import math
wr = len(wins) / len(trades)
se = math.sqrt(wr * (1 - wr) / len(trades))
print(f"STAT-POWER: WR {100*wr:.1f}% +/- {100*1.96*se:.1f}% (95% CI, n={len(trades)})")
print(f"  -> WR ka asli range: {100*(wr-1.96*se):.0f}%-{100*(wr+1.96*se):.0f}%")
print(f"  -> n=4 group par WR 100% bhi ho to CI = 51-100% — koi bake-proof nahi")
print()

# ---- 6. AGGREGATE: net minus all scan-time rejects ----
monsters = {t[3] for t in srt[:4]}
rest = [t for t in trades if t[3] not in monsters]
print(f"NET EX-MONSTERS: {sum(t[3] for t in rest):+.2f} across {len(rest)} trades "
      f"(avg {sum(t[3] for t in rest)/len(rest):+.2f})")

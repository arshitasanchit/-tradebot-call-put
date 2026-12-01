"""exp140 scan — Book 13: Nicolas Darvas, 'How I Made $2,000,000 in the Stock
Market' (106p, full read). Darvas Box system, DAILY-chart swing book; rules
mapped to intraday 5m as TAGS + 2 simulations:

Book rules (deep-read Ch4-5 + Q&A appendix p96-106):
  1. Box: top = high NOT touched 3 consecutive days; bottom = reverse.
  2. Buy on breakthrough above box top (on-stop, fraction above) w/ volume.
  3. Stop-loss a fraction BELOW the broken box top (ultra-tight).
  4. Pyramid: pilot buy -> add on each further box advance.
  5. Trail stop behind each new box; sell if falls into lower box.

Family-map (CHECKPOINT audit):
  breakout-on-new-high entry = breakout/momentum family (exp106/111/121)
  volume-confirmation        = price-volume family (exp94/98)
  tight trailing stop        = trailing-exit family (exp132 8DMA trail
                               curve-destroyer REJECT)
  pyramid-into-winners       = NEW mechanism (bot: 1 entry/signal) ->
                               simulated honestly below.
Causal: signal candle = window[-2].
"""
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

groups = defaultdict(lambda: [0, 0, 0.0])
pnpmls = {}
def grp(cond, pnl):
    g = groups[cond]
    g[0] += 1
    if pnl > 0:
        g[1] += 1
    g[2] += pnl
    pnpmls.setdefault(cond, []).append(round(pnl, 2))

BOX_LOOKBACK = 12   # 12 completed 5m bars = 1h box window
VOL_MULT = 1.5      # Darvas "steady good volume" proxy vs prior 20-bar avg

def tags_for(c, win, call):
    """Darvas box-breakout tags on the signal candle (causal window[-2])."""
    out = []
    prior = win[:-1][-BOX_LOOKBACK:]
    if len(prior) < BOX_LOOKBACK:
        return ["Dbox_na"]
    box_top = max(b.high for b in prior)
    box_lo = min(b.low for b in prior)
    box_w = (box_top - box_lo) / box_top * 100 if box_top else 0.0
    vols = [b.volume for b in win[-(BOX_LOOKBACK + 20):-1]]
    vavg = (sum(vols) / len(vols)) if vols else 0.0
    up_brk = c.close > box_top and c.high >= box_top
    if up_brk and box_w <= 3.0:  # tight box only (Darvas: well-defined box)
        t = "Dbox_brk_call" if call else "Dbox_brk_anti"
        out.append(t)
        if vavg and c.volume >= VOL_MULT * vavg:
            out.append(t + "_vol")
    return out

window, day = [], None
trades = []
peak, equity, max_dd = 10000.0, 10000.0, 0.0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
pending_tag = None

# --- Darvas pyramid simulation state (per open position) ---
pyr_add = {}   # pos.contract -> dict(threshold: add_premium)
PYR_THS = (0.05, 0.07)  # add when unrealized premium gain >= 5% / 7% (TP=9% cap)
pyr_results = defaultdict(list)  # th -> incremental pnl list
pyr_exit = {}  # pos.contract -> exit premium

# --- Darvas tight trailing stop simulation (premium from running peak) ---
TRAIL_THS = (0.10, 0.15)
trail_results = defaultdict(list)
trail_peak = {}  # pos.contract -> running max premium
trail_exit_px = {}  # pos.contract -> (th -> sim exit premium)

pos_id = 0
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
        px = q.premium
        # pyramid sim
        if pos.contract not in pyr_add:
            pyr_add[pos.contract] = {}
            trail_peak[pos.contract] = pos.entry_premium
            trail_exit_px[pos.contract] = {}
        for th in PYR_THS:
            if th not in pyr_add[pos.contract] and px >= pos.entry_premium * (1 + th):
                pyr_add[pos.contract][th] = px  # would add 1 unit here
        for th in TRAIL_THS:
            if th not in trail_exit_px[pos.contract]:
                trail_peak[pos.contract] = max(trail_peak[pos.contract], px)
                if px <= trail_peak[pos.contract] * (1 - th):
                    trail_exit_px[pos.contract][th] = px  # Darvas trail exit here
        reason = strat.should_exit(pos, window, px)
        if reason:
            res = broker.sell_option(pos.contract, pos.qty)
            if res.filled:
                pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                risk.record_trade_close(pnl)
                equity += pnl
                peak = max(peak, equity)
                max_dd = min(max_dd, (equity - peak) / peak * 100)
                trades.append(pnl)
                if pending_tag:
                    for name in pending_tag:
                        grp(name, pnl)
                pending_tag = None
                for th in PYR_THS:
                    ap = pyr_add[pos.contract].get(th)
                    if ap is not None:
                        pyr_results[th].append(round((res.premium - ap) * 100 * res.qty, 2))
                for th in TRAIL_THS:
                    sp = trail_exit_px[pos.contract].get(th)
                    if sp is None:
                        sp = res.premium  # trail never hit -> exits at real exit
                    trail_results[th].append(round((sp - pos.entry_premium) * 100 * res.qty, 2))
    else:
        pf, nf = fracs_for(bar.timestamp)
        strat.breadth_pos_frac = pf
        strat.breadth_neg_frac = nf
        d = strat.entry_signal(window)
        pending_tag = None
        if d and risk.can_enter():
            call = d.value.lower() == "call"
            c2 = window[-2]  # last completed candle (causal)
            pending_tag = set(tags_for(c2, window[:-1], call))
            c2c = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2c)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2c, qty, qt.premium).filled):
                pending_tag = None

w = sum(1 for t in trades if t > 0)
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
print()
print("== Darvas box-breakout entry tags (group stats on official trades) ==")
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:20s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}  pnl {pnpmls[k]}")
print()
print("== Darvas PYRAMID sim (add 1 unit when unrealized >= th, exit together) ==")
for th in PYR_THS:
    res = pyr_results.get(th, [])
    if res:
        wins = sum(1 for x in res if x > 0)
        print(f"add@+{int(th*100)}%: n={len(res):3d} wr={100*wins/len(res):5.1f} "
              f"incremental {sum(res):+9.2f}  pnl {res}")
    else:
        print(f"add@+{int(th*100)}%: n=0 (no trade reached +{int(th*100)}%)")
print()
print("== Darvas TIGHT TRAIL sim (exit when premium falls th from running peak) ==")
for th in TRAIL_THS:
    res = trail_results.get(th, [])
    wins = sum(1 for x in res if x > 0)
    print(f"trail-{int(th*100)}%: n={len(res):3d} wr={100*wins/max(len(res),1):5.1f} "
          f"net {sum(res):+9.2f}  pnl {res}")

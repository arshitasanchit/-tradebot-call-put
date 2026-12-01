"""exp135 scan — Book 8: Frank Ochoa, 'Secrets of a Pivot Boss' (314p, full read).
Book ka ek matra genuinely-naya testable rule: CAMARILLA EQUATION (ch7-8):
  R = prev-day (H-L); H3 = C + 1.1R/4; L3 = C - 1.1R/4; H4 = C + 1.1R/2; L4 = C - 1.1R/2
Book ke trades:
  - H3 reversal (price H3 ke upar jaake wapas andar close = PUT), L3 reversal (CALL)
  - H4 breakout close (CALL), L4 breakout close (PUT)
Baaki sab book rules family-covered (reference-reject, CHECKPOINT audit):
  wick/extreme/outside/doji reversals = candlestick family CLOSED (exp133;
  doji exp104 BAKE), Money Zone POC/VA/VPOC = exp94/98/114, floor pivots/CPR =
  exp107/115/122 + exp134 (same formula tested), two-day value relationships =
  exp118/134, pivot width = exp130/132, magnet gap-fill = exp107/sweeps.
Causal tags: prev-day levels aaj ke liye fixed; signal candle = window[-2].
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

days_order = []
day_bars = defaultdict(list)
for b in bars:
    d = naive(b.timestamp).date()
    if not days_order or days_order[-1] != d:
        days_order.append(d)
    day_bars[d].append(b)

prev_of = {d: days_order[i - 1] for i, d in enumerate(days_order) if i > 0}
cam = {}
for d, pd_ in prev_of.items():
    bs = day_bars[pd_]
    hi = max(b.high for b in bs); lo = min(b.low for b in bs)
    cl = bs[-1].close
    rng = hi - lo
    if rng > 0:
        cam[d] = dict(h3=cl + 1.1 * rng / 4, l3=cl - 1.1 * rng / 4,
                      h4=cl + 1.1 * rng / 2, l4=cl - 1.1 * rng / 2)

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

def tags_for(c, lv, call):
    out = []
    if not lv:
        return ["CAM_na"]
    hi, lo, cl = c.high, c.low, c.close
    # H3 reversal rejection: high >= H3, close < H3
    if hi >= lv['h3'] and cl < lv['h3']:
        out.append("H3rev_call" if call else "H3rev_anti")
    # L3 reversal: low <= L3, close > L3
    if lo <= lv['l3'] and cl > lv['l3']:
        out.append("L3rev_call" if call else "L3rev_anti")
    # H4 breakout close
    if cl > lv['h4']:
        out.append("H4brk_call" if call else "H4brk_anti")
    if cl < lv['l4']:
        out.append("L4brk_call" if call else "L4brk_anti")
    # position inside band
    if lv['l3'] < cl < lv['h3']:
        out.append("CAM_inside")
    return out

window, day = [], None
trades = []
peak, equity, max_dd = 10000.0, 10000.0, 0.0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
pending_tag = None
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
                equity += pnl
                peak = max(peak, equity)
                max_dd = min(max_dd, (equity - peak) / peak * 100)
                trades.append(pnl)
                if pending_tag:
                    for name in pending_tag:
                        grp(name, pnl)
                pending_tag = None
    else:
        pf, nf = fracs_for(bar.timestamp)
        strat.breadth_pos_frac = pf
        strat.breadth_neg_frac = nf
        d = strat.entry_signal(window)
        pending_tag = None
        if d and risk.can_enter():
            call = d.value.lower() == "call"
            c2 = window[-2]  # last completed candle (causal)
            pending_tag = set(tags_for(c2, cam.get(day), call))
            c2c = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2c)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2c, qty, qt.premium).filled):
                pending_tag = None

w = sum(1 for t in trades if t > 0)
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
print()
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:14s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

"""exp122 scan — Prev daily candle 50% equilibrium strategy (decoding NQ).
Video: prev daily candle ka high/low/50% mark karo. Price 50% ke UPAR + high
ki liquidity sweep kare + candle ke ANDAR sustain = SELL (target 50%, phir
low). Price 50% ke NEECHE + low sweep + sustain = BUY (target 50%, phir
high). 50% ke aas-paas ghoom raha = avoid.
Engine entries par tags (causal): prev-day stats pichle trading day se;
sweep = aaj kisi bar ne PDH/PDL touch kiya; sustain = abhi close candle ke
andar hai; side = 50% ke upar/neeche.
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

# ---------- per-day high/low (prev day ke liye) ----------
days_order = []
day_bars = defaultdict(list)
for b in bars:
    d = naive(b.timestamp).date()
    if not days_order or days_order[-1] != d:
        days_order.append(d)
    day_bars[d].append(b)
day_hl = {}
for d in days_order:
    bs = day_bars[d]
    day_hl[d] = (max(b.high for b in bs), min(b.low for b in bs))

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

def tag_state(window, call, yst, swept_hi, swept_lo, prev_hi, prev_lo, prev_mid, prev_rng):
    if yst is None or prev_rng is None or prev_rng <= 0:
        return ["PD_eq_na"]
    px = window[-1].close
    tol = 0.10 * prev_rng   # mid-zone = 50% ke 10% range ke andar
    out = []
    if abs(px - prev_mid) <= tol:
        out.append("PD_eq_mid")   # video: aaj trading AVOID
        return out
    if px > prev_mid:
        # video: 50% ke upar + high sweep + sustain inside = SELL
        if swept_hi and px < prev_hi:
            out.append("PD_fadehi_call" if call else "PD_fadehi_anti")
        else:
            out.append("PD_above50")
    else:
        if swept_lo and px > prev_lo:
            out.append("PD_fadelo_call" if call else "PD_fadelo_anti")
        else:
            out.append("PD_below50")
    return out

window, day = [], None
trades = []
peak, equity, max_dd = 10000.0, 10000.0, 0.0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
pending_tag = None
cur_date = None
yst = None
prev_hi = prev_lo = prev_mid = prev_rng = None
swept_hi = swept_lo = False
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.reset_day()
        idx = days_order.index(day)
        yst = day_hl[days_order[idx - 1]] if idx > 0 else None
        if yst:
            prev_hi, prev_lo = yst
            prev_mid = (prev_hi + prev_lo) / 2.0
            prev_rng = prev_hi - prev_lo
        else:
            prev_hi = prev_lo = prev_mid = prev_rng = None
        swept_hi = swept_lo = False
    if prev_hi is not None:
        if bar.high > prev_hi:
            swept_hi = True
        if bar.low < prev_lo:
            swept_lo = True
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
            pending_tag = set(tag_state(window, call, yst, swept_hi, swept_lo,
                                        prev_hi, prev_lo, prev_mid, prev_rng))
            c2 = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2, qty, qt.premium).filled):
                pending_tag = None

w = sum(1 for t in trades if t > 0)
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
print()
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:18s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

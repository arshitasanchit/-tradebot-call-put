"""exp117 scan — Fibonacci golden zone (0.618-0.79) retrace entry.
Video: uptrend -> fib recent swing low -> swing high -> golden zone (0.618-0.79,
mid 0.705) -> price wahan retrace kare + candle rejection de -> entry; FVG
overlap = extra confluence; SL swing low ke niche, target swing high.
exp112 precedent: FIB618_call n=1 untestable — ye scan WIDER band (0.618-0.79)
+ rejection-candle + FVG confluence check karta hai (airtight ke liye).
Causal: swing high/low sirf closed bars se; entry-time par swing CONFIRMED
(argmax over past bars = no lookahead).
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

def swing(window):
    """Causal swing: last 60 closed bars me max-high (confirmed past high) +
    uske pehle ka min-low. Return (low, high, hi_recency) ya None."""
    closed = window[:-1]
    if len(closed) < 40:
        return None
    seg = closed[-60:]
    hi_i = max(range(len(seg)), key=lambda i: seg[i].high)
    hi = seg[hi_i].high
    lo = min(b.low for b in seg[:hi_i + 1])
    recency = len(seg) - 1 - hi_i   # high ke baad kitne bars hue
    return (lo, hi, recency)

def fvg_overlap(window, z_lo, z_hi):
    """Bullish FVG (c1.high < c3.low gap) jo golden zone se overlap kare,
    last 24 closed bars me. Causal."""
    closed = window[:-1]
    for i in range(max(0, len(closed) - 24), len(closed) - 2):
        c1, c3 = closed[i], closed[i + 2]
        if c3.low > c1.high:  # bullish FVG gap
            g_lo, g_hi = c1.high, c3.low
            if g_lo <= z_hi and g_hi >= z_lo:  # overlap
                return True
    return False

def tag_state(window, call):
    sw = swing(window)
    if not sw:
        return ["FIB_na"]
    lo, hi, rec = sw
    rng = hi - lo
    if rng <= 0 or rec == 0 or rec > 40:
        return ["FIB_na"]   # high abhi ka hi hai (retrace start hi nahi) ya stale
    px = window[-2].close   # last closed close
    cur = window[-1]
    # golden zone levels (retracement from high, uptrend low->high draw)
    z_hi = hi - 0.618 * rng
    z_lo = hi - 0.79 * rng
    in_zone_now = (z_lo <= px <= z_hi) or (z_lo <= cur.close <= z_hi)
    if not in_zone_now:
        if px > z_hi:
            return ["FIB_shallow"]   # retrace 0.618 tak nahi pahuncha
        return ["FIB_deep"]          # 0.79 se aage (ya swing toot gaya)
    # uptrend retrace context me entry
    out = ["FIB_gold_call" if call else "FIB_gold_anti"]
    # rejection candle: last closed bar bullish, lower wick >= 30% range
    c = window[-2]
    full = c.high - c.low
    if full > 0:
        lw = min(c.open, c.close) - c.low
        body_up = c.close > c.open
        if body_up and lw >= 0.30 * full:
            out.append("FIB_gold_reject_call" if call else "FIB_gold_reject_anti")
    if fvg_overlap(window, z_lo, z_hi):
        out.append("FIB_gold_fvg_call" if call else "FIB_gold_fvg_anti")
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
            pending_tag = set(tag_state(window, call))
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
    print(f"{k:24s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

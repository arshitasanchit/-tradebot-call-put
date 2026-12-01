"""exp112 scan — Craig Percoco TradingView tutorial ke NAYE testable concepts:
(1) Fib retracement pullback zones (0.382/0.5/0.618/0.786) at entry
(2) RSI-14 divergence (price/RSI pivot mismatch) at entry
Official stack par, causal (closed bars = window[:-1]).
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from collections import defaultdict
from official_stack import RX, BASE, run_official

# 1) baseline exact reproduce (naya data = expected +5458.55 / 66.7 / -89.88)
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

def rsi_series(closes, period=14):
    n = len(closes)
    if n < period + 2:
        return None
    gains, losses = [], []
    for i in range(1, n):
        d = closes[i] - closes[i-1]
        gains.append(max(d, 0.0)); losses.append(max(-d, 0.0))
    ag = sum(gains[:period]) / period
    al = sum(losses[:period]) / period
    out = [None]*period
    for i in range(period, n):
        if i > period:
            ag = (ag*(period-1) + gains[i-1]) / period
            al = (al*(period-1) + losses[i-1]) / period
        out.append(100.0 - 100.0/(1.0 + (ag/al if al > 0 else 1e9)))
    return out

def pivots(seg, lb=2):
    n = len(seg)
    out = []
    for i in range(lb, n - lb):
        w = seg[i-lb:i+lb+1]
        if seg[i].low == min(x.low for x in w):
            out.append((i+lb, i, 'L', seg[i].low))
        if seg[i].high == max(x.high for x in w):
            out.append((i+lb, i, 'H', seg[i].high))
    return sorted(out)

def tag_state(window, call):
    closed = window[:-1]
    if len(closed) < 40:
        return ["X_na"]
    seg = closed[-120:]
    px = window[-1].close
    out = []
    closes = [b.close for b in seg]

    # ---- (1) Fib retracement zones ----
    pv = pivots(seg)
    lows = [(i, p) for (c, i, t, p) in pv if t == 'L']
    highs = [(i, p) for (c, i, t, p) in pv if t == 'H']
    if lows and highs:
        (li, sl), (hi_, sh) = lows[-1], highs[-1]
        rng = sh - sl
        if rng > 0:
            if hi_ > li:
                frac_call = (sh - px) / rng   # up-leg, CALL pullback retrace DOWN
                frac_put = None
            else:
                frac_call = None
                frac_put = (px - sl) / rng    # down-leg, PUT pullback retrace UP
            def zone(f):
                if f is None: return None
                if 0.55 <= f <= 0.70: return "FIB618"
                if 0.35 <= f <= 0.48: return "FIB382"
                if 0.72 <= f <= 0.85: return "FIB786"
                return None
            zc, zp = zone(frac_call), zone(frac_put)
            if call:
                out.append(zc if zc else "FIBnone_call")
                if zc: out.append(f"{zc}_call")
            else:
                out.append(zp if zp else "FIBnone_put")
                if zp: out.append(f"{zp}_put")

    # ---- (2) RSI divergence ----
    rs = rsi_series(closes)
    if rs is not None:
        period = 14
        plows = [(i, p) for (c, i, t, p) in pivots(seg) if t == 'L' and c >= period]
        phighs = [(i, p) for (c, i, t, p) in pivots(seg) if t == 'H' and c >= period]
        div = None
        if len(plows) >= 2:
            (i1, p1), (i2, p2) = plows[-2], plows[-1]
            r1, r2 = rs[i1], rs[i2]
            if p2 < p1 and r1 is not None and r2 is not None and r2 > r1 + 2:
                div = "DIV_bull"
        if div is None and len(phighs) >= 2:
            (i1, p1), (i2, p2) = phighs[-2], phighs[-1]
            r1, r2 = rs[i1], rs[i2]
            if p2 > p1 and r1 is not None and r2 is not None and r2 < r1 - 2:
                div = "DIV_bear"
        if div == "DIV_bull":
            out.append("DIV_bull_call" if call else "DIV_bull_anti")
        elif div == "DIV_bear":
            out.append("DIV_bear_anti" if call else "DIV_bear_align")
        else:
            out.append("DIV_none")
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
    print(f"{k:16s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

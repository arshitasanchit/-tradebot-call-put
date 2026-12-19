"""exp113 scan — "No Wick Strategy" (X Ghost Wickless Candles video):
(1) bearish candle NO TOP WICK (flat top) + downtrend -> zone -> price retraces
    taps it -> SELL
(2) bullish candle NO BOTTOM WICK (flat bottom) + uptrend -> zone -> retrace
    tap -> BUY
Engine entries par tag karte hain (bot apne EMA9/VWAP cross signals pe enter
karta hai — check: wickless-zone-tap wale entries ka edge alag hai?).
Causal: closed bars = window[:-1], tap detection entry bar + last closed bar.
Detector fire-count pehle (exp58 lesson).
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from collections import defaultdict
from official_stack import RX, BASE, run_official

# 1) baseline exact reproduce (restored canonical = +5598.75 / 69.2 / -17.19)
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

# ---------- dataset-wide fire-count check ----------
strict = tol = tot = 0
for b in bars:
    rng = b.high - b.low
    if rng <= 0:
        continue
    tot += 1
    tw = b.high - max(b.open, b.close)   # top wick
    bw = min(b.open, b.close) - b.low    # bottom wick
    if tw <= 0.0 or bw <= 0.0:
        strict += 1
    if tw <= 0.05 * rng or bw <= 0.05 * rng:
        tol += 1
print(f"FIRE-CHECK: bars {tot} | exact-wickless {strict} ({100*strict/tot:.1f}%) "
      f"| <=5% wick {tol} ({100*tol/tot:.1f}%)")

def ema(vals, period=20):
    if len(vals) < period:
        return None
    e = sum(vals[:period]) / period
    for v in vals[period:]:
        e = e + (v - e) * (2 / (period + 1))
    return e

def tag_state(window, call):
    """Wickless-zone tap detection at engine entry (causal)."""
    closed = window[:-1]
    if len(closed) < 45:
        return ["NW_na"]
    seg = closed[-90:]
    px = window[-1].close
    e20 = ema([b.close for b in seg])
    out = []
    if e20 is None:
        return ["NW_na"]

    # most recent wickless candle of each type (tolerance: wick <= 5% range)
    def find_wickless(want_flat_top):
        for age in range(1, len(seg)):          # age 1 = last closed bar
            c = seg[-age]
            rng = c.high - c.low
            if rng <= 0:
                continue
            tw = c.high - max(c.open, c.close)
            bw = min(c.open, c.close) - c.low
            if want_flat_top and tw <= 0.05 * rng:
                return age, c
            if (not want_flat_top) and bw <= 0.05 * rng:
                return age, c
        return None, None

    # tap = current bar (forming) ya last closed bar zone box me ghusa
    cur = window[-1]
    last = seg[-1]

    # ---- SELL zone: bearish flat-top (no top wick) IN DOWNTREND ----
    age_s, cs = find_wickless(True)
    sell_tap = False
    sell_age = None
    if age_s and cs.close < cs.open and cs.close < e20 and age_s <= 15:
        zone_lo, zone_hi = cs.low, cs.high
        for tb in (cur, last):
            if tb.low <= zone_hi and tb.high >= zone_lo and tb.high >= zone_lo:
                # price came back INTO the box (retrace tap)
                if tb is cur and tb.open > zone_hi:
                    sell_tap = True; sell_age = age_s; break
                if tb is last and last.high >= zone_lo and cur.open <= zone_hi:
                    sell_tap = True; sell_age = age_s; break

    # ---- BUY zone: bullish flat-bottom (no bottom wick) IN UPTREND ----
    age_b, cb = find_wickless(False)
    buy_tap = False
    buy_age = None
    if age_b and cb.close > cb.open and cb.close > e20 and age_b <= 15:
        zone_lo, zone_hi = cb.low, cb.high
        for tb in (cur, last):
            if tb.low <= zone_hi and tb.high >= zone_lo:
                if tb is cur and tb.open < zone_lo:
                    buy_tap = True; buy_age = age_b; break
                if tb is last and last.low <= zone_hi and cur.open >= zone_lo:
                    buy_tap = True; buy_age = age_b; break

    sig = "sell" if sell_tap else ("buy" if buy_tap else None)
    if sig is None:
        out.append("NW_none")
        return out
    if sig == "sell":
        out.append("NW_sell_align" if not call else "NW_anti")
        if sell_age is not None and sell_age <= 6:
            out.append("NW_sell_fresh")
    else:
        out.append("NW_buy_align" if call else "NW_anti")
        if buy_age is not None and buy_age <= 6:
            out.append("NW_buy_fresh")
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

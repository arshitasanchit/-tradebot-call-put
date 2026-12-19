"""exp114 scan — "No Wick Strategy" (X Ghost Wickless Candles video):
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

def tag_state(window, call):
    """AMD model: accumulation range -> fixed-range VP POC -> sweep below
    (manipulation) -> POC cross up -> POC retest from above (bullish reaction)
    = BUY align. Mirror (bearish) = PUT align. Causal, closed bars only."""
    closed = window[:-1]
    if len(closed) < 45:
        return ["AMD_na"]
    seg = closed[-90:]
    px = window[-1].close
    cur = window[-1]
    last = seg[-1]

    # ATR (14) on closed bars
    trs = []
    for i in range(max(1, len(seg) - 40), len(seg)):
        h, l, pc = seg[i].high, seg[i].low, seg[i-1].close
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = sum(trs) / len(trs) if trs else None
    if not atr or atr <= 0:
        return ["AMD_na"]

    # ---- (1) accumulation range: pichle 24 closed bars tight sideways ----
    acc = seg[-24:]
    r_hi = max(b.high for b in acc)
    r_lo = min(b.low for b in acc)
    rng = r_hi - r_lo
    sideways = rng <= 3.0 * atr
    out = []
    if not sideways:
        out.append("AMD_none")   # no accumulation range at entry
        return out

    # ---- (2) fixed-range volume profile -> POC ----
    bw = 0.25 * atr
    nb = max(1, int(rng / bw) + 1)
    vols = [0.0] * nb
    for b in acc:
        span = b.high - b.low
        if span <= 0:
            continue
        i0 = int((b.low - r_lo) / bw)
        i1 = int((b.high - r_lo) / bw)
        per = b.volume / (i1 - i0 + 1)
        for k in range(i0, i1 + 1):
            vols[k] += per
    poc_i = max(range(nb), key=lambda k: vols[k])
    poc = r_lo + (poc_i + 0.5) * bw
    tol = 0.25 * atr

    # ---- (3) manipulation: sweep below range low, close back inside ----
    sweep = any(b.low < r_lo for b in acc)

    # ---- (4) POC retest from above: bar near POC, close above ----
    def retest(bar):
        return (bar.low <= poc + tol and bar.close > poc)

    retest_now = retest(cur) or retest(last)
    near_poc = abs(px - poc) <= tol

    # ---- tags ----
    if retest_now and sweep:
        out.append("AMD_full")
        out.append("AMD_full_call" if call else "AMD_full_anti")
    elif retest_now:
        out.append("AMD_retest_nosweep")
    elif sweep and near_poc:
        out.append("AMD_sweep_nearpoc")
    elif sweep:
        out.append("AMD_sweep_only")
    elif near_poc:
        out.append("AMD_poc_near")
    else:
        out.append("AMD_none")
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

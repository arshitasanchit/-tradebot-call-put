"""exp114b scan — AMD model FIXED + LOOSE variants.
Fix vs scan114.py: sweep ko acc-window ke andar check karna self-comparison
bug tha (kabhi True nahi ho sakta). Ab range-part aur manipulation-part ALAG:
  range part = closed[-(R+S):-S]  (accumulation, sideways?)
  manip part = closed[-S:]        (sweep below range_lo = manipulation)
  push-through = manip bar close > POC after sweep
  retest = bar.low <= POC+tol and bar.close > POC (current or last closed)
Tags: AMD_full / AMD_full_call / AMD_full_anti / AMD_retest_nosweep /
AMD_sweep_nearpoc / AMD_sweep_only / AMD_poc_near / AMD_none / AMD_notrend
Usage: python scan114b.py R S MULT LABEL
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from collections import defaultdict
from official_stack import RX, BASE, run_official

R = int(sys.argv[1]) if len(sys.argv) > 1 else 24
S = int(sys.argv[2]) if len(sys.argv) > 2 else 8
SIDE = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
LBL = sys.argv[4] if len(sys.argv) > 4 else f"A(R{R},S{S},{SIDE}xATR)"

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

def tag_state(window, call):
    closed = window[:-1]
    need = R + S + 40
    if len(closed) < need:
        return ["AMD_na"]
    seg = closed[-(need + 50):]
    px = window[-1].close
    cur = window[-1]
    last = seg[-1]

    trs = []
    for i in range(max(1, len(seg) - 40), len(seg)):
        h, l, pc = seg[i].high, seg[i].low, seg[i-1].close
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = sum(trs) / len(trs) if trs else None
    if not atr or atr <= 0:
        return ["AMD_na"]

    # ---- accumulation range: pichle R closed bars (manip window se PEHLE) ----
    rng_part = seg[-(R + S):-S]
    manip = seg[-S:]
    r_hi = max(b.high for b in rng_part)
    r_lo = min(b.low for b in rng_part)
    rng = r_hi - r_lo
    if not (rng <= SIDE * atr and rng > 0):
        return ["AMD_notrend"]  # koi sideways accumulation nahi

    # ---- fixed-range volume profile -> POC ----
    bw = 0.25 * atr
    nb = max(1, int(rng / bw) + 1)
    vols = [0.0] * nb
    for b in rng_part:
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

    # ---- manipulation: sweep below range low in manip window ----
    sweep = any(b.low < r_lo for b in manip)

    # ---- push through POC after sweep, then retest from above ----
    crossed = any(b.close > poc for b in manip) or px > poc
    def retest(bar):
        return (bar.low <= poc + tol and bar.close > poc)
    retest_now = retest(cur) or retest(last)
    near_poc = abs(px - poc) <= tol

    if retest_now and sweep:
        out = ["AMD_full", "AMD_full_call" if call else "AMD_full_anti"]
    elif retest_now:
        out = ["AMD_retest_nosweep"]
    elif sweep and near_poc:
        out = ["AMD_sweep_nearpoc"]
    elif sweep and crossed:
        out = ["AMD_sweep_only"]
    elif sweep:
        out = ["AMD_sweep_only"]
    elif near_poc:
        out = ["AMD_poc_near"]
    else:
        out = ["AMD_none"]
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
print(f"VARIANT {LBL}")
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:20s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))
print("=" * 60)

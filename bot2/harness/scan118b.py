"""exp118 scan — "Three Doors" day-type classification (market profile style).
Video: yesterday ka RANGE (high-low) + VALUE AREA (jahan 70% business hua)
mark karo, phir open location se day-type:
  DOOR1: open inside yesterday VA -> balanced two-sided day, patient
  DOOR2: open outside VA but inside yesterday range -> lean day; acceptance
         = continue, rejection = value me wapas
  DOOR3: open outside yesterday range (gap) -> fill ya run? pehle 30 min
         (6 bars) se answer.
Engine entries par tags: door + gap fill/run + acceptance state. Causal:
VA pichle trading day ke bars se (volume profile expand-from-POC 70%).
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

# ---------- precompute per-day stats (yesterday's range + VA) ----------
days_order = []
day_bars = defaultdict(list)
for b in bars:
    d = naive(b.timestamp).date()
    if not days_order or days_order[-1] != d:
        days_order.append(d)
    day_bars[d].append(b)

day_stats = {}
for d in days_order:
    bs = day_bars[d]
    hi = max(b.high for b in bs)
    lo = min(b.low for b in bs)
    rng = hi - lo
    va_lo = va_hi = None
    if rng > 0 and len(bs) >= 10:
        nb = 30
        bw = rng / nb
        vols = [0.0] * nb
        for b in bs:
            span = b.high - b.low
            if span <= 0:
                continue
            i0 = min(nb - 1, int((b.low - lo) / bw))
            i1 = min(nb - 1, int((b.high - lo) / bw))
            per = b.volume / (i1 - i0 + 1)
            for k in range(i0, i1 + 1):
                vols[k] += per
        poc_i = max(range(nb), key=lambda k: vols[k])
        tot = sum(vols)
        lo_i = hi_i = poc_i
        cum = vols[poc_i]
        while cum < 0.70 * tot and (lo_i > 0 or hi_i < nb - 1):
            up = vols[hi_i + 1] if hi_i < nb - 1 else -1.0
            dn = vols[lo_i - 1] if lo_i > 0 else -1.0
            if up >= dn:
                hi_i += 1
                cum += up
            else:
                lo_i -= 1
                cum += dn
        va_lo = lo + lo_i * bw
        va_hi = lo + (hi_i + 1) * bw
    day_stats[d] = (hi, lo, va_lo, va_hi)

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

def tag_state(window, call, day_open, yst, first30_done, day_high, day_low):
    """door classification at entry time. Causal: yst = pichle day ke stats."""
    if yst is None or day_open is None:
        return ["DOOR_na"]
    y_hi, y_lo, va_lo, va_hi = yst
    if va_lo is None:
        return ["DOOR_na"]
    px = window[-1].close
    out = []
    if day_open < y_lo or day_open > y_hi:
        # DOOR3: gap open — fill ya run?
        inside = y_lo <= px <= y_hi
        if inside:
            out.append("DOOR3_fill" if first30_done else "DOOR3_early")
        else:
            out.append("DOOR3_run" if first30_done else "DOOR3_early")
    elif day_open < va_lo or day_open > va_hi:
        # DOOR2: open outside VA but inside range — lean day
        in_va = va_lo <= px <= va_hi
        out.append("DOOR2_reject" if in_va else "DOOR2_accept")
    else:
        out.append("DOOR1_balanced")
    for name in out:
        out2 = name + ("_call" if call else "_anti")
    return out + [out2]

window, day = [], None
trades = []
peak, equity, max_dd = 10000.0, 10000.0, 0.0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
pending_tag = None
cur_date = None
day_open = day_high = day_low = None
n_bars_today = 0
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.reset_day()
        cur_date = day
        day_open = bar.open
        day_high = bar.high
        day_low = bar.low
        n_bars_today = 1
        yst = day_stats.get(days_order[days_order.index(day) - 1]) \
            if day in days_order and days_order.index(day) > 0 else None
    else:
        n_bars_today += 1
        day_high = max(day_high, bar.high)
        day_low = min(day_low, bar.low)
    first30_done = n_bars_today > 6   # 6 x 5m = 30 min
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
            pending_tag = set(tag_state(window, call, day_open, yst,
                                        first30_done, day_high, day_low))
            c2 = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2, qty, qt.premium).filled):
                pending_tag = None

w = sum(1 for t in trades if t > 0)
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
print()
# day-type fire-count dataset-wide (kitne din kis door se khule)
door_days = defaultdict(int)
for i, d in enumerate(days_order):
    if i == 0:
        continue
    yst = day_stats[days_order[i - 1]]
    if yst[2] is None:
        continue
    y_hi, y_lo, va_lo, va_hi = yst
    op = day_bars[d][0].open
    if op < y_lo or op > y_hi:
        door_days["DOOR3_gap"] += 1
    elif op < va_lo or op > va_hi:
        door_days["DOOR2_lean"] += 1
    else:
        door_days["DOOR1_balanced"] += 1
print("DAY-TYPES (58d):", dict(door_days))
print()
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:22s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

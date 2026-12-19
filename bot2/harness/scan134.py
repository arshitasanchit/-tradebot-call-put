"""exp134 scan — Book 7: Mark Fisher, 'The Logical Trader' (135p, full read).
Book ke clean mechanical rules, causal tags (entry decision par sirf completed
state use):
  1. A-up/A-down breakout (ch1): opening range = din ke pehle 20 min (4x5m bars),
     A-value = 0.25x OR-width. A-up trigger (px > OR_hi + A) = bullish bias,
     A-down trigger = bearish bias. Tag vs entry direction.
  2. Failed-A reversal: A-level touch hua par close wapas OR ke andar/peeche
     = fail => fade signal. Tag vs entry direction.
  3. Pivot range CPR (ch2): prev-day pivot=(H+L+C)/3, width=(H-L)/4,
     top=pivot+wd, bot=pivot-wd. PIV_above/below/inside vs direction.
  4. Plus/minus day (ch2): aaj ka open vs prev pivot => PM_plus/PM_minus.
  5. A-through-pivot: A-up triggered AND px > CPR_top (double signal).
  6. MacroACD number line (ch4, simplified): din close vs opening range =>
     +/-1, 30-day rolling cum; NL>=+9 bullish, <=-9 bearish.
  7. Pivot-MA slope (ch5): 3-day pivot MA (pivot=(H+L+C)/3) rising/falling.
Baseline EXACT verify pehle; group n/wr/net/avg + pnl lists (monster-check).
"""
import sys, os
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from collections import defaultdict, deque
from official_stack import RX, BASE, run_official

run_official()

from verify84b import bars, naive, fracs_for, EV_DAYS
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker

# ---------- per-day stats ----------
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
    hi = max(b.high for b in bs); lo = min(b.low for b in bs)
    cl = bs[-1].close
    # opening range: pehle 20 min = 4 bars (9:30-9:50)
    orb = bs[:4]
    or_hi = max(b.high for b in orb); or_lo = min(b.low for b in orb)
    o = bs[0].open
    day_stats[d] = dict(hi=hi, lo=lo, cl=cl, or_hi=or_hi, or_lo=or_lo,
                        open=o, pivot=(hi + lo + cl) / 3.0)
prev_of = {d: days_order[i - 1] for i, d in enumerate(days_order) if i > 0}

# macro number line (simplified daily +/-1, 30-day cum) — build once
nl = {}
cum = 0
hist = deque()
for d in days_order:
    s = day_stats[d]
    w = s['or_hi'] - s['or_lo']
    v = 0
    if w > 0:
        if s['cl'] > s['or_hi']:
            v = 1
        elif s['cl'] < s['or_lo']:
            v = -1
    hist.append(v)
    if len(hist) > 30:
        cum -= hist.popleft()
    cum += v
    nl[d] = cum

# 3-day pivot-MA slope
pma = {}
for i, d in enumerate(days_order):
    if i >= 3:
        ps = [day_stats[x]['pivot'] for x in days_order[i - 3:i + 1]]
        pma[d] = ps[-1] - ps[0]  # slope over 3 pivots (today's pivot included)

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

def tags_for(window, call, d_today, cur, a_up, a_dn, fail_up, fail_dn,
             cpr, pm, nlv, slope):
    out = []
    px = cur.close
    # 1. A-breakout bias vs direction
    if a_up and not a_dn:
        out.append("AUP_call" if call else "AUP_anti")
    if a_dn and not a_up:
        out.append("ADN_call" if call else "ADN_anti")
    # 2. failed-A fade state
    if fail_up:
        out.append("FAIL_A_dn_call" if call else "FAIL_A_dn_anti")
    if fail_dn:
        out.append("FAIL_A_up_call" if call else "FAIL_A_up_anti")
    # 3. CPR position vs direction
    if cpr:
        top, bot = cpr
        if px > top:
            out.append("CPR_above_call" if call else "CPR_above_anti")
        elif px < bot:
            out.append("CPR_below_call" if call else "CPR_below_anti")
        else:
            out.append("CPR_inside")
    # 4. plus/minus day
    if pm is not None:
        out.append("PM_plus" if pm > 0 else ("PM_minus" if pm < 0 else "PM_flat"))
    # 5. A-through-pivot double signal
    if a_up and cpr and px > cpr[0]:
        out.append("ATHRU_call" if call else "ATHRU_anti")
    if a_dn and cpr and px < cpr[1]:
        out.append("ATHRU_dn_call" if call else "ATHRU_dn_anti")
    # 6. macroACD number line
    if nlv is not None:
        if nlv >= 9:
            out.append("NL_hi_call" if call else "NL_hi_anti")
        elif nlv <= -9:
            out.append("NL_lo_call" if call else "NL_lo_anti")
        else:
            out.append("NL_mid")
    # 7. pivot-MA slope
    if slope is not None:
        out.append("PMA_up_call" if call else "PMA_up_anti" if slope > 0 else
                   ("PMA_dn_call" if call else "PMA_dn_anti"))
    return out

window, day = [], None
trades = []
peak, equity, max_dd = 10000.0, 10000.0, 0.0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
pending_tag = None
a_up = a_dn = fail_up = fail_dn = False
pm = nlv = slope = None
cpr = None
for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.reset_day()
        pd_ = prev_of.get(day)
        cpr = pm = nlv = slope = None
        if pd_:
            ps = day_stats[pd_]
            wd = (ps['hi'] - ps['lo']) / 4.0
            cpr = (ps['pivot'] + wd, ps['pivot'] - wd)
            pm = 1 if day_stats[day]['open'] > ps['pivot'] else (
                -1 if day_stats[day]['open'] < ps['pivot'] else 0)
        nlv = nl.get(day)
        slope = pma.get(day)
        a_up = a_dn = fail_up = fail_dn = False
    s = day_stats[day]
    or_w = s['or_hi'] - s['or_lo']
    a_val = 0.25 * or_w
    in_or_window = naive(window[-1].timestamp) < naive(window[0].timestamp) if window else False
    # live A state (aaj): touch above/below A levels
    if or_w > 0 and a_val > 0:
        a_lvl_up = s['or_hi'] + a_val
        a_lvl_dn = s['or_lo'] - a_val
        if bar.high >= a_lvl_up:
            a_up = True
        if bar.low <= a_lvl_dn:
            a_dn = True
        # failed-A: touch hua par close wapas level ke neeche/upar
        if bar.high >= a_lvl_up and bar.close < a_lvl_up:
            fail_up = True
        if bar.low <= a_lvl_dn and bar.close > a_lvl_dn:
            fail_dn = True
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
            cur = window[-2]  # last completed candle (causal)
            pending_tag = set(tags_for(window, call, day, cur, a_up, a_dn,
                                       fail_up, fail_dn, cpr, pm, nlv, slope))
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
    print(f"{k:20s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    print(k, sorted(pnpmls[k]))

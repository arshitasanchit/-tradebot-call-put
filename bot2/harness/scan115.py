"""exp115 scan — "Open Price" indicator (white line = day's first transaction
price). Video claim: open price S/R ki tarah act karta hai — jis taraf se
price aati hai uske hisaab se support ya resistance; retest/rejection par
scalping entries: (a) niche se aakar retest = resistance -> bada move DOWN,
(b) badi candle line ke UPAR close kare, wapas aakar retest -> bounce UP,
(c) continuous rejection at line.
Engine entries par tag karte hain (bot EMA9/VWAP cross pe enter karta hai).
Causal: closed bars = window[:-1]. day_open = aaj ke pehle bar ka open.
tol scales ATR se. Direction-split grp-name suffix se (call/anti).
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

# ---------- dataset-wide fire-count check ----------
touch_days = tot_touch = 0
d_prev, d_touch = None, False
for b in bars:
    ts = naive(b.timestamp)
    if ts.date() != d_prev:
        d_prev, d_touch = ts.date(), False
    # kisi bar ne day-open ko touch kiya (open ke andar low<=op<=high)?
    if b.low <= b.open <= b.high and not d_touch:
        d_touch = True
    tot_touch += 1
print(f"FIRE-CHECK: bars {len(bars)}")

def tag_state(window, call):
    """day-open S/R context tags. Causal: sirf closed bars decide karte hain."""
    closed = window[:-1]
    if len(closed) < 40:
        return ["OP_na"]
    cur = window[-1]
    last = closed[-1]
    ts_cur = naive(cur.timestamp)
    # day_open: aaj ke pehle closed bar ka open (ya current bar agar wo pehla hai)
    day_bars = [b for b in closed if naive(b.timestamp).date() == ts_cur.date()]
    if not day_bars:
        return ["OP_na"]
    day_open = day_bars[0].open
    px = last.close

    # ATR(14) closed bars
    trs = []
    for i in range(max(1, len(closed) - 14), len(closed)):
        h, l, pc = closed[i].high, closed[i].low, closed[i-1].close
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = sum(trs) / len(trs) if trs else None
    if not atr or atr <= 0:
        return ["OP_na"]

    tol_touch = 0.10 * atr   # touch = line ke 0.1 ATR ke andar wick
    tol_near = 0.25 * atr    # near = close line ke 0.25 ATR ke andar

    # --- retest from above (support hold): px above, bar touched line, close stayed above
    def sup_retest(b):
        return px > day_open and b.low <= day_open + tol_touch and b.close > day_open
    # --- retest from below (resistance hold): px below, bar touched line, close stayed below
    def res_retest(b):
        return px < day_open and b.high >= day_open - tol_touch and b.close < day_open
    # --- flip: candle recently closed ACROSS the line (last 6 closed bars)
    def flipped_up():
        for b in closed[-6:]:
            if b.close > day_open and any(x.close < day_open for x in closed[-6:]):
                # cross-up hua: kisi bar ka close pehle niche tha, phir upar
                seq = [x.close for x in closed[-6:]]
                for i in range(1, len(seq)):
                    if seq[i] > day_open >= seq[i-1]:
                        return abs(px - day_open) <= 0.5 * atr
        return False
    def flipped_dn():
        seq = [x.close for x in closed[-6:]]
        for i in range(1, len(seq)):
            if seq[i] < day_open <= seq[i-1]:
                return abs(px - day_open) <= 0.5 * atr
        return False

    s_ret = sup_retest(last) or sup_retest(cur)
    r_ret = res_retest(last) or res_retest(cur)
    near = abs(px - day_open) <= tol_near
    dist = (px - day_open) / atr

    out = []
    if s_ret:
        out.append("OP_sup_retest_call" if call else "OP_sup_retest_anti")
    if r_ret:
        out.append("OP_res_retest_call" if call else "OP_res_retest_anti")
    if not s_ret and not r_ret:
        if flipped_up():
            out.append("OP_flip_up_call" if call else "OP_flip_up_anti")
        elif flipped_dn():
            out.append("OP_flip_dn_call" if call else "OP_flip_dn_anti")
        elif near:
            out.append("OP_near")
        else:
            out.append("OP_above" if px > day_open else "OP_below")
    out.append("OP_dist|%.1f" % round(dist, 1))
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
    if k.startswith("OP_dist"):
        continue
    print(f"{k:22s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
# dist-buckets: entries open se kitne ATR door the (structure dikhne ke liye)
dist_groups = defaultdict(lambda: [0, 0, 0.0])
for k, pnls in pnpmls.items():
    if k.startswith("OP_dist|"):
        for p in pnls:
            g = dist_groups[k]
            g[0] += 1
            if p > 0:
                g[1] += 1
            g[2] += p
for k in sorted(dist_groups):
    n, ww, tot = dist_groups[k]
    print(f"{k:12s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}")
print()
for k in sorted(pnpmls):
    if not k.startswith("OP_dist"):
        print(k, sorted(pnpmls[k]))

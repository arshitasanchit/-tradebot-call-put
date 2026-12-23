"""exp142 scan — Book 15: Michael W. Covel, 'Trend Following' 5th ed (161p
condensed research excerpt, full read). ONE genuinely-new mechanical rule:

GRAB Trading System (Ch25 'How to GRAB a Bargain Trading Futures...Maybe',
book p493-501, full pseudocode p500-501):
  - FAR box (lookback X=80 bars): defines major trend.
    TREND = +1 if bar HIGH >= prior far-box resistance (max high of X);
            -1 if bar LOW  <= prior far-box support (min low of X);
            else keep prior trend.
  - Trades ONLY in direction of major trend, FADING the near box (Y=40):
    long: buy LIMIT at near-box support (price dips = bargain) in uptrend.
    short: sell LIMIT at near-box resistance in downtrend.
  - Exit long: limit at near-box resistance OR stop at far-box support.

Family-map (CHECKPOINT audit):
  - fade-limit entries at box S/R = range/mean-reversion family = engine's
    OWN baked edge direction (NOT inverted) -> worth honest scan.
  - far-box trend gate = direction-gate family (exp106/110/130/132 INVERTED
    risk) -> direction-split mandatory.
  - Darvas box-BREAKOUT was exp140 REJECT (monster); GRAB is box-FADE =
    opposite entry logic = genuinely new.
  - MA10x100 / CB25-150 channel breakouts = daily/weekly horizon (60-292
    days/trade) N/A intraday + breakout family.
  - Kelly / risk-basis sizing (Ch24) = exp109 planned-risk-cap REJECT.
  - Multicentennial/carry/tactical-macro research (Ch19-28) = horizon N/A.

Causal: signal candle = window[-2] (last completed). Book lookbacks mapped
to 5m bars: X=80 (~1 trading day), Y=40 (~0.5 day); robustness variants
X=140/Y=110 (book 'parameters close together' p497) and X=240/Y=120.
"""
import os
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

# ---------------- GRAB trend precompute (Covel p500-501 pseudocode) --------
GRAB_SETS = ((80, 40, "A"), (140, 110, "B"), (240, 120, "C"))

completed = [b for b in bars]           # all bars treated as completed series
trend = {X: [0] * len(completed) for X, Y, nm in GRAB_SETS}
for X, Y, nm in GRAB_SETS:
    t = trend[X]
    for i in range(1, len(completed)):
        if i < X:
            t[i] = t[i - 1]
            continue
        lo_prev = completed[i - X:i]     # X bars ending at i-1
        far_res = max(b.high for b in lo_prev)
        far_sup = min(b.low for b in lo_prev)
        c = completed[i]
        if c.high >= far_res:
            t[i] = 1
        elif c.low <= far_sup:
            t[i] = -1
        else:
            t[i] = t[i - 1]

def grab_tags(c2, idx, call):
    """idx = index of c2 in completed series. Limit-touch fade tags."""
    out = []
    for X, Y, nm in GRAB_SETS:
        if idx < Y + 1:
            continue
        t = trend[X]
        tr = t[idx]
        near = completed[idx - Y:idx]    # Y bars BEFORE signal candle
        nr = max(b.high for b in near)
        ns = min(b.low for b in near)
        # long: trend up + price dips to near-box support (limit touched)
        # short: trend down + price rallies to near-box resistance
        if tr == 1 and c2.low <= ns:
            out.append(f"GRAB{nm}_long_fade")
        elif tr == -1 and c2.high >= nr:
            out.append(f"GRAB{nm}_short_fade")
    return out

index_of = {}
for i, b in enumerate(completed):
    index_of[b.timestamp] = i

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
        px = broker.get_option_premium(pos.contract).premium
        reason = strat.should_exit(pos, window, px)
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
            c2 = window[-2]
            idx = index_of.get(c2.timestamp)
            pending_tag = set(grab_tags(c2, idx, call)) if idx is not None else set()
            c2c = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2c)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if not (qty > 0 and broker.buy_option(c2c, qty, qt.premium).filled):
                pending_tag = None

w = sum(1 for t in trades if t > 0)
print(f"SCAN-BASELINE trades {len(trades)} net {sum(trades):+.2f} "
      f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f}")
print()
print("== GRAB fade-box entry tags (group stats on official trades) ==")
for k in sorted(groups):
    n, ww, tot = groups[k]
    print(f"{k:20s} n={n:3d} wr={100*ww/n:5.1f} net {tot:+9.2f} avg {tot/n:+8.2f}  pnl {pnpmls[k]}")
n_tag = sum(v[0] for k, v in groups.items() if "_long_" in k) + \
        sum(v[0] for k, v in groups.items() if "_short_" in k)
print(f"\nGRAB coverage: {n_tag} tagged of {len(trades)} official trades")

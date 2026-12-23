"""exp140 engine-verify — Book 13 Darvas PYRAMID rule (add 1 unit on strength).

Darvas pyramid: pilot buy -> jab unrealized gain >= pyr_th ho, same contract me
utni hi qty ka ADD (max 1 add/trade), exit dono saath me. PaperBroker pyramiding
support nahi karta (buy_option position replace karta hai), isliye pyramid-lot
yahan manually track hota hai: balance adjust + incremental pnl + real dd.

Scan estimate (scan140.py): add@+5% n=5 wr 80% incremental +1064.27 — exp102
lesson: scan estimate LIE karta hai, engine = ground truth.
"""
import sys
sys.path.insert(0, '/workspace/tradebot-call-put')
sys.path.insert(0, '/workspace/tradebot-call-put/harness')
from official_stack import RX, BASE, POS, run_official
from verify84b import run as run84

run84.__globals__  # noqa — ensure module loaded

import verify84b as V
from verify84b import bars, naive, fracs_for, EV_DAYS
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker


def run_pyr(label, pyr_th, max_adds=1, box_th=3.434, ign_th=1.235, mult=2.0,
            fl_th=1.986, fl_mult=2.0, riskx=None, **fx):
    defaults = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
                    tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
                    block_sweep_fades=True, event_days=EV_DAYS,
                    dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
                    stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
                    gamma_expiry_weekdays=(4,), tight_cross_sep=0.092,
                    gas_box_th=box_th, ignite_vol_th=ign_th, gap_dn_boost_th=-4.567,
                    crowd_rush_th=1.386, flash_th=fl_th, monop_th=0.0,
                    ghost_vol_th=0.8, ghost_rng_th=1.2)
    defaults.update(fx)
    cfg = SmartExitConfig(**defaults)
    strat = SmartExitStrategy(cfg)
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), strat,
                               adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                               after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                               vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                               chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                               dead_zone_mult=1.5, high_vol_mult=1.1,
                               gas_ignite_mult=mult, flash_sale_mult=fl_mult,
                               monopoly_mult=1.0, ghost_mult=1.0, **(riskx or {}))
    window, day = [], None
    trades = []
    hit = 0
    pos_accum = 0.0
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    pyr_lots = []      # list of (qty, entry_premium) active pyramid lots
    pyr_count = 0      # adds made for current position
    pyr_adds_log = []  # incremental pnl per add (monster-check)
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
            so = float(getattr(getattr(strat, "config", None), "scaleout_gain_pct", 0.0) or 0.0)
            if (so > 0 and not pos.scaled_out and pos.qty >= 3
                    and q.premium >= pos.entry_premium * (1 + so)):
                part = max(1, pos.qty // 3)
                res_p = broker.sell_option(pos.contract, part, partial=True)
                if res_p.filled:
                    p_pnl = (res_p.premium - pos.entry_premium) * 100 * part
                    pos_accum += p_pnl
                    equity += p_pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    pos.scaled_out = True
                    pos.stop_premium = pos.entry_premium
            # --- DARVAS PYRAMID: add lot on strength ---
            if pyr_th and pyr_count < max_adds and q.premium >= pos.entry_premium * (1 + pyr_th):
                add_qty = int(risk.position_size(q.premium, balance=broker.balance))
                cost = q.premium * 100 * add_qty
                if add_qty > 0 and cost <= broker.balance:
                    broker.balance -= cost  # manual lot (broker 1-position design)
                    pyr_lots.append((add_qty, q.premium))
                    pyr_count += 1
            reason = None
            if pos.scaled_out and pos.stop_premium and q.premium <= pos.stop_premium:
                reason = "scaleout_breakeven"
            if not reason:
                reason = strat.should_exit(pos, window, q.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = pos_accum + (res.premium - pos.entry_premium) * 100 * res.qty
                    # close pyramid lots at same exit premium
                    for (lq, le) in pyr_lots:
                        inc = (res.premium - le) * 100 * lq
                        pnl += inc
                        pyr_adds_log.append(round(inc, 2))
                    pyr_lots = []
                    pyr_count = 0
                    risk.record_trade_close(pnl)
                    equity += pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(pnl)
                    pos_accum = 0.0
        else:
            pf, nf = fracs_for(bar.timestamp)
            strat.breadth_pos_frac = pf
            strat.breadth_neg_frac = nf
            d = strat.entry_signal(window)
            if d and risk.can_enter():
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                    pos_accum = 0.0
                    pyr_count = 0
                    if strat.flash_sale or strat.monopoly:
                        hit += 1
    w = sum(1 for t in trades if t > 0)
    print(f"{label}: {len(trades)} trades net {sum(trades):+.2f} win% {100*w/max(len(trades),1):.1f} "
          f"dd {max_dd*100:.2f} boosted {hit}  pyr_adds={len(pyr_adds_log)} {pyr_adds_log}")


if __name__ == "__main__":
    import os
    riskx = dict(RX)
    print("--- baseline (pyramid OFF) ---")
    run_pyr("pyr_OFF", 0.0, riskx=riskx, **BASE)
    ths = os.environ.get("PYR_THS", "0.07").split(",")
    for th in ths:
        thf = float(th)
        run_pyr(f"pyr_on@+{int(thf*100)}%", thf, riskx=riskx, **BASE)

"""exp186 — CONTROLLER-ALIGN (button ko real controller pe shift karo).

exp183: stretch (rng/ATR) = line ka #1 boss (4.8x), vol_ratio #2. U1: top-4 trades = 67% paisa.
Sawal: hamara entry-button (gates) controller ke saath aligned hai ya monsters block kar raha hai?
Stage A (instrument): har entry ka context (stretch_rel, vol_ratio, breadth) + pnl -> monsters kahan entry lete hain.
Stage B (screens, Stage-A finding par based):
  C1: hot-stretch entries boost (agar monsters wahi se aa rahe hain aur gate unhe rok nahi raha)
  C2: gate-relax variant (agar gate monster-moments block kar raha ho)
"""
import sys, os, json
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))
from official_stack import RX, BASE, run_official  # noqa: F401

run_official()

from verify84b import bars, naive, fracs_for, EV_DAYS  # noqa: E402
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker


def mk_cfg():
    d = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
             tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
             block_sweep_fades=True, event_days=EV_DAYS,
             dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
             stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
             gamma_expiry_weekdays=(4,), tight_cross_sep=0.092,
             gas_box_th=3.434, ignite_vol_th=1.235, gap_dn_boost_th=-4.567,
             crowd_rush_th=1.386, flash_th=1.986, monop_th=0.0,
             ghost_vol_th=0.8, ghost_rng_th=1.2,
             entry_vol_dead_zone=(0.8, 1.0), entry_gap_dip_zone=(-0.5, -0.2))
    return SmartExitConfig(**{**d, **BASE})


def mk_strat(cfg):
    s = SmartExitStrategy(cfg)
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, hot_boost=None):
    s, risk = mk_strat(mk_cfg())
    window, day, prev_day_close = [], None, None
    trades = []
    ctxs = []
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    for bi, bar in enumerate(bars):
        ts = naive(bar.timestamp)
        if day != ts.date():
            if window:
                prev_day_close = window[-1].close
            day = ts.date()
            risk.reset_day()
        window.append(bar)
        broker.feed_bars(window)
        pos = broker.open_position()
        if pos:
            q = broker.get_option_premium(pos.contract)
            reason = s.should_exit(pos, window, q.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                    risk.record_trade_close(pnl)
                    equity += pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(pnl)
        else:
            pf, nf = fracs_for(bar.timestamp)
            s.breadth_pos_frac = pf
            s.breadth_neg_frac = nf
            d = s.entry_signal(window)
            if d and risk.can_enter():
                b = window[-1]
                p = window[-2] if len(window) > 1 else b
                rng_pct = (b.high - b.low) / b.close * 100
                ptrs = []
                for j in range(max(1, len(window) - 14), len(window)):
                    bb, pp = window[j], window[j - 1]
                    ptrs.append(max(bb.high - bb.low, abs(bb.high - pp.close), abs(bb.low - pp.close)))
                atr = sum(ptrs) / len(ptrs) if ptrs else 1.0
                atr_pct = atr / b.close * 100
                stretch_rel = rng_pct / atr_pct if atr_pct else 1.0
                vols = [x.volume for x in window[-14:-2]]
                vr = b.volume / (sum(vols) / len(vols)) if vols and sum(vols) else 1.0
                hot = stretch_rel >= 1.5 or vr >= 1.5
                ctxs.append(dict(stretch=round(stretch_rel, 2), vr=round(vr, 2), hot=hot))
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if hot_boost and hot:
                    qty = max(1, int(qty * hot_boost))
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f}", flush=True)
    return trades, ctxs


trades, ctxs = run_pass("STAGE-A-INSTRUMENT")
hot_flags = [c["hot"] for c in ctxs]
pairs = list(zip(trades, hot_flags))
hot_pnl = [p for p, h in pairs if h]
calm_pnl = [p for p, h in pairs if not h]
top4 = sorted(trades, reverse=True)[:4]
top4_hot = sum(1 for p, h in pairs if p in top4 and h)
print(f"STAGE-A: hot-state entries {len(hot_pnl)}/{len(trades)} | hot pnl {sum(hot_pnl):+.2f} "
      f"(avg {sum(hot_pnl)/max(1,len(hot_pnl)):+.1f}) | calm pnl {sum(calm_pnl):+.2f} (avg {sum(calm_pnl)/max(1,len(calm_pnl)):+.1f}) "
      f"| top-4 monsters hot me: {top4_hot}/4", flush=True)
out = dict(hot_n=len(hot_pnl), hot_pnl=round(sum(hot_pnl), 2), calm_n=len(calm_pnl),
           calm_pnl=round(sum(calm_pnl), 2), top4_hot=top4_hot,
           hot_ctx=[c for c, (p, h) in zip(ctxs, pairs) if h])
json.dump(out, open("/tmp/exp186_stageA.json", "w"), indent=1)

res = {"STAGE-A": dict(hot_n=len(hot_pnl), hot_pnl=round(sum(hot_pnl), 2),
                       calm_n=len(calm_pnl), calm_pnl=round(sum(calm_pnl), 2), top4_hot=top4_hot)}
if hot_pnl and sum(hot_pnl) > sum(calm_pnl) / max(1, len(calm_pnl)) * 2:
    t2, _ = run_pass("C1-HOT-BOOST-125", 1.25)
    res["C1-HOT-BOOST-125"] = dict(trades=len(t2), net=round(sum(t2), 2))
json.dump(res, open("/tmp/exp186_results.json", "w"), indent=1)
print("STAGED /tmp/exp186_results.json", flush=True)
print("EXP186 CONTROLLER-ALIGN DONE", flush=True)

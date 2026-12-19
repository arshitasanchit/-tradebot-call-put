"""exp176 — CAUSE IMPROVE-2 (ROOT-CAUSE seekh ka direct application).

Naya baseline 25t +5606.81 (exp174 bake ke saath). Do tracks:
  P1  l3dn+voldead block  — dead-volume pe falling-chase (10y: 34t -2179, win 18%)
  P2  brdmid+voldead block — breadth-neutral + dead volume (31t -1220, win 23%)
  AL-10/AL-12 — wrong-direction audit: baked after_loss_mult 1.5 (loss ke baad
                size 1.5x) par post-loss trades avg -0.3 -> size-up shayad galat
Rule: official passer -> 10y 120-chunk verify -> bake tabhi net bade + dd same.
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


class PocketBlock(SmartExitStrategy):
    mode = None

    def entry_signal(self, bars):
        d = super().entry_signal(bars)
        if d is None or not self.mode:
            return d
        closed = bars[:-1]
        if len(closed) < 4:
            return d
        l3 = (closed[-1].close / closed[-4].close - 1.0) * 10000
        vols = [b.volume for b in closed[-13:-1]]
        vr = closed[-1].volume / (sum(vols) / len(vols)) if vols and sum(vols) else 0.0
        bp = getattr(self, 'breadth_pos_frac', 0.5) or 0.5
        vd = 0.8 <= vr < 1.0
        if self.mode in ('p1', 'p12') and vd and l3 < -15:
            return None
        if self.mode in ('p2', 'p12') and vd and 0.5 <= bp < 0.65:
            return None
        return d


def mk_strat(cfg, mode=None, al_mult=1.5):
    s = PocketBlock(cfg)
    s.mode = mode
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=al_mult, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, mode=None, al_mult=1.5):
    s, risk = mk_strat(mk_cfg(), mode, al_mult)
    window, day = [], None
    trades = []
    blocked = 0
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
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
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f} blocked {blocked}", flush=True)
    return [n_, net, max_dd * 100]


res = {}
res["NEW-BASE"] = run_pass("NEW-BASE")
res["P1-L3DN-VOLDEAD"] = run_pass("P1-L3DN-VOLDEAD", mode="p1")
res["P2-BRDMID-VOLDEAD"] = run_pass("P2-BRDMID-VOLDEAD", mode="p2")
res["P12-COMBO"] = run_pass("P12-COMBO", mode="p12")
res["AL-10"] = run_pass("AL-10", al_mult=1.0)
res["AL-12"] = run_pass("AL-12", al_mult=1.2)

json.dump(res, open("/tmp/exp176_cause2_results.json", "w"), indent=1)
print("STAGED /tmp/exp176_cause2_results.json", flush=True)
print("EXP176 CAUSE-IMPROVE-2 SCREEN DONE", flush=True)

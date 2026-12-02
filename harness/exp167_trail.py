"""exp167 T-B — TRAILING-EXIT screen test (book: Power of Stocks M).

Tinka: 1st target ke baad SL ko premium-peak ke peeche trail karo
(arm_pct ke baad peak-gain ka give_frac wapas gira to exit "trail").
BASE vs 2 trail variants, official 60d window, screen-first (exp166 lesson).
Rule: bake tabhi jab BASE se net bade AUR dd same/better.
Anti-stuck: in-process screen, staged json, background, nohup -u.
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


class TrailStrategy(SmartExitStrategy):
    arm_pct = 4.5
    give_frac = 0.4
    peaks = {}

    def should_exit(self, position, bars, current_premium):
        reason = super().should_exit(position, bars, current_premium)
        if reason:
            self.peaks.pop(id(position), None)
            return reason
        gain = (current_premium - position.entry_premium) / position.entry_premium * 100.0
        key = id(position)
        peak = max(self.peaks.get(key, gain), gain)
        self.peaks[key] = peak
        if peak >= self.arm_pct and gain <= peak - self.give_frac * peak:
            self.peaks.pop(key, None)
            return "trail"
        return None


def mk_strat(trail):
    if trail:
        s = TrailStrategy(cfg)
        s.arm_pct, s.give_frac = trail
    else:
        s = SmartExitStrategy(cfg)
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, trail):
    s, risk = mk_strat(trail)
    window, day = [], None
    trades = []
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    for bar in bars:
        ts = naive(bar.timestamp)
        if day != ts.date():
            day = ts.date()
            risk.reset_day()
            if trail:
                s.peaks.clear()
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
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f}", flush=True)
    return [n_, net, max_dd * 100]


res = {}
res["official_base"] = run_pass("OFFICIAL-BASE", None)
res["trail_45_40"] = run_pass("TRAIL-45-40", (4.5, 0.4))
res["trail_30_50"] = run_pass("TRAIL-30-50", (3.0, 0.5))

json.dump(res, open("/tmp/exp167_trail_results.json", "w"), indent=1)
print("STAGED /tmp/exp167_trail_results.json:", res, flush=True)
print("EXP167 TRAIL SCREEN DONE", flush=True)

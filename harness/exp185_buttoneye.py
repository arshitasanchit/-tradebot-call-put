"""exp185 — BUTTON-EYE (button ke saath ho jaana — hum = market).

exp184 map se har button ki preferred direction (next-bar lean):
  PUSH-DN -> CALL (60% up)   PUSH-UP -> PUT lean (50/avg−0.010)
  WALL-UP -> PUT (47.6% up)  WALL-DN -> CALL lean (50.2/+0.004)
  STOPRUN-HI -> PUT (48.6%)  STOPRUN-LO -> CALL (51.2%)
  QUIET -> koi preference nahi (dono allow)
Variants (official window):
  E1 DIR-GATE: button-preferred ke khilaaf entry block
  E2 ALIGN-BOOST 1.25: aligned entry pe size-up (Kelly-cap)
  E3 BOTH
Bake bar: net bade + dd same -> 10y.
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

PREF = {"PUSH-DN": "call", "PUSH-UP": "put", "WALL-UP": "put", "WALL-DN": "call",
        "STOPRUN-HI": "put", "STOPRUN-LO": "call"}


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


def button_of(window):
    if len(window) < 2:
        return "QUIET"
    bar, pb = window[-1], window[-2]
    rng = bar.high - bar.low
    if rng <= 0:
        return "QUIET"
    c = bar.close
    body = abs(c - bar.open)
    up_wick = bar.high - max(c, bar.open)
    dn_wick = min(c, bar.open) - bar.low
    if c > pb.high:
        return "STOPRUN-HI"
    if c < pb.low:
        return "STOPRUN-LO"
    vols = [b.volume for b in window[-14:-2]]
    vr = bar.volume / (sum(vols) / len(vols)) if vols and sum(vols) else None
    if vr and vr >= 1.2 and body / rng >= 0.6:
        return "PUSH-UP" if c > bar.open else "PUSH-DN"
    if max(up_wick, dn_wick) / rng >= 0.5:
        return "WALL-DN" if up_wick > dn_wick else "WALL-UP"
    return "QUIET"


class EyeRisk(AdaptiveRiskManager):
    boost = False

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        if self.boost and getattr(self._strategy, "eye_aligned", False):
            base = max(1, int(base * 1.25))
        return base


def mk_strat(cfg, boost):
    s = SmartExitStrategy(cfg)
    r = EyeRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    r.boost = boost
    return s, r


def run_pass(label, gate=False, boost=False):
    s, risk = mk_strat(mk_cfg(), boost)
    window, day, prev_day_close = [], None, None
    trades = []
    blocked = 0
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    for bar in bars:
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
            btn = button_of(window)
            pref = PREF.get(btn)
            d = s.entry_signal(window)
            if d and risk.can_enter():
                dstr = d.value if hasattr(d, "value") else str(d)
                aligned = pref is None or dstr == pref
                s.eye_aligned = aligned and pref is not None
                if gate and not aligned:
                    blocked += 1
                    continue
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f} blocked {blocked}", flush=True)
    return [n_, net, max_dd * 100, blocked]


res = {}
res["NEW-BASE"] = run_pass("NEW-BASE")
res["E1-DIR-GATE"] = run_pass("E1-DIR-GATE", gate=True)
res["E2-ALIGN-BOOST"] = run_pass("E2-ALIGN-BOOST", boost=True)
res["E3-BOTH"] = run_pass("E3-BOTH", gate=True, boost=True)

json.dump(res, open("/tmp/exp185_buttoneye.json", "w"), indent=1)
print("STAGED /tmp/exp185_buttoneye.json", flush=True)
print("EXP185 BUTTON-EYE SCREEN DONE", flush=True)

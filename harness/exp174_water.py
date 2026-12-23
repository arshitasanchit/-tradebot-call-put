"""exp174 — ENTRY-WATER KILLER screens (root-cause ka root-cause).

exp172/173: bleed symptom hai, cause entry-hydration hai (75% trades immediate-water,
avg -46.9 vs dry +143). 10y micro-atlas se toxic entry pockets:
  VOLDEAD 0.8<=vol_ratio<1.0 : n=155 net -4610 win 25%
  VOLMID  0.8<=vol_ratio<1.5 : n=386 net -9210 (fake-cross zone)
  GAP-DIP -0.5<=gap<-0.2     : n=179 net -2040
  TOXIC-COMBO voldead+gapdip : n=47 net -2933 avg -62.4
Screens official 60d window pe; passer ko 10y 120-chunk verify.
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
             ghost_vol_th=0.8, ghost_rng_th=1.2)
    return SmartExitConfig(**{**d, **BASE})


def mk_strat(cfg):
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


def entry_feats(window, prev_day_close):
    closed = window[:-1]
    vol_ratio = 0.0
    vols = [b.volume for b in closed[-13:-1]]
    if vols and sum(vols):
        vol_ratio = closed[-1].volume / (sum(vols) / len(vols))
    gap = None
    if prev_day_close:
        gap = (window[-1].close / prev_day_close - 1.0) * 100
    return vol_ratio, gap


BLOCKS = {
    "OFFICIAL-BASE": lambda vr, gap: False,
    "VOLDEAD-BLOCK": lambda vr, gap: 0.8 <= vr < 1.0,
    "VOLMID-BLOCK": lambda vr, gap: 0.8 <= vr < 1.5,
    "GAPDIP-BLOCK": lambda vr, gap: gap is not None and -0.5 <= gap < -0.2,
    "TOXIC-COMBO": lambda vr, gap: (0.8 <= vr < 1.0) and (gap is not None and -0.5 <= gap < -0.2),
}


def run_pass(label, block_fn):
    s, risk = mk_strat(mk_cfg())
    window, day = [], None
    prev_day_close = None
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
            d = s.entry_signal(window)
            if d and risk.can_enter():
                vr, gap = entry_feats(window, prev_day_close)
                if block_fn(vr, gap):
                    blocked += 1
                else:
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
for label, fn in BLOCKS.items():
    res[label] = run_pass(label, fn)

json.dump(res, open("/tmp/exp174_water_results.json", "w"), indent=1)
print("STAGED /tmp/exp174_water_results.json", flush=True)
print("EXP174 WATER SCREEN DONE", flush=True)

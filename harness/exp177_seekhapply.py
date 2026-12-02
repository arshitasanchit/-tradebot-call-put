"""exp177 — SEEKH-APPLY (FIXED RULE #11 ka pehla full round).

exp176 pocket-mining ki 4 positive seekhein jo abhi test nahi hui -> boost screens
(Kelly-lesson cap 1.25, kyunki per-trade edge thin hai):
  B1 brweak-boost   breadth_pos<0.2  (10y: 178t +5246 — fear regime me PUT best)
  B2 volhot-boost   vol_ratio>=2.0   (92t +2433 — volume-spike winners)
  B3 volquiet-boost vol_ratio<0.5    (84t +1714 — quiet accumulation)
  B4 gapflat-boost  |gap|<0.05%      (82t +2409 — no-gap clean days)
  B-ALL             chaaro ek saath (interaction check, bake-bar rule #5)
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


class SeekhBoostRisk(AdaptiveRiskManager):
    boost = None  # dict of flag->mult

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        b = self.boost or {}
        st = self._strategy
        if b.get('brweak') and getattr(st, 'exp_brweak', False):
            base = max(1, int(base * b['brweak']))
        if b.get('volhot') and getattr(st, 'exp_volhot', False):
            base = max(1, int(base * b['volhot']))
        if b.get('volquiet') and getattr(st, 'exp_volquiet', False):
            base = max(1, int(base * b['volquiet']))
        if b.get('gapflat') and getattr(st, 'exp_gapflat', False):
            base = max(1, int(base * b['gapflat']))
        return base


def mk_strat(cfg, boost=None):
    s = SmartExitStrategy(cfg)
    r = SeekhBoostRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    r.boost = boost or {}
    return s, r


def run_pass(label, boost=None):
    s, risk = mk_strat(mk_cfg(), boost)
    window, day, prev_day_close = [], None, None
    trades = []
    boosted = 0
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
            closed = window[:-1]
            vols = [b.volume for b in closed[-13:-1]]
            vr = closed[-1].volume / (sum(vols) / len(vols)) if vols and sum(vols) else 0.0
            gap = (window[-1].close / prev_day_close - 1.0) * 100 if prev_day_close else 99
            s.exp_brweak = (pf or 0.5) < 0.2
            s.exp_volhot = vr >= 2.0
            s.exp_volquiet = vr < 0.5
            s.exp_gapflat = abs(gap) < 0.05
            d = s.entry_signal(window)
            if d and risk.can_enter():
                before = None
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if any([getattr(s, f, False) for f in ('exp_brweak', 'exp_volhot', 'exp_volquiet', 'exp_gapflat')]) and boost:
                    boosted += 1
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f} boosted {boosted}", flush=True)
    return [n_, net, max_dd * 100, boosted]


res = {}
res["NEW-BASE"] = run_pass("NEW-BASE")
res["B1-BRWEAK-125"] = run_pass("B1-BRWEAK-125", {"brweak": 1.25})
res["B2-VOLHOT-125"] = run_pass("B2-VOLHOT-125", {"volhot": 1.25})
res["B3-VOLQUIET-125"] = run_pass("B3-VOLQUIET-125", {"volquiet": 1.25})
res["B4-GAPFLAT-125"] = run_pass("B4-GAPFLAT-125", {"gapflat": 1.25})
res["B-ALL-125"] = run_pass("B-ALL-125", {"brweak": 1.25, "volhot": 1.25, "volquiet": 1.25, "gapflat": 1.25})

json.dump(res, open("/tmp/exp177_seekhapply_results.json", "w"), indent=1)
print("STAGED /tmp/exp177_seekhapply_results.json", flush=True)
print("EXP177 SEEKH-APPLY SCREEN DONE", flush=True)

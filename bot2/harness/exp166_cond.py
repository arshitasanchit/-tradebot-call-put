"""exp166 — gap_dn x compress CONDITIONAL block test (screen-first).

Hypothesis (nature165): gap_dn ke baad compress context me bounce era-stable
strong hai (OLD +3.26 / NEW +3.89). Block candidate: gap_dn boost (2x) sirf
tab jab compress context (last 3 closed bars me koi tight bar, range<0.12%).

WARNING (scan165 se): official window ki EK hi gap_dn trade monster +1303.50
thi aur wo gapdn_nocompress thi -> conditional block uska boost hatayega ->
official net girega (expected). Test honest karte hain:

  Stage A (screen): official 60d window — BASE vs COND
  Stage B (10y attribution, sirf agar A me interesting ho): 120x21d chunks
    reuse era163 chunk csv + breadth slices; configs: BASE, COND, OFF(=era163
    minus_gap_dn +1293.78 known).

Rule: bake tabhi jab OFFICIAL window pe net badhe AUR dd same/better.
CondRisk subclass: compress_ctx False hone par gap_dn_mult temporarily 1.0.
"""
import sys, os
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

class CondRisk(AdaptiveRiskManager):
    compress_ctx = True

    def position_size(self, premium, balance=None):
        saved = self.gap_dn_mult
        if not self.compress_ctx:
            self.gap_dn_mult = 1.0
        try:
            return super().position_size(premium, balance)
        finally:
            self.gap_dn_mult = saved

def mk_strat_risk(cond):
    s = SmartExitStrategy(cfg)
    cls = CondRisk if cond else AdaptiveRiskManager
    r = cls(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r

def run_pass(label, cond):
    s, risk = mk_strat_risk(cond)
    window, day = [], None
    trades = []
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
                closed = window[:-1]
                if cond:
                    risk.compress_ctx = any(
                        (b.high - b.low) / b.close < 0.0012 for b in closed[-3:])
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if not (qty > 0 and broker.buy_option(c2, qty, qt.premium).filled):
                    pass
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} "
          f"dd {max_dd*100:.2f}", flush=True)
    return n_, net, max_dd * 100

res = {}
n, net, dd = run_pass("OFFICIAL-BASE", False)
res["official_base"] = [n, net, dd]
n, net, dd = run_pass("OFFICIAL-COND", True)
res["official_cond"] = [n, net, dd]

import json
json.dump(res, open("/tmp/exp166_results.json", "w"), indent=1)
print("STAGED /tmp/exp166_results.json:", res, flush=True)
print("EXP166 SCREEN DONE", flush=True)

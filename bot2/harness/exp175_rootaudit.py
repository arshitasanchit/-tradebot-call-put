"""exp175 — ROOT-CAUSE AUDIT: recent fails ko FIXED RULE #10 se guzaro.

Part A: har recent fail ka core-cause forensics (micro172 10y atlas, staged).
Part B: cores se nikle naye actionable screens (official 60d):
  POSTLOSS-BOOST  — exp170 cooldown fail KYU? kyunki streak>=2 ke baad trades
                    BETTER hote hain (win 37%, avg +26.1) -> cooldown ulta hai;
                    isliye SIZE-UP test karo (consec_loss_mult 1.25/1.50)
  EARLY-EXIT      — exp173: dheema exit = zeher (dd -57/-351); immediate-water
                    ka mirror = exit AUR jaldi? buf -0.05/-0.10% (breach se
                    pehle niklo)
  TP75            — exp173 TP15 10y fail (winners 10y me lambe nahi daudte);
                    ulta side: TP chhota (7.5) = aur winners TP tak pahunche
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
from tradebot.strategy import Direction
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker

# ---------------- Part A: core-cause forensics (staged 10y atlas) ----------------
try:
    tr = json.load(open(os.path.join(_REPO, 'harness/data/micro172_trades_10y.json')))
    if isinstance(tr, dict):
        tr = tr['trades']
    for t in tr:
        ep = t['entry_prem'] or 1.0
        t['mae_pct'] = t['mae'] / ep * 100.0
    print("=== PART A: CORE-CAUSE FORENSICS (recent fails) ===", flush=True)
    s2 = [t for t in tr if t.get('loss_streak', 0) >= 2]
    s0 = [t for t in tr if t.get('loss_streak', 0) == 0]
    s1 = [t for t in tr if t.get('loss_streak', 0) == 1]
    for lab, g in [("streak0", s0), ("streak1", s1), ("streak>=2", s2)]:
        if g:
            n = len(g)
            print(f"  {lab:9s} n={n:3d} avg={sum(t['pnl'] for t in g)/n:+7.1f} "
                  f"win={100*sum(1 for t in g if t['pnl']>0)/n:3.0f}%", flush=True)
    tp = [t for t in tr if t['exit_reason'] == 'take_profit']
    if tp:
        mfe_over = [t['mfe'] / (t['entry_prem'] or 1.0) / (1.09) for t in tp]
        over = [x for x in mfe_over if x > 1.0]
        print(f"  TP trades n={len(tp)} avg={sum(t['pnl'] for t in tp)/len(tp):+.1f} | "
              f"TP-hit trades jinaka MFE TP se bada tha: {len(over)}/{len(tp)} "
              f"(max {max(mfe_over):.2f}x TP)", flush=True)
except Exception as e:
    print("Part A skip:", e, flush=True)

# ---------------- Part B: official screens ----------------
def mk_cfg(**over):
    d = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
             tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
             block_sweep_fades=True, event_days=EV_DAYS,
             dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
             stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
             gamma_expiry_weekdays=(4,), tight_cross_sep=0.092,
             gas_box_th=3.434, ignite_vol_th=1.235, gap_dn_boost_th=-4.567,
             crowd_rush_th=1.386, flash_th=1.986, monop_th=0.0,
             ghost_vol_th=0.8, ghost_rng_th=1.2)
    d.update(over)
    return SmartExitConfig(**{**d, **BASE})


class BleedVariant(SmartExitStrategy):
    def __init__(self, config, confirm_bars=0, buf_pct=0.0):
        super().__init__(config)
        self.confirm_bars = confirm_bars
        self.buf_pct = buf_pct

    def _breach(self, position, bars):
        closes = [b.close for b in bars]
        n = 9
        alpha = 2.0 / (n + 1)
        e = closes[0]
        for c in closes[1:]:
            e = e + alpha * (c - e)
        if position.direction == Direction.PUT:
            return closes[-1] > e * (1 + self.buf_pct / 100.0)
        return closes[-1] < e * (1 - self.buf_pct / 100.0)

    def should_exit(self, position, bars, current_premium):
        st = self._exit_state.setdefault(position.contract, {"peak": position.entry_premium, "bars": 0})
        st["bars"] += 1
        st["peak"] = max(st["peak"], current_premium)
        if current_premium <= position.entry_premium * (1 - self.config.stop_loss_pct / 100.0):
            return "stop_loss"
        if self.config.tp_pct and current_premium >= position.entry_premium * (1 + self.config.tp_pct / 100.0):
            return "take_profit"
        if (self.config.time_stop_bars and st["bars"] >= self.config.time_stop_bars
                and current_premium < position.entry_premium * (1 + self.config.time_stop_min_gain_pct / 100.0)):
            return "time_stop"
        if self.config.exit_on_ema_breach and bars and self._breach(position, bars):
            return "ema_breach"
        return None


def mk_strat(cfg, variant=None, boost=None):
    s = BleedVariant(cfg) if variant == "early" else SmartExitStrategy(cfg)
    kw = dict(adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
              after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
              vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
              chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
              dead_zone_mult=1.5, high_vol_mult=1.1,
              gas_ignite_mult=2.0, flash_sale_mult=2.0,
              monopoly_mult=1.0, ghost_mult=1.0, **RX)
    if boost:
        kw["consec_loss_mult"] = boost
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s, **kw)
    return s, r


def run_pass(label, cfg, variant=None, boost=None):
    s, risk = mk_strat(cfg, variant, boost)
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


print("=== PART B: CORE-BASED OFFICIAL SCREENS ===", flush=True)
res = {}
res["OFFICIAL-BASE"] = run_pass("OFFICIAL-BASE", mk_cfg())
res["POSTLOSS-BOOST-125"] = run_pass("POSTLOSS-BOOST-125", mk_cfg(), boost=1.25)
res["POSTLOSS-BOOST-150"] = run_pass("POSTLOSS-BOOST-150", mk_cfg(), boost=1.5)
res["EARLY-EXIT-05"] = run_pass("EARLY-EXIT-05", mk_cfg(), variant="early")
res["EARLY-EXIT-10"] = run_pass("EARLY-EXIT-10", mk_cfg(), variant="early")
res["TP75"] = run_pass("TP75", mk_cfg(tp_pct=7.5))

json.dump(res, open("/tmp/exp175_rootaudit_results.json", "w"), indent=1)
print("STAGED /tmp/exp175_rootaudit_results.json", flush=True)
print("EXP175 ROOT-AUDIT SCREEN DONE", flush=True)

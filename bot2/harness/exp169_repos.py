"""exp169 — REPO TRY (user: 5 GitHub repos, book-rule — add ONLY if baseline improves).

Repos audited: mattpocock/skills (dev-tooling, N/A), nansen-cli (crypto API tool, N/A),
2x TradingView MCP servers (chart tools, N/A), tradermonty/claude-trading-skills
(70+ skill docs — 2 testable tinkas mile):
  T-A KELLY   : position-sizer Kelly criterion (W - (1-W)/R) -> global size mult vs current
  T-B CIRCUIT : drawdown-circuit-breaker (daily cap 5->2%, weekly -5% halt, monthly -8% halt)
Production untouched — subclasses only. Rule: bake tabhi jab net bade AUR dd same/better.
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


class KellyRisk(AdaptiveRiskManager):
    kelly_scale = 1.0

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance)
        return max(0, int(base * self.kelly_scale))


def mk_strat(mode, daily_cap=5.0):
    s = SmartExitStrategy(cfg)
    if mode == "kelly":
        r = KellyRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=daily_cap), s,
                adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                dead_zone_mult=1.5, high_vol_mult=1.1,
                gas_ignite_mult=2.0, flash_sale_mult=2.0,
                monopoly_mult=1.0, ghost_mult=1.0, **RX)
    else:
        r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=daily_cap), s,
                adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                dead_zone_mult=1.5, high_vol_mult=1.1,
                gas_ignite_mult=2.0, flash_sale_mult=2.0,
                monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, mode, kelly_scale=1.0, daily_cap=5.0, circuit=False):
    s, risk = mk_strat(mode, daily_cap)
    if mode == "kelly":
        risk.kelly_scale = kelly_scale
    window, day = [], None
    trades = []
    week_pnl = {"w": None, "sum": 0.0}
    month_pnl = {"m": None, "sum": 0.0}
    week_blocked = month_blocked = False
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    for bar in bars:
        ts = naive(bar.timestamp)
        iso = ts.isocalendar()
        wk = f"{iso[0]}-W{iso[1]}"
        mo = ts.strftime("%Y-%m")
        if day != ts.date():
            day = ts.date()
            risk.reset_day()
            if week_pnl["w"] != wk:
                week_pnl = {"w": wk, "sum": 0.0}; week_blocked = False
            if month_pnl["m"] != mo:
                month_pnl = {"m": mo, "sum": 0.0}; month_blocked = False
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
                    week_pnl["sum"] += pnl
                    month_pnl["sum"] += pnl
                    if week_pnl["sum"] <= -500.0: week_blocked = True
                    if month_pnl["sum"] <= -800.0: month_blocked = True
        else:
            if circuit and (week_blocked or month_blocked):
                continue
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
    return {"n": n_, "net": net, "dd": max_dd * 100, "trades": trades}


res = {}
base = run_pass("OFFICIAL-BASE", None)
res["official_base"] = {k: v for k, v in base.items() if k != "trades"}

W = sum(1 for t in base["trades"] if t > 0) / len(base["trades"])
wins = [t for t in base["trades"] if t > 0]; losses = [abs(t) for t in base["trades"] if t < 0]
avgW = sum(wins) / len(wins) if wins else 0.0
avgL = sum(losses) / len(losses) if losses else 1.0
R = avgW / avgL if avgL else 0.0
f_star = W - (1 - W) / R if R > 0 else 0.0
current_frac = (avgL / 10000.0) if avgL else 0.0
kelly_scale = max(0.5, min(2.0, f_star / current_frac)) if current_frac else 1.0
print(f"KELLY: W={W:.3f} avgW={avgW:.2f} avgL={avgL:.2f} R={R:.2f} f*={f_star:.4f} "
      f"current_frac={current_frac:.4f} -> scale={kelly_scale:.3f}", flush=True)
res["kelly_params"] = {"W": W, "avgW": avgW, "avgL": avgL, "R": R, "f_star": f_star, "scale": kelly_scale}
res["kelly"] = {k: v for k, v in run_pass("KELLY-scale", "kelly", kelly_scale, circuit=False).items() if k != "trades"}

cb = run_pass("CIRCUIT-BREAKER", None, daily_cap=2.0, circuit=True)
res["circuit"] = {k: v for k, v in cb.items() if k != "trades"}

json.dump(res, open("/tmp/exp169_results.json", "w"), indent=1)
print("STAGED /tmp/exp169_results.json", flush=True)
print("EXP169 REPO-TRY SCREEN DONE", flush=True)

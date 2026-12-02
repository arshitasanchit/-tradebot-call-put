"""exp173 — BLEED-KILLER screens (exp172 god's-eye follow-up).

97% losses ema_breach bleed se. 3 attack vectors, ek run me:
  TP12/TP15      — tp_pct 9 -> 12/15 (winners ko daudne do)
  CONFIRM2       — ema_breach exit sirf 2 consecutive breach-bars par
  BUF15          — breach buffer 0.15% (chhui-matr breach par exit nahi)
  TP12+CONFIRM2  — combo agar singles me kuch jeeta
Rule: bake tabhi jab official net bade + dd same/better.
"""
import sys, os, json
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))
from official_stack import RX, BASE, run_official  # noqa: F401

run_official()

from verify84b import bars, naive, fracs_for, EV_DAYS  # noqa: E402
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.strategy import Direction, Position
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker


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
    """SmartExit body copy, sirf ema_breach part custom (confirm/buffer)."""

    def __init__(self, config, confirm_bars=0, buf_pct=0.0):
        super().__init__(config)
        self.confirm_bars = confirm_bars
        self.buf_pct = buf_pct

    def _breach(self, position, bars):
        closes = [b.close for b in bars]
        n = max(2, self.config.__dict__.get('ema_length', 9) or 9)
        alpha = 2.0 / (n + 1)
        e = closes[0]
        for c in closes[1:]:
            e = e + alpha * (c - e)
        k = self.confirm_bars if self.confirm_bars > 0 else 1
        if len(closes) < k:
            return False
        tail = closes[-k:]
        if position.direction == Direction.PUT:
            th = e * (1 + self.buf_pct / 100.0)
            return all(c > th for c in tail)
        return all(c < e * (1 - self.buf_pct / 100.0) for c in tail)

    def should_exit(self, position, bars, current_premium):
        st = self._exit_state.setdefault(position.contract, {"peak": position.entry_premium, "bars": 0})
        st["bars"] += 1
        st["peak"] = max(st["peak"], current_premium)
        if current_premium <= position.entry_premium * (1 - self.config.stop_loss_pct / 100.0):
            return "stop_loss"
        if self.config.tp_pct and current_premium >= position.entry_premium * (1 + self.config.tp_pct / 100.0):
            return "take_profit"
        if self.config.trail_arm_pct and st["peak"] >= position.entry_premium * (1 + self.config.trail_arm_pct / 100.0):
            if current_premium <= st["peak"] * (1 - self.config.trail_give_pct / 100.0):
                return "trail_exit"
        if (self.config.time_stop_bars and st["bars"] >= self.config.time_stop_bars
                and current_premium < position.entry_premium * (1 + self.config.time_stop_min_gain_pct / 100.0)):
            return "time_stop"
        if self.config.exit_on_ema_breach and bars and self._breach(position, bars):
            return "ema_breach"
        return None


def mk_strat(cfg, confirm_bars=0, buf_pct=0.0):
    s = BleedVariant(cfg, confirm_bars, buf_pct)
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, cfg, confirm_bars=0, buf_pct=0.0):
    s, risk = mk_strat(cfg, confirm_bars, buf_pct)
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


VARIANTS = [
    ("OFFICIAL-BASE", {}, 0, 0.0),
    ("TP12", {"tp_pct": 12.0}, 0, 0.0),
    ("TP15", {"tp_pct": 15.0}, 0, 0.0),
    ("CONFIRM2", {}, 2, 0.0),
    ("BUF15", {}, 0, 0.15),
    ("TP12-CONFIRM2", {"tp_pct": 12.0}, 2, 0.0),
]

res = {}
for label, over, cb, bp in VARIANTS:
    res[label] = run_pass(label, mk_cfg(**over), cb, bp)

json.dump(res, open("/tmp/exp173_bleed_results.json", "w"), indent=1)
print("STAGED /tmp/exp173_bleed_results.json", flush=True)
print("EXP173 BLEED-KILLER SCREEN DONE", flush=True)

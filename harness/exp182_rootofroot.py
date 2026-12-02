"""exp182 — ROOT-OF-ROOT AUDIT (user rule: cause ka cause ka cause... core tak).

7 families ko 3 ULTIMATE CAUSES me todta hoon, har ek quantified:
  U1 tail-heavy distribution + TP-cap  -> dd-explosion, no-edge, knife-edge
  U2 timeframe-education mismatch      -> inverted-lesson, wrong-direction
  U3 window-noise + data-limits        -> data-NA, already-optimal
Quantification (official baseline trades, exit-reason ke saath):
  - monster concentration (top-4 share)
  - TP winners vs ema_breach bleed split
  - brake losers-check (L1 proof se)
Output: /tmp/exp182_rootofroot.json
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


s = SmartExitStrategy(mk_cfg())
risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
        adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
        after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
        vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
        chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
        dead_zone_mult=1.5, high_vol_mult=1.1,
        gas_ignite_mult=2.0, flash_sale_mult=2.0,
        monopoly_mult=1.0, ghost_mult=1.0, **RX)
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
window, day, prev_day_close = [], None, None
trades = []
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
                trades.append((pnl, str(reason)))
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

pnl_s = sorted((p for p, _ in trades), reverse=True)
tot = sum(pnl_s)
top4 = sum(pnl_s[:4])
wins = [p for p, r in trades if p > 0]
losses = [p for p, r in trades if p <= 0]
from collections import Counter
rc = Counter(r for _, r in trades)
reason_pnl = {}
for p, r in trades:
    reason_pnl.setdefault(r, [0, 0])
    reason_pnl[r][0] += p
    reason_pnl[r][1] += 1
loss_reason = Counter(r for p, r in trades if p <= 0)

out = dict(
    trades=len(trades), net=round(tot, 2),
    top4_share_pct=round(100 * top4 / tot, 1) if tot else 0,
    winners=len(wins), losers=len(losses),
    win_sum=round(sum(wins), 2), loss_sum=round(sum(losses), 2),
    exit_reasons={k: dict(n=v[1], pnl=round(v[0], 2)) for k, v in reason_pnl.items()},
    loss_reason_counts=dict(loss_reason),
    top4_pnls=[round(x, 2) for x in pnl_s[:4]],
)
print(json.dumps(out, indent=1))
json.dump(out, open("/tmp/exp182_rootofroot.json", "w"), indent=1)
print("STAGED /tmp/exp182_rootofroot.json", flush=True)
print("EXP182 ROOT-OF-ROOT QUANT DONE", flush=True)

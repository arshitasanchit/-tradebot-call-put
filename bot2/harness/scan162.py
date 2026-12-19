"""exp162 SCAN — 'billionaire arsenal dump' me se genuinely-new testable tinka.

Dump audit (honest):
  ~90 'underground/cosmic' bots (NexusProtocol, ShadowReality, TemporalFlux,
  ConsciousnessCollapse, MultiverseArb, ...) = khud pasted code me
  Math.random() hai -> random signal generator, fake confidence. No rule,
  no scan possible (code khud saboot hai).
  Real but CLOSED: 50/200 EMA cross (trend, exp106/110/130/132 INVERTED),
  52wk-high breakout + volume (breakout, exp133/140 INVERTED), unusual
  options flow / 13F / dark pool (DATA-NAHI), VaR/position limiters
  (AdaptiveRiskManager already hai), multi-strategy diversification
  (confluence stack already 30 bakes = Medallion 'many weak factors').
  Renaissance 60% WR claim -> hum 69.2% already.

GENUINELY-NEW testable tinka (dump ka literal rule):
  RSI EXTREME ENTRY GATE — "RSI < 30 = Buy signal, RSI > 70 = Sell signal,
  10-min candles" -> hum 5m closed bars pe RSI(14):
    strict gate  : call ONLY if RSI<30, put ONLY if RSI>70
    counter_block: call block if RSI>70, put block if RSI<30 (complement)
  Causal: closed bars = window[:-1], RSI closed closes pe (exp158 pattern).
"""
import sys, os
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))
from collections import defaultdict
from official_stack import RX, BASE, run_official  # noqa: F401

run_official()

from verify84b import bars, naive, fracs_for, EV_DAYS  # noqa: E402
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker
from tradebot.indicators import rsi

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
strat = SmartExitStrategy(cfg)
risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), strat,
                           adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                           after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                           vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                           chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                           dead_zone_mult=1.5, high_vol_mult=1.1,
                           gas_ignite_mult=2.0, flash_sale_mult=2.0,
                           monopoly_mult=1.0, ghost_mult=1.0, **RX)


def run_pass(label, mode):
    cfgS = SmartExitStrategy(cfg)
    riskS = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0),
                                cfgS,
                                adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                                after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                                vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
                                chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                                dead_zone_mult=1.5, high_vol_mult=1.1,
                                gas_ignite_mult=2.0, flash_sale_mult=2.0,
                                monopoly_mult=1.0, ghost_mult=1.0, **RX)
    window, day = [], None
    trades, blocked = [], defaultdict(int)
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    for bar in bars:
        ts = naive(bar.timestamp)
        if day != ts.date():
            day = ts.date()
            riskS.reset_day()
        window.append(bar)
        broker.feed_bars(window)
        pos = broker.open_position()
        if pos:
            q = broker.get_option_premium(pos.contract)
            reason = cfgS.should_exit(pos, window, q.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                    riskS.record_trade_close(pnl)
                    equity += pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(pnl)
        else:
            pf, nf = fracs_for(bar.timestamp)
            cfgS.breadth_pos_frac = pf
            cfgS.breadth_neg_frac = nf
            d = cfgS.entry_signal(window)
            if d and riskS.can_enter():
                call = d.value.lower() == "call"
                closed = window[:-1]
                closes = [b.close for b in closed]
                r = rsi(closes, 14) if len(closes) >= 15 else None
                gate = True
                if mode == "strict" and r is not None:
                    gate = r < 30.0 if call else r > 70.0
                elif mode == "counter_block" and r is not None:
                    gate = not (r > 70.0 if call else r < 30.0)
                if not gate:
                    blocked[f"{'call' if call else 'put'}_rsi_{r:.0f}"] += 1
                    continue
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(riskS.position_size(qt.premium, balance=broker.balance))
                if not (qty > 0 and broker.buy_option(c2, qty, qt.premium).filled):
                    pass
    w = sum(1 for t in trades if t > 0)
    n = len(trades)
    net = sum(trades)
    print(f"{label}: {n} trades net {net:+.2f} win% {100*w/max(n,1):.1f} "
          f"dd {max_dd*100:.2f} blocked {sum(blocked.values())}")
    if blocked:
        bk = sorted(blocked.items(), key=lambda x: -x[1])[:8]
        print("  blocked-sample:", bk)
    print("  pnl:", sorted(round(t, 2) for t in trades))
    return n, net


results = {}
n, net = run_pass("base", "base")
results["base"] = [n, net]
n, net = run_pass("strict_rsi30_70", "strict")
results["strict_rsi30_70"] = [n, net]
n, net = run_pass("counter_block", "counter_block")
results["counter_block"] = [n, net]

with open("/tmp/scan162_results.json", "w") as f:
    import json
    json.dump(results, f, indent=2)
print("STAGED /tmp/scan162_results.json:", results)

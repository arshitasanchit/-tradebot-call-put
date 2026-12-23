"""exp172 MICRO-CURL LOSS HUNTER — worker (1 chunk = 1 staged json).

Har trade ka poora micro-record:
  entry: hh:mm, gap% vs prev-day-close, last5-bar curl (U/D), last3 ret bps,
         bar range%, vol ratio vs prior-12, breadth fracs, loss_streak
  hold:  premium MFE%/MAE% vs entry, bars held
  exit:  reason, last3 premium curl bps, mfe_given_back (MFE - exit gain)
"""
import sys, os, json
ci = int(sys.argv[1])
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"/tmp/micro172_{ci:03d}.json"
if os.path.exists(OUT):
    print(f"chunk {ci:03d} SKIP", flush=True); sys.exit(0)
os.environ.setdefault("HARNESS_SPY_CSV", f"/tmp/era163_{ci:03d}.csv")
os.environ.setdefault("HARNESS_BREADTH_JSON", f"/tmp/era163_bj_{ci:03d}.json")
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, 'harness'))
from official_stack import RX, BASE, run_official  # noqa: F401

run_official(f"micro172_{ci:03d}", {})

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

s = SmartExitStrategy(cfg)
risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
        adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
        after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
        vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=0.5,
        chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
        dead_zone_mult=1.5, high_vol_mult=1.1,
        gas_ignite_mult=2.0, flash_sale_mult=2.0,
        monopoly_mult=1.0, ghost_mult=1.0, **RX)

window, day, prev_day_close = [], None, None
trades, cur = [], None
loss_streak = 0
broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")

for bar in bars:
    ts = naive(bar.timestamp)
    if day != ts.date():
        day = ts.date()
        risk.reset_day()
        prev_day_close = window[-1].close if window else None
    window.append(bar)
    broker.feed_bars(window)
    pos = broker.open_position()
    if pos:
        q = broker.get_option_premium(pos.contract)
        prem = q.premium
        if cur:
            g = (prem / cur["entry_prem"] - 1.0) * 100.0
            cur["mfe"] = max(cur["mfe"], g)
            cur["mae"] = min(cur["mae"], g)
            cur["bars_held"] += 1
            cur["prem_path"].append(round(g, 2))
        reason = s.should_exit(pos, window, prem)
        if reason:
            res = broker.sell_option(pos.contract, pos.qty)
            if res.filled:
                pnl = (res.premium - pos.entry_premium) * 100 * res.qty
                risk.record_trade_close(pnl)
                streak_before = loss_streak
                if pnl < 0:
                    loss_streak += 1
                else:
                    loss_streak = 0
                if cur:
                    path = cur.pop("prem_path")
                    last3 = path[-3:] if len(path) >= 3 else path
                    curl = "".join("U" if (last3[i+1] > last3[i]) else ("D" if (last3[i+1] < last3[i]) else "=")
                                   for i in range(len(last3) - 1)) if len(last3) > 1 else ""
                    cur["exit_gain"] = round((res.premium / pos.entry_premium - 1.0) * 100.0, 2)
                    cur["mfe_given_back"] = round(cur["mfe"] - cur["exit_gain"], 2)
                    cur["exit_prem_curl"] = curl
                rec = dict(cur)
                rec.update({"pnl": round(pnl, 2), "exit_reason": reason,
                            "exit_ts": str(ts), "loss_streak_before": streak_before})
                trades.append(rec)
                cur = None
    else:
        closed = window[:-1]
        c5 = closed[-6:-1]
        curl5 = "".join("U" if c5[i+1].close > c5[i].close else "D" for i in range(len(c5) - 1)) if len(c5) >= 2 else ""
        last3_bps = round((closed[-1].close / closed[-4].close - 1.0) * 10000, 1) if len(closed) >= 4 else 0.0
        rng_pct = round((closed[-1].high - closed[-1].low) / closed[-1].close * 100, 3) if closed else 0.0
        vols = [b.volume for b in closed[-13:-1]]
        vol_ratio = round(closed[-1].volume / (sum(vols) / len(vols)), 2) if vols and sum(vols) else 0.0
        gap_pct = round((bar.close / prev_day_close - 1.0) * 100, 2) if prev_day_close else None
        pf, nf = fracs_for(bar.timestamp)
        s.breadth_pos_frac = pf
        s.breadth_neg_frac = nf
        d = s.entry_signal(window)
        if d and risk.can_enter():
            c2 = broker.pick_contract("BT", d)
            qt = broker.get_option_premium(c2)
            qty = int(risk.position_size(qt.premium, balance=broker.balance))
            if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                cur = {"chunk": ci, "entry_ts": str(ts), "hhmm": ts.strftime("%H:%M"),
                       "dir": str(d), "entry_prem": qt.premium, "gap_pct": gap_pct,
                       "curl5": curl5, "last3_bps": last3_bps, "range_pct": rng_pct,
                       "vol_ratio": vol_ratio, "breadth_pos": round(pf, 3),
                       "breadth_neg": round(nf, 3), "loss_streak": loss_streak,
                       "mfe": 0.0, "mae": 0.0, "bars_held": 0,
                       "prem_path": []}

json.dump(trades, open(OUT, "w"))
print(f"chunk {ci:03d}: {len(trades)} trades -> {OUT}", flush=True)

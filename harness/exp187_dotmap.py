"""exp187 — DOT-MAP (har external factor ka button market pe; ek ek tinka).

Part A: 12 external buttons — START -> TRANSMISSION -> PROXY (harness me) -> STATUS.
Part B: OPEX-week gamma cycle quantify (3rd-Friday week vs normal) — baseline trades split
        + screen agar separation ho (bake bar: net bade + dd same -> 10y).
"""
import sys, os, json
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))

DOTMAP = [
 dict(f="1. Overnight global futures (GIFT Nifty, DAX, Nikkei)", start="Asia/Europe session close",
      connect="SPY open gap + first-hour flow", proxy="gap (prev_day_close)",
      status="BAKED (gap_dn_mult 2.0, gap_dn_boost_th)"),
 dict(f="2. Sector rotation (12 ETF breadth)", start="money sector-to-sector move",
      connect="index internals, SPY direction agreement", proxy="breadth_pos_frac (fracs_for)",
      status="BAKED (breadth_strong_mult 1.25, brweak blocks)"),
 dict(f="3. Rates (Treasury yields, Fed path)", start="FOMC/CPI/data prints",
      connect="discount rates -> equity multiple + sector rotation", proxy="event_days (macro dates)",
      status="PARTIAL (event_days baked; live yields = data-NA, FRED pending)"),
 dict(f="4. Dollar/FX (DXY)", start="Fed divergence, global risk",
      connect="multinationals earnings, commodities, EM flows", proxy="NONE",
      status="data-NA (exp106 precedent: DXY notes)"),
 dict(f="5. Commodities (oil/gold)", start="supply shocks, inflation trade",
      connect="inflation expectations -> rates -> equity", proxy="NONE",
      status="data-NA"),
 dict(f="6. News/macro calendar (FOMC, CPI, NFP)", start="scheduled prints",
      connect="vol expansion, gap, trend day", proxy="event_days + event_day_mult 1.5",
      status="BAKED"),
 dict(f="7. VIX/vol complex", start="option dealers hedge",
      connect="gamma imbalance -> intraday swings", proxy="premium sim (PaperBroker)",
      status="TESTED-REJECT (VIX>=15 boost dd -39.2)"),
 dict(f="8. Options gamma/expiry cycle", start="dealer hedging + monthly expiry",
      connect="pinning, OPEX-week flow, Friday unwind", proxy="gamma_expiry_weekdays=(4,) baked; OPEX-week = PART B abhi",
      status="PARTIAL -> exp187 Stage B"),
 dict(f="9. Session microstructure (open/lunch/close auctions)", start="exchange auction mechanics",
      connect="first-hour jerk, lunch calm, close imbalance", proxy="tod (exp183: 9h/15h jerkiest, 13-14h calm)",
      status="BAKED (block_call_after 13.5)"),
 dict(f="10. Algo/HFT flow (takers vs walls vs stops)", start="microstructure buttons",
      connect="vol clustering, push-fade, stop-runs", proxy="vol_ratio, stretch (exp183/184)",
      status="BAKED (vol_rising 2.0, dead_zone, high_vol gate)"),
 dict(f="11. Retail sentiment/fear-greed", start="social flow, FOMO",
      connect="volume spikes, late-session chases", proxy="NONE (direct)",
      status="data-NA (proxy vol_ratio indirectly)"),
 dict(f="12. Multi-day regime (trend/range weeks)", start="institutional accumulation cycles",
      connect="day-to-day drift, regime persistence", proxy="prev-day direction, ADX",
      status="TESTED-REJECT/INVERTED (trend family exp106/110/130/132)"),
]
print("PART A: DOT-MAP (12 external buttons)")
for d in DOTMAP:
    print(f"  {d['f']}\n    START: {d['start']} -> CONNECT: {d['connect']}\n    PROXY: {d['proxy']} | STATUS: {d['status']}")
json.dump(DOTMAP, open("/tmp/exp187_dotmap.json", "w"), indent=1)

# ---- Part B: OPEX-week quantification ----
import datetime as dt
from official_stack import RX, BASE, run_official  # noqa: E402
run_official()
from verify84b import bars, naive, fracs_for, EV_DAYS  # noqa: E402
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.broker.paper import PaperBroker


def third_fridays(dates):
    fs = {}
    for d in dates:
        if d.weekday() == 4:
            fs.setdefault((d.year, d.month), []).append(d)
    return {v[2] for v in fs.values() if len(v) >= 3}


d0 = naive(bars[0].timestamp).date()
opex_fris = third_fridays([d0 + dt.timedelta(days=i) for i in range((naive(bars[-1].timestamp).date() - d0).days + 1)])
opex_weeks = {f - dt.timedelta(days=k) for f in opex_fris for k in range(1, 5)}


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


def mk_strat(cfg):
    s = SmartExitStrategy(cfg)
    r = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
            adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
            after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
            vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
            chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
            dead_zone_mult=1.5, high_vol_mult=1.1,
            gas_ignite_mult=2.0, flash_sale_mult=2.0,
            monopoly_mult=1.0, ghost_mult=1.0, **RX)
    return s, r


def run_pass(label, opex_boost=None):
    s, risk = mk_strat(mk_cfg())
    window, day = [], None
    trades, boosted = [], 0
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
            in_opex_week = ts.date() in opex_weeks
            d = s.entry_signal(window)
            if d and risk.can_enter():
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if opex_boost and in_opex_week:
                    qty = max(1, int(qty * opex_boost))
                    boosted += 1
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    print(f"{label}: {len(trades)}t net {sum(trades):+.2f} win% {100*w/max(1,len(trades)):.1f} dd {max_dd*100:.2f} boosted {boosted}", flush=True)
    return trades


trades = run_pass("STAGE-B-BASE")
print(f"OPEX-week dates in window: {sorted(opex_weeks)}", flush=True)
res = dict(opex_weeks=[str(x) for x in sorted(opex_weeks)])
if opex_weeks:
    t2 = run_pass("OPEX-BOOST-125", 1.25)
    res["OPEX-BOOST-125"] = dict(trades=len(t2), net=round(sum(t2), 2))
json.dump(res, open("/tmp/exp187_opex.json", "w"), indent=1)
print("STAGED /tmp/exp187_opex.json", flush=True)
print("EXP187 DOT-MAP DONE", flush=True)

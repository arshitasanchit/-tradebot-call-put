"""MASTER ENGINE VERIFY HARNESS (verify84b) — repo-persisted copy.

Ye wahi /tmp/verify84b.py hai jo poora exp84+ era chala raha hai (sandbox
reset me /tmp wipe ho jaye to yahan se recover karo — byte-identical copy).

run() signature:
    run(label, box_th, ign_th, mult, fl_th=0.0, fl_mult=1.0, mp_th=0.0,
        mp_mult=1.0, gh_mult=1.0, riskx=None, **fx)

  box_th/ign_th/mult  = gas_box_th / ignite_vol_th / gas_ignite_mult
  fl_th/fl_mult       = flash_th / flash_sale_mult
  mp_th/mp_mult       = monop_th / monopoly_mult
  gh_mult             = ghost_mult
  riskx               = AdaptiveRiskManager overrides (SAB baked mults yahin
                        se jaate hain — file me koi mult hardcoded NAHI hai)
  fx                  = SmartExitConfig overrides (csd_lookback, doji_body_frac,
                        min_flags, bullseye_th, ...)

GOTCHAS (exp-era me do baar phansa):
  - bullseye_th=0.3 riskx/BASE me dena bhool gaye to stack silently revert
  - har full engine run ~35s; batch me max 3-4 runs per call
  - PaperBroker.balance buy ke BAAD ka balance hota hai (cost deducted) —
    risk calc ke liye pre-buy balance capture karo
  - direction.value LOWERCASE hai ("call"/"put")
  - _atr14 ko 15+ bars chahiye, warna None
  - data: /tmp/spy_60d_5m.csv + /tmp/breadth_5m.json chahiye
    (regenerate: harness/setup_data.py)
"""
import sys, json, bisect, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from datetime import datetime
from tradebot.backtest import load_bars_csv
from tradebot.broker.paper import PaperBroker
from tradebot.risk import AdaptiveRiskManager, RiskConfig
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy

try:
    bars = load_bars_csv(os.environ.get("HARNESS_SPY_CSV", "/tmp/spy_60d_5m.csv"))
except FileNotFoundError:
    raise SystemExit(
        "HARNESS DATA MISSING: /tmp/spy_60d_5m.csv nahi mila.\n"
        "Pehle data setup karo:  python harness/setup_data.py --from-repo\n"
        "(ya keys ho to: ALPACA_KEY_ID=... ALPACA_SECRET_KEY=... "
        "python harness/setup_data.py --fetch)\n"
        "(6mo/extended mode: HARNESS_SPY_CSV env se path override karo)")
EV_DAYS = ("2026-09-16", "2026-10-28", "2026-09-11", "2026-10-13", "2026-11-10",
           "2026-10-02", "2026-11-06", "2026-10-29", "2026-11-25")

def naive(dt):
    return dt if dt.tzinfo is None else dt.replace(tzinfo=None)

try:
    with open(os.environ.get("HARNESS_BREADTH_JSON", "/tmp/breadth_5m.json")) as f:
        breadth = json.load(f)
except FileNotFoundError:
    raise SystemExit(
        "HARNESS DATA MISSING: /tmp/breadth_5m.json nahi mila. "
        "python harness/setup_data.py --from-repo (ya --fetch) chalao.")
BREADTH = {}
# exp295: HARNESS_BREADTH_UTC=1 -> causal tz-fix (exp292 seekh: naive() ET-offset
# strip = ~5h hindsight skew; UTC conversion = ex-ante bp). Default OFF = legacy
# engine-faithful behavior byte-identical.
if os.environ.get("HARNESS_BREADTH_UTC") == "1":
    from datetime import timezone as _tz
    for s, closes in breadth.items():
        BREADTH[s] = {datetime.fromisoformat(t).astimezone(_tz.utc).replace(tzinfo=None): v for t, v in closes.items()}
else:
    for s, closes in breadth.items():
        BREADTH[s] = {naive(datetime.fromisoformat(t)): v for t, v in closes.items()}
syms = list(BREADTH.keys())
_SORTED = {s: sorted(BREADTH[s].keys()) for s in syms}

# BOOK3 EDIT-4: Tharp market-type regime series (optional)
REGIME = {}
if os.environ.get("HARNESS_MARKETTYPE_JSON"):
    with open(os.environ["HARNESS_MARKETTYPE_JSON"]) as _f:
        REGIME = json.load(_f)

if os.environ.get("HARNESS_LEV_SCALE_JSON"):
    with open(os.environ["HARNESS_LEV_SCALE_JSON"]) as _f:
        DAY_LEV_SCALE = json.load(_f)
else:
    DAY_LEV_SCALE = None

def fracs_for(ts):
    target = naive(ts)
    pos = neg = tot = 0
    for s in syms:
        st = _SORTED[s]
        m = BREADTH[s]
        i = bisect.bisect_right(st, target)
        if i < 4:
            continue
        ret = m[st[i-1]] / m[st[i-4]] - 1.0
        tot += 1
        if ret > 0.0003: pos += 1
        elif ret < -0.0003: neg += 1
    return (pos / tot, neg / tot) if tot else (None, None)

def load_vix_spikes(path=None):
    """exp214 BRIDGE: FRED VIXCLS prev-day-close spike map (causal — sirf kal ka
    close aaj use hota hai). nature214: spike-day entries dono-era -17.7bps avg
    (old -17.8 / new -17.6, n=1662, pos 34%). spike = prev-day VIX close jump >= +3.0"""
    p = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "fred_vixcls.csv")
    out, hist = {}, []
    try:
        with open(p) as f0:
            f0.readline()
            for line in f0:
                parts = line.strip().split(",")
                if len(parts) < 2 or len(parts[0]) < 8 or not parts[0][:4].isdigit():
                    continue
                v = parts[1].strip()
                if not v:
                    continue
                v = float(v)
                if hist:
                    out[parts[0]] = (v - hist[-1]) >= 3.0
                hist.append(v)
    except Exception:
        return {}
    return out

def bookscore_score(dy, ts, bar, window, day_pos, hi20, boxprev, pdhlc, day_hilo):
    """exp211/212 BAKE #38: 12-indicator composite (nature211: score<=-2 both-era -1.4bps,
    LOO 11/11 robust). Bleed-prone entry detector (exp172 DNA). Causal, no lookahead."""
    px, h, l, c = bar.close, bar.high, bar.low, bar.close
    m, wd = ts.month, ts.weekday()
    score = 0
    if m == 1:
        score += 1
    if wd == 0:
        score += 1
    if 4 <= m <= 6:
        score += 1
    if m >= 10:
        score -= 1
    if wd == 1:
        score -= 1
    if len(window) >= 13:
        wb = window[-13:-1]
        whi = max(b.high for b in wb)
        wlo = min(b.low for b in wb)
        if (h > whi and c < whi) or (l < wlo and c > wlo):
            score += 1
    if len(window) >= 15:
        cls = [b.close for b in window[-15:-1]]
        gs, ls = [], []
        for x in range(1, len(cls)):
            ch = cls[x] - cls[x - 1]
            (gs if ch > 0 else ls).append(abs(ch))
        ag = sum(gs) / len(gs) if gs else 0.0
        al = sum(ls) / len(ls) if ls else 0.0
        rsi = 100.0 - 100.0 / (1.0 + ag / al) if al > 0 else 100.0
        if rsi <= 30 or rsi >= 70:
            score -= 1
    bp = boxprev.get(dy)
    if bp and (h > bp[0] or l < bp[1]):
        score += 1
    pd = pdhlc.get(dy)
    if pd:
        R = pd[0] - pd[1]
        if R > 0 and abs(px - (pd[2] + R * 1.1 / 4.0)) / px <= 0.001:
            score -= 1
    k = day_pos.get(dy, -1)
    if k >= 20:
        ddp = (hi20[dy] - px) / hi20[dy] * 100.0
        if 3.0 < ddp <= 7.0:
            score -= 1
    dh = day_hilo.get(dy)
    if dh and dh[0] > dh[1]:
        if (px - dh[1]) / (dh[0] - dh[1]) <= 0.3:
            score -= 1
    return score


def run(label, box_th, ign_th, mult, fl_th=0.0, fl_mult=1.0, mp_th=0.0, mp_mult=1.0, gh_mult=1.0, riskx=None, **fx):
    defaults = dict(trend_adx_min=20.0, trend_require_macd=True, skip_first_bar=True,
                          tp_pct=9.0, time_stop_bars=18, rsi_block_hi=75.0, rsi_block_lo=25.0,
                          entry_vol_dead_zone=(0.8, 1.0), entry_gap_dip_zone=(-0.5, -0.2),
                          block_sweep_fades=True, event_days=EV_DAYS,
                          dead_zone_vap=0.15, high_vol_range_pct=0.011, round_dist_atr=0.5,
                          stop_loss_pct=27.0, block_call_after=13.5, min_truth_score=3,
                          gamma_expiry_weekdays=(), tight_cross_sep=0.092,
                          gas_box_th=box_th, ignite_vol_th=ign_th, gap_dn_boost_th=-4.567, crowd_rush_th=1.386, flash_th=fl_th, monop_th=mp_th, ghost_vol_th=0.8, ghost_rng_th=1.2)
    defaults.update(fx)
    bookscore_on = bool(defaults.pop("bookscore_block", False))
    vix_on = bool(defaults.pop("vix_block", False))
    vix_days = load_vix_spikes() if vix_on else {}
    bs_ctx = None
    if bookscore_on:
        day_hilo, day_box, days_b, day_close = {}, {}, [], {}
        for b0 in bars:
            db = naive(b0.timestamp).strftime("%Y-%m-%d")
            if db not in day_hilo:
                day_hilo[db] = [b0.high, b0.low]
                day_box[db] = []
                days_b.append(db)
            dh0 = day_hilo[db]
            if b0.high > dh0[0]:
                dh0[0] = b0.high
            if b0.low < dh0[1]:
                dh0[1] = b0.low
            day_close[db] = b0.close
            bx0 = day_box[db]
            bx0.append((b0.high, b0.low))
            if len(bx0) > 24:
                bx0.pop(0)
        day_pos = {d0: i0 for i0, d0 in enumerate(days_b)}
        hi20, boxprev, pdhlc = {}, {}, {}
        for i0, d0 in enumerate(days_b):
            if i0 >= 20:
                hi20[d0] = max(day_hilo[days_b[m0]][0] for m0 in range(i0 - 20, i0))
            if i0 >= 1:
                p0 = days_b[i0 - 1]
                pdhlc[d0] = (day_hilo[p0][0], day_hilo[p0][1], day_close[p0])
                bx0 = day_box[p0]
                if len(bx0) >= 12:
                    boxprev[d0] = (max(x0[0] for x0 in bx0), min(x0[1] for x0 in bx0))
        bs_ctx = (day_pos, hi20, boxprev, pdhlc, day_hilo)
    if isinstance(defaults.get("market_type_allow"), list):
        defaults["market_type_allow"] = tuple(defaults["market_type_allow"])
    cfg = SmartExitConfig(**defaults)
    strat = SmartExitStrategy(cfg)
    risk = AdaptiveRiskManager(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), strat,
                               adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                               after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                               vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
                               chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                               dead_zone_mult=1.5, high_vol_mult=1.1,
                               gas_ignite_mult=mult, flash_sale_mult=fl_mult, monopoly_mult=mp_mult, ghost_mult=gh_mult, **(riskx or {}))
    window, day = [], None
    trades = []
    hit = 0
    pos_accum = 0.0  # BOOK scale-out: partial profits accumulator
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT", day_lev_scale=DAY_LEV_SCALE)
    for bar in bars:
        ts = naive(bar.timestamp)
        if day != ts.date():
            day = ts.date()
            risk.reset_day()
            # BOOK3 EDIT-4: aaj ka Tharp market-type strategy ko batao
            strat.market_type_today = REGIME.get(str(day), "")
        window.append(bar)
        broker.feed_bars(window)
        pos = broker.open_position()
        if pos:
            q = broker.get_option_premium(pos.contract)
            # BOOK (Trading in the Zone p135-136): scale-out thirds + risk-free stop
            so = float(getattr(getattr(strat, "config", None), "scaleout_gain_pct", 0.0) or 0.0)
            if (so > 0 and not pos.scaled_out and pos.qty >= 3
                    and q.premium >= pos.entry_premium * (1 + so)):
                part = max(1, pos.qty // 3)
                res_p = broker.sell_option(pos.contract, part, partial=True)
                if res_p.filled:
                    p_pnl = (res_p.premium - pos.entry_premium) * 100 * part
                    pos_accum += p_pnl
                    equity += p_pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    pos.scaled_out = True
                    pos.stop_premium = pos.entry_premium  # risk-free opportunity
            reason = None
            if pos.scaled_out and pos.stop_premium and q.premium <= pos.stop_premium:
                reason = "scaleout_breakeven"
            if not reason:
                reason = strat.should_exit(pos, window, q.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = pos_accum + (res.premium - pos.entry_premium) * 100 * res.qty
                    risk.record_trade_close(pnl)
                    equity += pnl
                    peak = max(peak, equity)
                    max_dd = min(max_dd, (equity - peak) / peak * 100)
                    trades.append(pnl)
                    pos_accum = 0.0
        else:
            pf, nf = fracs_for(bar.timestamp)
            strat.breadth_pos_frac = pf
            strat.breadth_neg_frac = nf
            d = strat.entry_signal(window)
            if d and risk.can_enter():
                if bookscore_on:
                    dyb = ts.strftime("%Y-%m-%d")
                    if bookscore_score(dyb, ts, bar, window, *bs_ctx) <= -2:
                        continue
                if vix_on:
                    dyv = ts.strftime("%Y-%m-%d")
                    if vix_days.get(dyv):
                        continue
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                    pos_accum = 0.0  # naya position — partial accumulator reset
                    if strat.flash_sale or strat.monopoly:
                        hit += 1
    w = sum(1 for t in trades if t > 0)
    print(f"{label}: {len(trades)} trades net {sum(trades):+.2f} win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f} boosted {hit}")

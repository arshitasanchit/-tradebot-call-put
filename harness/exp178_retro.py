"""exp178 — RETRO AUDIT (RULE #10 ROOT-CAUSE + RULE #11 SEEKH-APPLY full round).

Part A: purani attached chat (exp1-exp156 era) + repo records se MASTER RETRO TABLE
        — har fail-line ko core bucket me classify (no-edge / already-optimal /
        wrong-direction / dd-explosion-thin-edge / inverted-lesson / data-NA /
        knife-edge-overfit), har seekh ka applied-status.
Part B: 2 genuinely UN-APPLIED inverted seekhs (Rule #11 targets) ke boost screens:
  INV-A Stochastic/StochRSI %K>80  boost 1.25  (chat: K>80 = 70% WR zone)
  INV-B Bollinger %B>1             boost 1.25  (chat: %B>1 = 61.5% WR zone)
  INV-ALL dono ek saath (interaction check, bake-bar rule #5)
Rule: official passer -> 10y 120-chunk verify -> bake tabhi net bade + dd same.
"""
import sys, os, json, re
from collections import defaultdict

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _REPO)
sys.path.insert(0, os.path.join(_REPO, 'harness'))

CHAT = "/mnt/vibefs/uploads/8ee97015-3073-4c57-b73b-61d593e4c00c/tTWiB2zj-1.txt"

# ---------------- Part A: master retro table ----------------
FAIL_BUCKETS = [
    ("dd-explosion-thin-edge", ["dd blow", "dd explode", "net badha par dd", "wr par net collapse",
                                 "spectacular wr", "leverage, edge nahi", "monster", "boosting monster"]),
    ("inverted-lesson", ["invert", "ulta socho", "contrarian", "reverse psychology"]),
    ("knife-edge-overfit", ["curve-fit", "overfit", "knife", "fragile", "delta noise", "noise nikla",
                            "raw-signal", "raw-curl"]),
    ("data-NA", ["data na", "math.random", "fake", "n<3", "n=0", "no-op", "0 blocked", "window me nahi"]),
    ("wrong-direction", ["wrong direction", "direction-galat", "cooldown", "galat direction"]),
    ("already-optimal", ["already", "proven-optimal", "captured", "composite-optimal", "pehle se"]),
    ("no-edge", ["kuch nahi badhaya", "kuch nahi badha", "bekaar", "flat", "thoda kam", "kuch nahi"]),
]

SEEKH_APPLIED = [
    ("baked-with-proof", ["bake", "baked", "BAKE"]),
    ("watchlist", ["watchlist"]),
    ("closed-forever", ["closed", "band ho gaya", "dead-end", "kabhi kaam nahi"]),
    ("applied-block", ["block", "reject"]),
]

def classify(text, buckets):
    t = text.lower()
    for name, kws in buckets:
        if any(k in t for k in kws):
            return name
    return "unknown-core"

retro = {"fail_lines": defaultdict(int), "fail_unknown": [], "seekh_status": defaultdict(int),
         "seekh_unknown": [], "config_reject_blocks": 0}

if os.path.exists(CHAT):
    with open(CHAT, errors="ignore") as f:
        for ln in f:
            s = ln.strip()
            if len(s) < 12:
                continue
            if ("\u274c" in s or "REJECT" in s or "FAIL" in s) and len(s) < 400:
                b = classify(s, FAIL_BUCKETS)
                retro["fail_lines"][b] += 1
                if b == "unknown-core" and len(retro["fail_unknown"]) < 40:
                    retro["fail_unknown"].append(s[:180])
            low = s.lower()
            if ("seekh" in low or "learning" in low or "inverted" in low) and len(s) < 400:
                st = classify(s, SEEKH_APPLIED)
                retro["seekh_status"][st] += 1
                if st == "unknown-core" and len(retro["seekh_unknown"]) < 40:
                    retro["seekh_unknown"].append(s[:180])

with open(os.path.join(_REPO, "config.example.yaml"), errors="ignore") as f:
    retro["config_reject_blocks"] = f.read().count("REJECT")

retro["fail_lines"] = dict(retro["fail_lines"])
retro["seekh_status"] = dict(retro["seekh_status"])
print("=" * 80)
print("PART A: MASTER RETRO TABLE (chat + repo scan)")
print(f"config REJECT blocks: {retro['config_reject_blocks']}")
for b, n in sorted(retro["fail_lines"].items(), key=lambda x: -x[1]):
    print(f"  {n:4d}  FAIL[{b}]")
for b, n in sorted(retro["seekh_status"].items(), key=lambda x: -x[1]):
    print(f"  {n:4d}  SEEKH[{b}]")
print(f"unknown-core fails: {len(retro['fail_unknown'])} (sample below)")
for s in retro["fail_unknown"][:10]:
    print("   ?", s)
json.dump(retro, open("/tmp/exp178_retro_table.json", "w"), indent=1)
print("STAGED /tmp/exp178_retro_table.json", flush=True)

# ---------------- Part B: INV-A / INV-B boost screens ----------------
from official_stack import RX, BASE, run_official  # noqa: E402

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


class InvBoostRisk(AdaptiveRiskManager):
    boost = None

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        b = self.boost or {}
        st = self._strategy
        if b.get('inv_a') and getattr(st, 'exp_inv_a', False):
            base = max(1, int(base * b['inv_a']))
        if b.get('inv_b') and getattr(st, 'exp_inv_b', False):
            base = max(1, int(base * b['inv_b']))
        return base


def mk_strat(cfg, boost=None):
    s = SmartExitStrategy(cfg)
    r = InvBoostRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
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
            k, _dk = s._stoch_rsi_state([b.close for b in window])
            s.exp_inv_a = k is not None and k > 80.0
            cl = [b.close for b in window[-20:]]
            if len(cl) >= 20:
                sma = sum(cl) / 20.0
                var = sum((c - sma) ** 2 for c in cl) / 20.0
                sd = var ** 0.5
                up, lo_ = sma + 2 * sd, sma - 2 * sd
                s.exp_inv_b = up > lo_ and cl[-1] > up
            else:
                s.exp_inv_b = False
            d = s.entry_signal(window)
            if d and risk.can_enter():
                if boost and ((getattr(s, 'exp_inv_a', False) and boost.get('inv_a'))
                              or (getattr(s, 'exp_inv_b', False) and boost.get('inv_b'))):
                    boosted += 1
                c2 = broker.pick_contract("BT", d)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0:
                    broker.buy_option(c2, qty, qt.premium)
    w = sum(1 for t in trades if t > 0)
    n_ = len(trades)
    net = sum(trades)
    print(f"{label}: {n_} trades net {net:+.2f} win% {100*w/max(n_,1):.1f} dd {max_dd*100:.2f} boosted {boosted}", flush=True)
    return [n_, net, max_dd * 100, boosted]


res = {}
res["NEW-BASE"] = run_pass("NEW-BASE")
res["INV-A-STOCHK80-125"] = run_pass("INV-A-STOCHK80-125", {"inv_a": 1.25})
res["INV-B-BOLLBGT1-125"] = run_pass("INV-B-BOLLBGT1-125", {"inv_b": 1.25})
res["INV-ALL-125"] = run_pass("INV-ALL-125", {"inv_a": 1.25, "inv_b": 1.25})

json.dump(res, open("/tmp/exp178_retro_results.json", "w"), indent=1)
print("STAGED /tmp/exp178_retro_results.json", flush=True)
print("EXP178 RETRO AUDIT DONE", flush=True)

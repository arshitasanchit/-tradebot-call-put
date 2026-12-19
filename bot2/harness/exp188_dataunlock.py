"""exp188 DATA-UNLOCK — 3 data-NA external buttons ka data mila (Yahoo chart API keyless).

Series (10y daily, Yahoo): DXY (DX-Y.NYB), OIL (CL=F), GOLD (GC=F), TNX 10y-yield (^TNX), VIX (^VIX).
Files: /tmp/exp188/{DXY,OIL,GOLD,TNX,VIX}_10y.json = [[epoch, o, h, l, c], ...]

Stage-A (instrument): 10y per-trade history (/tmp/micro172_*.json, 823t) x factor-day states.
  Har factor ke state-buckets me engine trades ka avg pnl / win% — kaunsa external button
  din kab market ka boss banta hai (God's-eye join).
Stage-B (screens): direction Stage-A se — edge-bucket -> boost 1.5, poison-bucket -> pocket-block + brake 0.5.
  Official 60d stack par, baseline EXACT reproduce zaroori.
Stage-C (10y verify): sirf official passer, 120 chunks PAR=8 resume-safe (bake bar).

Anti-stuck: script itself backgroundable, har stage JSON me staged.
"""
import os, sys, json, glob, time, re, subprocess, bisect
from datetime import datetime, timezone
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "harness"))
from official_stack import RX, BASE  # noqa: E402
from verify84b import bars, naive, fracs_for, EV_DAYS  # noqa: E402
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy  # noqa: E402
from tradebot.risk import AdaptiveRiskManager, RiskConfig  # noqa: E402
from tradebot.broker.paper import PaperBroker  # noqa: E402

SERIES = ["DXY", "OIL", "GOLD", "TNX", "VIX"]
OUT = "/tmp/exp188"


def load_series(name):
    rows = json.load(open(f"{OUT}/{name}_10y.json"))
    d = {}
    prev_c = None
    for t, o, h, l, c in rows:
        day = datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d")
        if prev_c is not None and prev_c:
            d[day] = dict(gap=(o / prev_c - 1.0) * 100.0, chg=(c / prev_c - 1.0) * 100.0, close=c)
        prev_c = c
    return d


def load_trades():
    trades = []
    for p in sorted(glob.glob("/tmp/micro172_*.json")):
        for t in json.load(open(p)):
            trades.append(dict(day=t["entry_ts"][:10], pnl=t["pnl"], dir=t.get("dir", "")))
    return trades


def pct_split(vals, lo_q=0.2, hi_q=0.8):
    s = sorted(vals)
    def q(p):
        return s[min(len(s) - 1, int(p * len(s)))]
    return q(lo_q), q(hi_q)


def bucket_stat(trades, keyfn):
    b = defaultdict(list)
    for t in trades:
        k = keyfn(t)
        if k:
            b[k].append(t["pnl"])
    out = {}
    for k, v in b.items():
        out[k] = dict(n=len(v), sum=round(sum(v), 2), avg=round(sum(v) / len(v), 2),
                      win=round(100.0 * sum(1 for x in v if x > 0) / len(v), 1))
    return out


def stage_a():
    F = {s: load_series(s) for s in SERIES}
    trades = load_trades()
    res = {"n_trades": len(trades), "factors": {}}

    # thresholds data se (percentile split — knife-edge avoid, wide buckets)
    for s in SERIES:
        gaps = [v["gap"] for v in F[s].values()]
        chgs = [v["chg"] for v in F[s].values()]
        glo, ghi = pct_split([abs(g) for g in gaps], 0.5, 0.9)
        flo, fhi = pct_split([abs(c) for c in chgs], 0.5, 0.9)
        res["factors"][s] = dict(gap_lo=round(glo, 3), gap_hi=round(ghi, 3),
                                 chg_lo=round(flo, 3), chg_hi=round(fhi, 3))

    def fget(s, day):
        return F[s].get(day)

    for s in SERIES:
        glo = res["factors"][s]["gap_lo"]
        ghi = res["factors"][s]["gap_hi"]

        def gapkey(t, s=s, glo=glo, ghi=ghi):
            v = fget(s, t["day"])
            if not v:
                return None
            if v["gap"] <= -glo:
                return "gap_dn"
            if v["gap"] >= ghi:
                return "gap_up"
            return "calm"

        flo = res["factors"][s]["chg_lo"]
        fhi = res["factors"][s]["chg_hi"]

        def chgkey(t, s=s, flo=flo, fhi=fhi):
            v = fget(s, t["day"])
            if not v:
                return None
            if v["chg"] <= -flo:
                return "chg_dn"
            if v["chg"] >= fhi:
                return "chg_up"
            return "calm"

        res["factors"][s]["gap_buckets"] = bucket_stat(trades, gapkey)
        res["factors"][s]["chg_buckets"] = bucket_stat(trades, chgkey)

    # VIX level + direction split (call vs put quality per bucket)
    vlo, vhi = 16.0, 22.0
    res["factors"]["VIX"]["level_buckets"] = bucket_stat(
        trades, lambda t: (lambda v: ("lo" if v["close"] < vlo else "hi" if v["close"] > vhi else "mid") if v else None)(fget("VIX", t["day"])))

    for s in SERIES:
        glo = res["factors"][s]["gap_lo"]
        ghi = res["factors"][s]["gap_hi"]
        res["factors"][s]["gap_by_dir"] = {}
        for d in ("call", "put"):
            res["factors"][s]["gap_by_dir"][d] = bucket_stat(
                [t for t in trades if t["dir"] == d],
                lambda t, s=s, glo=glo, ghi=ghi: (lambda v: ("gap_dn" if v["gap"] <= -glo else "gap_up" if v["gap"] >= ghi else "calm") if v else None)(fget(s, t["day"])))

    json.dump(res, open(f"{OUT}/stageA.json", "w"), indent=1)
    print("=== STAGE-A GOD'S-EYE JOIN ===", flush=True)
    print(f"trades: {len(trades)}", flush=True)
    for s in SERIES:
        print(f"--- {s} (gap th lo {res['factors'][s]['gap_lo']} hi {res['factors'][s]['gap_hi']}, chg th lo {res['factors'][s]['chg_lo']} hi {res['factors'][s]['chg_hi']})", flush=True)
        for bk, st in res["factors"][s]["gap_buckets"].items():
            print(f"  gap {bk:7s} n={st['n']:3d} avg {st['avg']:+8.2f} win {st['win']}%", flush=True)
        for bk, st in res["factors"][s]["chg_buckets"].items():
            print(f"  chg {bk:7s} n={st['n']:3d} avg {st['avg']:+8.2f} win {st['win']}%", flush=True)
    for bk, st in res["factors"]["VIX"]["level_buckets"].items():
        print(f"  VIX lvl {bk:4s} n={st['n']:3d} avg {st['avg']:+8.2f} win {st['win']}%", flush=True)
    print("STAGED", f"{OUT}/stageA.json", flush=True)
    print("STAGE-A DONE", flush=True)
    return res


# ---------------- Stage-B: official screens ----------------

def official_days():
    ds = sorted({naive(b.timestamp).strftime("%Y-%m-%d") for b in bars})
    return ds


def build_states(days, A):
    """Har official day ke liye factor state dict (causal: day ke gap/chg us din ke liye)."""
    F = {s: load_series(s) for s in SERIES}
    st = {}
    for d in days:
        st[d] = {}
        for s in SERIES:
            v = F[s].get(d)
            if not v:
                st[d][s] = None
                continue
            glo, ghi = A["factors"][s]["gap_lo"], A["factors"][s]["gap_hi"]
            flo, fhi = A["factors"][s]["chg_lo"], A["factors"][s]["chg_hi"]
            st[d][s] = dict(gap=("gap_dn" if v["gap"] <= -glo else "gap_up" if v["gap"] >= ghi else "calm"),
                            chg=("chg_dn" if v["chg"] <= -flo else "chg_up" if v["chg"] >= fhi else "calm"),
                            close=v["close"])
    return st


CAND = []  # (name, factor, bucket, mode) mode in boost1.5/brake0.5/block


def pick_candidates(A, days, states):
    cands = []
    for s in SERIES:
        for kind in ("gap", "chg"):
            gb = A["factors"][s][f"{kind}_buckets"]
            base_avg = gb.get("calm", {}).get("avg", 0.0)
            for bk in (f"{kind}_dn", f"{kind}_up"):
                st = gb.get(bk)
                if not st or st["n"] < 25:
                    continue
                sep = st["avg"] - base_avg
                if abs(sep) < 35:
                    continue
                ndays = sum(1 for d in days if states[d][s] and states[d][s][kind] == bk)
                if ndays < 2:
                    continue
                if sep > 0:
                    cands.append((f"{s}_{bk}_boost1.5", s, bk, "boost1.5"))
                else:
                    cands.append((f"{s}_{bk}_block", s, bk, "block"))
                    cands.append((f"{s}_{bk}_brake0.5", s, bk, "brake0.5"))
    return cands


def state_match(states, day, factor, bucket):
    v = states.get(day, {}).get(factor)
    if not v:
        return False
    if bucket.startswith("lvl_"):
        lvl = float(bucket.split("_")[1])
        return v["close"] < lvl if bucket == "lvl_lo" else v["close"] > lvl
    return v["gap"] == bucket


class FactorRisk(AdaptiveRiskManager):
    """Day-keyed external-factor mult/block — verify84b loop me day set hota hai."""
    day_tag = None
    factor_mode = None

    def position_size(self, premium, balance=None):
        base = super().position_size(premium, balance=balance)
        if self.factor_mode and self.day_tag:
            name, factor, bucket, mode = self.factor_mode
            if state_match(CUR_STATES, self.day_tag, factor, bucket) and mode == "boost1.5":
                return max(1, int(base * 1.5))
            if state_match(CUR_STATES, self.day_tag, factor, bucket) and mode == "brake0.5":
                return max(1, int(base * 0.5))
        return base

    def can_enter(self):
        if self.factor_mode and self.day_tag:
            name, factor, bucket, mode = self.factor_mode
            if mode == "block" and state_match(CUR_STATES, self.day_tag, factor, bucket):
                return False
        return super().can_enter()


CUR_STATES = {}


def run_variant(label, factor_mode=None, states=None):
    global CUR_STATES
    CUR_STATES = states or {}
    FactorRisk.factor_mode = factor_mode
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
    cfg = SmartExitConfig(**{**d, **BASE})
    s = SmartExitStrategy(cfg)
    risk = FactorRisk(RiskConfig(capital=10000.0, daily_loss_cap_pct=5.0), s,
                      adx_lo_th=25.0, adx_hi_th=30.0, lo_mult=0.5, hi_mult=2.0,
                      after_loss_mult=1.5, event_day_mult=1.5, vol_rising_mult=2.0,
                      vol_dry_mult=0.5, or_break_mult=1.5, range_middle_mult=1.0,
                      chop_mult=1.25, bos_mult=1.5, breadth_strong_mult=1.25,
                      dead_zone_mult=1.5, high_vol_mult=1.1,
                      gas_ignite_mult=2.0, flash_sale_mult=2.0,
                      monopoly_mult=1.0, ghost_mult=1.0, **RX)
    broker = PaperBroker(starting_balance=10000.0, leverage_proxy=8.0, underlying="BT")
    window, day, prev_day_close = [], None, None
    trades, boosted = [], 0
    peak, equity, max_dd = 10000.0, 10000.0, 0.0
    for bar in bars:
        ts = naive(bar.timestamp)
        if day != ts.date():
            if window:
                prev_day_close = window[-1].close
            day = ts.date()
            risk.day_tag = day.strftime("%Y-%m-%d")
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
            dd = s.entry_signal(window)
            if dd and risk.can_enter():
                c2 = broker.pick_contract("BT", dd)
                qt = broker.get_option_premium(c2)
                qty = int(risk.position_size(qt.premium, balance=broker.balance))
                if qty > 0 and broker.buy_option(c2, qty, qt.premium).filled:
                    if s.flash_sale or s.monopoly:
                        boosted += 1
    w = sum(1 for t in trades if t > 0)
    line = (f"{label}: {len(trades)} trades net {sum(trades):+.2f} "
            f"win% {100*w/max(len(trades),1):.1f} dd {max_dd*100:.2f} boosted {boosted}")
    print(line, flush=True)
    return line, len(trades), round(sum(trades), 2), round(max_dd * 100, 2)


def stage_b(A):
    print("=== STAGE-B OFFICIAL SCREENS ===", flush=True)
    days = official_days()
    states = build_states(days, A)
    json.dump({d: {s: (v if not v else {k: v[k] for k in v}) for s, v in states[d].items()} for d in days},
              open(f"{OUT}/official_states.json", "w"), indent=1)
    base_line, _, _, _ = run_variant("exp188base", None, states)
    m = re.match(r".*net ([+-][\d.]+) win% ([\d.]+) dd ([+-][\d.]+)", base_line)
    if not m or abs(float(m.group(1)) - 5897.63) > 1.0:
        print(f"BASELINE MISMATCH: {base_line} — STOP (expected +5897.63/72.0/-17.19)", flush=True)
        print("STAGE-B DONE (mismatch)", flush=True)
        return
    cands = pick_candidates(A, days, states)
    print(f"candidates: {[c[0] for c in cands]}", flush=True)
    results = {"baseline": base_line, "screens": {}}
    for name, factor, bucket, mode in cands:
        line, nt, net, dd = run_variant(name, (name, factor, bucket, mode), states)
        results["screens"][name] = dict(line=line, net=net, dd=dd)
        json.dump(results, open(f"{OUT}/stageB.json", "w"), indent=1)
    json.dump(results, open(f"{OUT}/stageB.json", "w"), indent=1)
    print("STAGED", f"{OUT}/stageB.json", flush=True)
    print("STAGE-B DONE", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    A = stage_a()
    stage_b(A)
    print(f"EXP188 DATA-UNLOCK DONE in {time.time()-t0:.0f}s", flush=True)

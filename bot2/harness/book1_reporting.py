"""BOOK MANTRA reporting cells (q15/q16/q18) — reporting-only, NO engine surgery.

q15 (Sinclair p56/p214 family): dd-duration + stat-drift metrics from trade log.
q16 (Ch9 SR statistics, Lo): SR sampling-error context — never rank single-run SR bare.
q18 (Ch9): Hurst h on equity-curve sequence; h>0.5 = persistence worth leveraging.

Usage:
    python3 harness/book1_reporting.py [trade_log_json]
    (default: /tmp/book1_report_base.json produced by run_local('book1_report', {}, log_trades=True))
Writes harness/data/book1_sinclair/reporting_metrics.json
"""
import json, math, os, sys

BASELINE = dict(trades=101, net=6203.68, win=59.4, dd=-217.42)  # official reference


def load_trades(path):
    d = json.load(open(path))
    tl = d.get("trade_log") or []
    return d, tl


def dd_duration(trades):
    """Max underwater length on the trade-index equity curve (q15).
    Returns (max_stale_trades, max_stale_days_approx, longest_peak_to_recovery)."""
    eq, peak, stale_max, stale_days_max, pt, pc = 0.0, 0.0, 0, 0, 0, None
    last_ts = None
    for i, t in enumerate(trades):
        eq += t["pnl"]
        if eq >= peak:
            peak, stale, pt = eq, 0, i
        else:
            stale = i - pt
            stale_max = max(stale_max, stale)
            d = int((t["ts"] or "20000101")[:4] + (t["ts"] or "0000")[5:7]) if t.get("ts") else 0
    # day-approx version: gap in calendar days between new-peak timestamps
    import datetime as dt
    peak, pt_ts, day_max = 0.0, None, 0
    for t in trades:
        eq += t["pnl"]
        ts = t.get("ts")
        try:
            cur = dt.date.fromisoformat(ts)
        except Exception:
            cur = None
        if eq >= peak:
            peak, pt_ts = eq, cur
        elif pt_ts and cur:
            day_max = max(day_max, (cur - pt_ts).days)
    return stale_max, day_max


def stat_drift(trades):
    """First-half vs second-half win% and avg-loss drift (q15 degradation early-warning)."""
    h = len(trades) // 2
    out = {}
    for name, seg in (("h1", trades[:h]), ("h2", trades[h:])):
        w = sum(1 for t in seg if t["pnl"] > 0)
        losses = [t["pnl"] for t in seg if t["pnl"] <= 0]
        out[name] = dict(
            n=len(seg), win_pct=round(100.0 * w / max(len(seg), 1), 1),
            avg_loss=round(sum(losses) / len(losses), 2) if losses else 0.0,
            net=round(sum(t["pnl"] for t in seg), 2))
    return out


def sr_sampling_error(trades):
    """Per-trade SR + SE = sqrt((1 + 0.5*SR^2)/N)  (q16, Lo/Ch9 9.2)."""
    xs = [t["pnl"] for t in trades]
    n = len(xs)
    m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / n)
    sr = m / sd if sd else 0.0
    se = math.sqrt((1 + 0.5 * sr * sr) / n)
    return dict(n=n, sr_pertrade=round(sr, 4), se_pertrade=round(se, 4),
                sr_minus_2se=round(sr - 2 * se, 4),
                note="SR-2SE > 0 => edge statistically distinguishable from zero at ~95%")


def hurst(xs, min_chunk=8):
    """Rescaled-range Hurst exponent over the sequence (q18)."""
    xs = list(xs)
    n = len(xs)
    if n < 4 * min_chunk:
        return None
    m = sum(xs) / n
    devs = [x - m for x in xs]
    cum, acc = 0.0, []
    for d in devs:
        cum += d
        acc.append(cum)
    srns, sizes = [], []
    size = n // 4
    while size >= min_chunk:
        chunks = [acc[i * size:(i + 1) * size] for i in range(len(acc) // size)]
        srs = []
        for ci, c in enumerate(chunks):
            seg = xs[ci * size:(ci + 1) * size]
            mu = sum(seg) / size
            devs2 = [x - mu for x in seg]
            s = math.sqrt(sum(d * d for d in devs2) / size)
            r = max(c) - min(c)
            if s > 0:
                srs.append(math.log10(r / s))
        if srs:
            srns.append(sum(srs) / len(srs))
            sizes.append(math.log10(size))
        size //= 2
    if len(sizes) < 2:
        return None
    mx, my = sum(sizes) / len(sizes), sum(srns) / len(srns)
    num = sum((a - mx) * (b - my) for a, b in zip(sizes, srns))
    den = sum((a - mx) ** 2 for a in sizes)
    return round(num / den, 4) if den else None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/book1_report_base.json"
    d, tl = load_trades(path)
    xs = [t["pnl"] for t in tl]
    stale_trades, stale_days = dd_duration(tl)
    out = dict(
        source_run=dict(trades=d["trades"], net=d["net"], win=d["win"], dd=d["dd"],
                        baseline_match=d["trades"] == BASELINE["trades"] and d["net"] == BASELINE["net"]),
        q15_dd_duration=dict(max_underwater_trades=stale_trades, max_underwater_cal_days=stale_days,
                             note="trade-index + calendar-day approx from trade ts; per-module split needs richer log (deferred)"),
        q15_stat_drift=stat_drift(tl),
        q16_sr_context=sr_sampling_error(tl),
        q18_hurst=dict(h=hurst(xs),
                       note="R/S on per-trade P/L sequence; trade-index not calendar time; h>0.5 = persistence"),
        q22_effective_leverage=dict(
            status="PENDING-RICHER-LOG",
            note="trade_log lacks qty/notional/premium -> lambda + drag 0.5*lambda*(lambda-1)*sigma^2*tau needs worker log extension (engine-adjacent, deferred with user go)"),
        rule_refs="BOOK MANTRA q15/q16/q18 reporting-only; q17 streak-size-increase FORBIDDEN codified in AGENTS.md 2b; q20 audit: streak_mult exists (tradebot/risk.py:195) but inactive (default 1.0, harness never overrides)")
    dst = os.path.join(os.path.dirname(__file__), "data/book1_sinclair/reporting_metrics.json")
    json.dump(out, open(dst, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

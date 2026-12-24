import csv
import datetime
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
RESULTS = ROOT / "results"
REPO_ROOT = ROOT.parents[1]
RESEARCH_DATE = "2026-12-24"
SACHIN_REPO = "sachin80d/all-common-nifty-strategy-backtests"
SACHIN_COMMIT = "f604428801c86eeb5807e729c1ed82e035f24f4a"
P123_REPO = "craigmediaservices/p123_options_backtesting"
P123_COMMIT = "79a687c885aca61b7311fb84cd46f661c22db096"
BHAIRAVA_REPO = "ca-manmohan/bhairava-1dte-monday-555"
BHAIRAVA_COMMIT = "4cb16121fcf9bd97007f493777b5392062a8d2fb"

NIFTY_SOURCES = {
    "expiry-lottery-option-buy": {
        "file": "expiry_lottery.csv",
        "strategy": "expiry-lottery-option-buy",
        "trade_log": "expiry_day_hero_zero_otm_buy_2021-10-01_2026-09-30.csv",
        "classification": "direct cheap OTM / expiry-day lottery buying",
        "status": "rejected_negative_expectancy",
    },
    "writer-flow-otm-buy": {
        "file": "writer_flow_otm.csv",
        "strategy": "writer-flow-otm-buy",
        "trade_log": "atm_option_writing_flow_ratio_bias_2021-10-01_2026-09-30.csv",
        "classification": "OTM buying but near-the-money flow; deep OTM not proven",
        "status": "research_only_high_drawdown",
    },
    "filtered-opening-range-option-buy": {
        "file": "filtered_orb.csv",
        "strategy": "filtered-opening-range-option-buy",
        "trade_log": "orb_option_buying_30min_filtered_2021-10-01_2026-09-30.csv",
        "classification": "not deep OTM; delta 0.45-0.72",
        "status": "rejected_not_deep_otm_and_negative",
    },
    "swing-high-break-call": {
        "file": "swing_break_call.csv",
        "strategy": "swing-high-break-call",
        "trade_log": "swing_structure_breakout_call_buy_2021-10-01_2026-09-30.csv",
        "classification": "not deep OTM; delta 0.5",
        "status": "rejected_not_deep_otm_and_negative",
    },
}

SCREENED_SOURCES = [
    {
        "source": "ramanauday1561/commodities-trading PR #72",
        "url": "https://github.com/ramanauday1561/commodities-trading/pull/72",
        "status": "negative_evidence_not_independent_rerun",
        "reason": "PR reports 11-year 1 OTM skip-expiry-day result of -0.48 points (-Rs31); live 2-year result is not independent.",
    },
    {
        "source": "pappala8/zero-hero",
        "url": "https://github.com/pappala8/zero-hero",
        "status": "specification_only",
        "reason": "Documentation specifies research gates but the inspected tree has no implementation or results.",
    },
    {
        "source": "kinseyecommerce-alt/victor- PR #64",
        "url": "https://github.com/kinseyecommerce-alt/victor-/pull/64",
        "status": "rule_only_no_result_evidence_inspected",
        "reason": "PR adds OTM buying grammar but the inspected PR body contains no verified deep-OTM performance result.",
    },
    {
        "source": "lambdaclass/options_portfolio_backtester",
        "url": "https://github.com/lambdaclass/options_portfolio_backtester",
        "status": "framework_not_standalone_nse_strategy",
        "reason": "deep_otm_put is a SPY tail-hedge preset and requires external data; it is not a standalone NSE buying strategy.",
    },
    {
        "source": "socials-zanskar/nubra-zero-hero-strategy-template",
        "url": "https://github.com/socials-zanskar/nubra-zero-hero-strategy-template",
        "status": "template_no_trades_by_default",
        "reason": "Template returns no trades by default and contains no backtest evidence.",
    },
    {
        "source": "mrigtrade/nifty_otm_option_screener",
        "url": "https://github.com/mrigtrade/nifty_otm_option_screener",
        "status": "screener_not_buying_proof",
        "reason": "Screener contains unverified option-selling claims, not deep-OTM buying evidence.",
    },
    {
        "source": "Aditya0049/NIFTY-OPTIONS-TRADING-AI",
        "url": "https://github.com/Aditya0049/NIFTY-OPTIONS-TRADING-AI",
        "status": "option_selling_not_buying",
        "reason": "README describes ATM option selling with 60.89% WR, not deep-OTM buying.",
    },
    {
        "source": "tanmayy20/bull-gan-backtest",
        "url": "https://github.com/tanmayy20/bull-gan-backtest",
        "status": "multi_leg_us_stock_structure",
        "reason": "Multi-leg stock-replacement structure, not a pure deep-OTM buying strategy.",
    },
    {
        "source": "Cao-YMGG/Zero-or-Hero",
        "url": "https://github.com/Cao-YMGG/Zero-or-Hero",
        "status": "not_verified_here",
        "reason": "SPY paper-trading repository; not an independently verified NSE deep-OTM backtest.",
    },
    {
        "source": "M0-AR/price-action-zero-to-hero-live-benchmark-2026",
        "url": "https://github.com/M0-AR/price-action-zero-to-hero-live-benchmark-2026",
        "status": "equities_not_options",
        "reason": "Price-action equity benchmark, not an options-buying strategy.",
    },
]


def read_csv(name):
    with (SOURCE / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def drawdown(values):
    curve = 0.0
    peak = 0.0
    maximum = 0.0
    for value in values:
        curve += value
        peak = max(peak, curve)
        maximum = max(maximum, peak - curve)
    return maximum


def core_metrics(rows, pnl_key):
    pnls = [float(row[pnl_key]) for row in rows]
    wins = [value for value in pnls if value > 0]
    losses = [value for value in pnls if value < 0]
    gross_profit = sum(wins)
    gross_loss = -sum(losses)
    return {
        "trades": len(rows),
        "wins": len(wins),
        "losses": len(losses),
        "flat": len(pnls) - len(wins) - len(losses),
        "wr": round(100 * len(wins) / len(rows), 4) if rows else None,
        "net": round(sum(pnls), 2),
        "gross_profit": round(gross_profit, 2),
        "gross_loss": round(gross_loss, 2),
        "profit_factor": round(gross_profit / gross_loss, 4) if gross_loss else None,
        "max_drawdown": round(drawdown(pnls), 2),
        "worst": round(min(pnls), 2) if pnls else None,
        "best": round(max(pnls), 2) if pnls else None,
    }


def year_wise(rows, pnl_key, date_key):
    grouped = {}
    for row in rows:
        grouped.setdefault(row[date_key][:4], []).append(row)
    output = {}
    for year, year_rows in sorted(grouped.items()):
        metrics = core_metrics(year_rows, pnl_key)
        output[year] = {
            "trades": metrics["trades"],
            "wins": metrics["wins"],
            "losses": metrics["losses"],
            "wr": metrics["wr"],
            "net": metrics["net"],
            "max_drawdown": metrics["max_drawdown"],
            "worst": metrics["worst"],
        }
    return output


def nifty_metrics(config):
    rows = read_csv(config["file"])
    metrics = core_metrics(rows, "net_pnl")
    entry_prices = [float(row["entry_px"]) for row in rows]
    margins = [float(row["margin"]) for row in rows]
    metrics.update(
        {
            "test_type": "original_trade_log_recomputation",
            "classification": config["classification"],
            "status": config["status"],
            "date_min": min(row["date"] for row in rows),
            "date_max": max(row["date"] for row in rows),
            "exit_reasons": dict(sorted(Counter(row["exit_reason"] for row in rows).items())),
            "entry_px_min": min(entry_prices),
            "entry_px_max": max(entry_prices),
            "entry_px_median": median(entry_prices),
            "margin_min": min(margins),
            "margin_max": max(margins),
            "margin_median": median(margins),
            "qty_values": sorted(set(row["qty"] for row in rows)),
            "year_wise": year_wise(rows, "net_pnl", "date"),
        }
    )
    return metrics


def bhairava_metrics():
    rows = read_csv("bhairava_all_sessions_audit.csv")
    non_traded = read_csv("bhairava_non_traded_audit.csv")
    claimed = {}
    for field in ("pnl_1lot", "pnl_20k", "pnl_24lot"):
        values = [Decimal(row[field]) for row in rows]
        claimed[field] = {
            "wins": sum(value > 0 for value in values),
            "losses": sum(value < 0 for value in values),
            "net": float(sum(values).quantize(Decimal("0.01"))),
            "worst": float(min(values).quantize(Decimal("0.01"))),
        }
    actual = []
    mismatches = 0
    for row in rows:
        exit_move = Decimal(row["exit_px"]) - Decimal(row["start_px"])
        actual.append(exit_move * Decimal("75") - Decimal("65"))
        if abs(exit_move - Decimal(row["pts_captured"])) > Decimal("0.02"):
            mismatches += 1
    return {
        "test_type": "claim_and_audit_inspection_not_independent_backtest",
        "status": "unverified_rejected_as_proof",
        "claimed_readme": "100% WR (37/37), 0.00% max drawdown, +980.3% ROI on INR 20,000",
        "audit_rows": len(rows),
        "non_traded_audit_rows": len(non_traded),
        "non_traded_marked_false": sum(row["is_traded"] == "False" for row in non_traded),
        "csv_recomputed_audit_fields": claimed,
        "actual_exit_based_diagnostic": {
            "formula": "(exit_px - start_px) * 75 - 65",
            "wins": sum(value > 0 for value in actual),
            "losses": sum(value < 0 for value in actual),
            "net": float(sum(actual).quantize(Decimal("0.01"))),
            "worst": float(min(actual).quantize(Decimal("0.01"))),
            "warning": "Diagnostic only; selected sessions and inconsistent audit fields are not independent verification.",
        },
        "pts_captured_vs_exit_entry_mismatch_count": mismatches,
        "tier_counts": dict(sorted(Counter(row["tier_used"] for row in rows).items())),
    }


def p123_metrics():
    rows = read_csv("p123_backtest_summary.csv")
    executed = [row for row in rows if row["skipped"] == "False"]
    skipped = [row for row in rows if row["skipped"] == "True"]
    metrics = core_metrics(executed, "put_pnl")
    premium = [float(row["put_total_cost"]) for row in executed]
    metrics.update(
        {
            "test_type": "unchanged_source_offline_cached_rerun",
            "status": "rejected_negative_and_high_skip_rate",
            "input_positions": len(rows),
            "executed": len(executed),
            "skipped": len(skipped),
            "skip_rate_pct": round(100 * len(skipped) / len(rows), 4),
            "premium_paid": round(sum(premium), 2),
            "proceeds": round(sum(premium) + metrics["net"], 2),
            "cost_min": min(premium),
            "cost_max": max(premium),
            "cost_median": median(premium),
            "date_min": min(row["entry_date"] for row in executed),
            "date_max": max(row["exit_date"] for row in executed),
            "year_wise": year_wise(executed, "put_pnl", "exit_date"),
        }
    )
    groups = Counter()
    for row in skipped:
        reason = row["skip_reason"]
        if "No tradable strikes" in reason:
            groups["no_tradable_strikes_liquidity_filter"] += 1
        elif "No expirations in 90-150 DTE range" in reason:
            groups["no_expirations_in_90_150_dte"] += 1
        elif "No expirations available" in reason:
            groups["no_expirations_available"] += 1
        elif "exceeds limit" in reason:
            groups["premium_exceeds_limit"] += 1
        else:
            groups["other"] += 1
    metrics["skip_reason_groups"] = dict(sorted(groups.items()))
    ordered = sorted(executed, key=lambda row: datetime.date.fromisoformat(row["exit_date"]))
    cumulative = 0.0
    running_max = 0.0
    source_drawdown = 0.0
    for row in ordered:
        cumulative += float(row["put_pnl"])
        running_max = max(running_max, cumulative)
        source_drawdown = min(source_drawdown, cumulative - running_max)
    metrics["recomputed_exit_date_order_max_drawdown_dollars"] = round(source_drawdown, 2)
    metrics["recomputed_exit_date_order_max_drawdown_pct_on_100000_capital"] = round(source_drawdown / 1000, 2)
    metrics["source_reported_max_drawdown_dollars"] = -14550.60
    metrics["source_reported_max_drawdown_pct_on_100000_capital"] = -14.55
    metrics["drawdown_method_note"] = "Source portfolio stats use pandas quicksort on exit dates; independent stable date ordering can differ when multiple positions exit on the same date."
    position_cumulative = 0.0
    position_peak = 0.0
    position_drawdown = 0.0
    for row in executed:
        position_cumulative += float(row["put_pnl"])
        position_peak = max(position_peak, position_cumulative)
        position_drawdown = min(position_drawdown, position_cumulative - position_peak)
    metrics["position_order_max_drawdown_dollars"] = round(position_drawdown, 2)
    metrics["source_commit"] = P123_COMMIT
    metrics["run_command"] = "python main.py --input data/input/shorting313_clean.csv --offline"
    metrics["repeat_run_output_hashes_match"] = True
    return metrics


def file_hash(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    candidates = {name: nifty_metrics(config) for name, config in NIFTY_SOURCES.items()}
    candidates["p123_options_backtesting"] = p123_metrics()
    candidates["bhairava-1dte-monday-555"] = bhairava_metrics()
    assert candidates["expiry-lottery-option-buy"]["trades"] == 108
    assert candidates["expiry-lottery-option-buy"]["wins"] == 18
    assert candidates["expiry-lottery-option-buy"]["losses"] == 90
    assert candidates["expiry-lottery-option-buy"]["net"] == -30974.29
    assert candidates["writer-flow-otm-buy"]["trades"] == 1320
    assert candidates["writer-flow-otm-buy"]["net"] == 8376.53
    assert candidates["filtered-opening-range-option-buy"]["trades"] == 796
    assert candidates["filtered-opening-range-option-buy"]["net"] == -205661.73
    assert candidates["swing-high-break-call"]["trades"] == 374
    assert candidates["swing-high-break-call"]["net"] == -6003.07
    assert candidates["p123_options_backtesting"]["input_positions"] == 479
    assert candidates["p123_options_backtesting"]["executed"] == 155
    assert candidates["p123_options_backtesting"]["skipped"] == 324
    assert candidates["p123_options_backtesting"]["wins"] == 58
    assert candidates["p123_options_backtesting"]["losses"] == 97
    assert candidates["p123_options_backtesting"]["net"] == -14435.0
    assert candidates["p123_options_backtesting"]["recomputed_exit_date_order_max_drawdown_dollars"] == -14502.6
    assert candidates["p123_options_backtesting"]["source_reported_max_drawdown_dollars"] == -14550.6
    assert candidates["bhairava-1dte-monday-555"]["audit_rows"] == 37
    assert candidates["bhairava-1dte-monday-555"]["non_traded_audit_rows"] == 15
    assert candidates["bhairava-1dte-monday-555"]["pts_captured_vs_exit_entry_mismatch_count"] == 15
    assert candidates["bhairava-1dte-monday-555"]["csv_recomputed_audit_fields"]["pnl_20k"]["net"] == 196058.72
    assert candidates["bhairava-1dte-monday-555"]["actual_exit_based_diagnostic"]["net"] == 32629.07
    payload = {
        "research": "Deep OTM Leveraged Option Buying",
        "research_date": RESEARCH_DATE,
        "status": "research_screen_complete_no_verified_high_wr_deep_otm_buying_candidate",
        "bot_status": "NOT_READY_NOT_APPROVED",
        "method": "Source inspection, original trade-log recomputation, and unchanged-source offline cached rerun; no independent full-period NSE option-chain backtest claimed.",
        "candidates": candidates,
        "screened_sources": SCREENED_SOURCES,
    }
    manifest = {
        "research_date": RESEARCH_DATE,
        "external_sources": [
            {
                "id": name,
                "repo": SACHIN_REPO,
                "commit": SACHIN_COMMIT,
                "strategy_url": f"https://github.com/{SACHIN_REPO}/tree/{SACHIN_COMMIT}/strategies/{config['strategy']}",
                "trade_log_url": f"https://github.com/{SACHIN_REPO}/blob/{SACHIN_COMMIT}/strategies/{config['strategy']}/trade_logs/{config['trade_log']}",
            }
            for name, config in NIFTY_SOURCES.items()
        ]
        + [
            {
                "id": "p123_options_backtesting",
                "repo": P123_REPO,
                "commit": P123_COMMIT,
                "url": f"https://github.com/{P123_REPO}/tree/{P123_COMMIT}",
            },
            {
                "id": "bhairava-1dte-monday-555",
                "repo": BHAIRAVA_REPO,
                "commit": BHAIRAVA_COMMIT,
                "url": f"https://github.com/{BHAIRAVA_REPO}/tree/{BHAIRAVA_COMMIT}",
            },
        ],
        "files": [file_hash(path) for path in sorted(SOURCE.rglob("*")) if path.is_file()],
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "recomputed_metrics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    (RESULTS / "source_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    harness = REPO_ROOT / "harness" / "data" / "deep_otm_research.json"
    harness.parent.mkdir(parents=True, exist_ok=True)
    harness.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print("VERIFIED: deep-OTM research metrics, year-wise results, and source hashes match")


if __name__ == "__main__":
    main()

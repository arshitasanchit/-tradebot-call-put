from __future__ import annotations

import argparse
import csv
import json
import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime, time, timezone
from pathlib import Path
from typing import Iterable, Sequence
from zoneinfo import ZoneInfo

from .indicators import Bar


@dataclass(frozen=True)
class DominanceConfig:
    lookback: int = 100
    threshold_pct: float = 51.0
    target_rupees: float | None = None
    cost_per_share: float = 0.0

    def __post_init__(self) -> None:
        if isinstance(self.lookback, bool) or not isinstance(self.lookback, int) or self.lookback < 1:
            raise ValueError("lookback must be a positive integer")
        if not math.isfinite(self.threshold_pct) or not 0 <= self.threshold_pct <= 100:
            raise ValueError("threshold_pct must be between 0 and 100")
        if self.target_rupees is not None and (
            not math.isfinite(self.target_rupees) or self.target_rupees <= 0
        ):
            raise ValueError("target_rupees must be positive or None")
        if not math.isfinite(self.cost_per_share) or self.cost_per_share < 0:
            raise ValueError("cost_per_share must be finite and non-negative")


@dataclass(frozen=True)
class BaselineTrade:
    signal_index: int
    entry_index: int
    exit_index: int
    direction: str
    entry_price: float
    exit_price: float
    pnl: float


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _timestamp(value: datetime) -> str:
    return _utc(value).isoformat()


def _validate_bar(bar: Bar) -> None:
    values = (bar.open, bar.high, bar.low, bar.close, bar.volume)
    if not all(math.isfinite(float(value)) for value in values):
        raise ValueError("bar values must be finite")
    if min(bar.open, bar.high, bar.low, bar.close) <= 0:
        raise ValueError("bar prices must be positive")
    if bar.high < bar.low or bar.high < max(bar.open, bar.close) or bar.low > min(bar.open, bar.close):
        raise ValueError("invalid OHLC bar")
    if bar.volume < 0:
        raise ValueError("bar volume cannot be negative")


def _validate_bars(bars: Sequence[Bar]) -> None:
    previous = None
    for bar in bars:
        _validate_bar(bar)
        current = _utc(bar.timestamp)
        if previous is not None and current <= previous:
            raise ValueError("bars must have strictly increasing timestamps")
        previous = current


def make_baseline_trades(bars: Sequence[Bar]) -> list[BaselineTrade]:
    _validate_bars(bars)
    trades = []
    next_allowed = 0
    for signal_index in range(len(bars) - 1):
        if signal_index < next_allowed:
            continue
        bar = bars[signal_index]
        direction = "long" if bar.close >= bar.open else "short"
        entry_index = signal_index + 1
        exit_index = entry_index
        entry = bars[entry_index].open
        exit_ = bars[exit_index].close
        pnl = exit_ - entry if direction == "long" else entry - exit_
        trades.append(
            BaselineTrade(
                signal_index=signal_index,
                entry_index=entry_index,
                exit_index=exit_index,
                direction=direction,
                entry_price=entry,
                exit_price=exit_,
                pnl=pnl,
            )
        )
        next_allowed = exit_index
    return trades


def _coerce_history(trades: Iterable[BaselineTrade | dict], lookback: int) -> deque:
    output = deque(maxlen=lookback)
    for trade in trades:
        if isinstance(trade, BaselineTrade):
            item = trade
        else:
            item = BaselineTrade(**trade)
        if item.direction not in ("long", "short"):
            raise ValueError("history direction must be long or short")
        if not math.isfinite(item.pnl):
            raise ValueError("history pnl must be finite")
        output.append(item)
    return output


def _base_record(bar: Bar, session_index: int, index: int) -> dict:
    return {
        "session_index": session_index,
        "bar_index": index,
        "timestamp": _timestamp(bar.timestamp),
        "open": bar.open,
        "high": bar.high,
        "low": bar.low,
        "close": bar.close,
        "volume": bar.volume,
        "candle_color": "green" if bar.close >= bar.open else "red",
        "status": "not_ready",
        "reason": "history_warmup",
        "long_win_rate_pct": None,
        "short_win_rate_pct": None,
        "long_samples": 0,
        "short_samples": 0,
        "signal": None,
        "entry_index": None,
        "exit_index": None,
        "order_flow_genuine": False,
        "data_basis": "OHLCV_proxy",
    }


def _run(
    sessions: Sequence[Sequence[Bar]],
    config: DominanceConfig,
    initial_long: Iterable[BaselineTrade | dict] = (),
    initial_short: Iterable[BaselineTrade | dict] = (),
    include_records: bool = True,
) -> tuple[list[dict], list[dict], dict]:
    prior_long = _coerce_history(initial_long, config.lookback)
    prior_short = _coerce_history(initial_short, config.lookback)
    for trade in list(prior_long):
        if trade.direction != "long":
            raise ValueError("initial_long contains a non-long trade")
    for trade in list(prior_short):
        if trade.direction != "short":
            raise ValueError("initial_short contains a non-short trade")

    records = []
    trades = []
    signals = 0
    baseline_count = 0
    equity = 0.0
    peak = 0.0
    max_drawdown = 0.0
    gross_win = 0.0
    gross_loss = 0.0
    cumulative_curve = [0.0]

    for session_index, bars in enumerate(sessions):
        _validate_bars(bars)
        baseline = make_baseline_trades(bars)
        baseline_count += len(baseline)
        ordered = sorted(baseline, key=lambda trade: (trade.exit_index, trade.entry_index))
        long_window = deque(prior_long, maxlen=config.lookback)
        short_window = deque(prior_short, maxlen=config.lookback)
        values: list[dict | None] = [None] * len(bars)
        cursor = 0
        session_records = [_base_record(bar, session_index, index) for index, bar in enumerate(bars)]
        for index in range(len(bars)):
            while cursor < len(ordered) and ordered[cursor].exit_index <= index:
                trade = ordered[cursor]
                (long_window if trade.direction == "long" else short_window).append(trade)
                cursor += 1
            if len(long_window) == config.lookback and len(short_window) == config.lookback:
                long_wr = sum(trade.pnl > 0 for trade in long_window) / config.lookback * 100
                short_wr = sum(trade.pnl > 0 for trade in short_window) / config.lookback * 100
                values[index] = {
                    "long": long_wr,
                    "short": short_wr,
                    "long_samples": len(long_window),
                    "short_samples": len(short_window),
                }
                record = session_records[index]
                record.update(
                    status="ready",
                    reason=None,
                    long_win_rate_pct=long_wr,
                    short_win_rate_pct=short_wr,
                    long_samples=len(long_window),
                    short_samples=len(short_window),
                )

        next_allowed = 0
        for signal_index in range(len(bars) - 1):
            record = session_records[signal_index]
            if signal_index < next_allowed:
                record["status"] = "overlap"
                record["reason"] = "position_open"
                continue
            value = values[signal_index]
            if value is None:
                continue
            if value["long"] == value["short"]:
                record["reason"] = "tie"
                continue
            direction = "long" if value["long"] > value["short"] else "short"
            winning_wr = value[direction]
            if winning_wr < config.threshold_pct:
                record["reason"] = "below_threshold"
                continue

            signals += 1
            entry_index = signal_index + 1
            entry = bars[entry_index].open
            record.update(status="signal", reason=None, signal=direction)
            pnl_path = [
                (bar.close - entry) if direction == "long" else (entry - bar.close)
                for bar in bars[entry_index:]
            ]
            exit_offset = len(pnl_path) - 1
            reason = "eod"
            if config.target_rupees is not None:
                for offset, pnl in enumerate(pnl_path):
                    if pnl >= config.target_rupees:
                        exit_offset = offset
                        reason = "target"
                        break
            exit_index = entry_index + exit_offset
            gross_pnl = float(pnl_path[exit_offset])
            net_pnl = gross_pnl - config.cost_per_share
            trade = {
                "session_index": session_index,
                "signal_index": signal_index,
                "entry_index": entry_index,
                "exit_index": exit_index,
                "signal_timestamp": _timestamp(bars[signal_index].timestamp),
                "entry_timestamp": _timestamp(bars[entry_index].timestamp),
                "exit_timestamp": _timestamp(bars[exit_index].timestamp),
                "direction": direction,
                "entry_price": entry,
                "exit_price": bars[exit_index].close,
                "gross_pnl_rupees": gross_pnl,
                "cost_per_share": config.cost_per_share,
                "net_pnl_rupees": net_pnl,
                "win": net_pnl > 0,
                "reason": reason,
                "long_win_rate_pct": value["long"],
                "short_win_rate_pct": value["short"],
                "long_samples": value["long_samples"],
                "short_samples": value["short_samples"],
                "order_flow_genuine": False,
                "return_basis": "underlying_price_proxy_not_option_pnl",
            }
            trades.append(trade)
            record.update(entry_index=entry_index, exit_index=exit_index)
            equity += net_pnl
            peak = max(peak, equity)
            max_drawdown = max(max_drawdown, peak - equity)
            if net_pnl > 0:
                gross_win += net_pnl
            else:
                gross_loss += net_pnl
            cumulative_curve.append(equity)
            next_allowed = exit_index

        if include_records:
            records.extend(session_records)
        prior_long.extend(trade for trade in baseline if trade.direction == "long")
        prior_short.extend(trade for trade in baseline if trade.direction == "short")

    wins = sum(trade["win"] for trade in trades)
    overall = {
        "signals": signals,
        "trades": len(trades),
        "wins": wins,
        "losses_including_zero": len(trades) - wins,
        "win_rate_pct": wins / len(trades) * 100 if trades else None,
        "long_trades": sum(trade["direction"] == "long" for trade in trades),
        "short_trades": sum(trade["direction"] == "short" for trade in trades),
        "target_exits": sum(trade["reason"] == "target" for trade in trades),
        "eod_exits": sum(trade["reason"] == "eod" for trade in trades),
        "net_pnl_rupees_per_unit": equity,
        "average_pnl_rupees_per_unit": equity / len(trades) if trades else None,
        "gross_winning_pnl_rupees": gross_win,
        "gross_losing_pnl_rupees": gross_loss,
        "profit_factor": gross_win / abs(gross_loss) if gross_loss else None,
        "max_drawdown_rupees": max_drawdown,
        "baseline_trades": baseline_count,
    }
    metadata = {
        "rule": "previous closed one-bar candle-color baseline trades per direction; higher direction-wise win rate is winning party; winning win rate must meet threshold; next-open entry; close-path target or session-end exit; no overnight positions",
        "lookback": config.lookback,
        "threshold_pct": config.threshold_pct,
        "target_rupees": config.target_rupees,
        "cost_per_share": config.cost_per_share,
        "quantity_basis": "one underlying futures unit; not a verified option lot",
        "order_flow_genuine": False,
        "return_basis": "underlying_futures_price_proxy_rupees_per_unit_not_option_pnl",
        "return_aggregation": "sum_of_per_trade_net_pnl_not_compounded",
        "edge_status": "unverified_proxy",
    }
    return records, trades, {"overall": overall, "metadata": metadata, "cumulative_pnl_curve": cumulative_curve}


def backtest_dominance(
    sessions: Sequence[Sequence[Bar]],
    config: DominanceConfig | None = None,
    *,
    initial_long: Iterable[BaselineTrade | dict] = (),
    initial_short: Iterable[BaselineTrade | dict] = (),
    include_records: bool = True,
) -> dict:
    config = config or DominanceConfig()
    records, trades, result = _run(
        sessions, config, initial_long, initial_short, include_records=include_records
    )
    if include_records:
        result["records"] = records
    result["trade_records"] = trades
    return result


def load_bars_csv(path: str | Path) -> list[Bar]:
    bars = []
    with Path(path).open(newline="") as handle:
        for row in csv.DictReader(handle):
            timestamp = datetime.fromisoformat(row["timestamp"])
            bars.append(
                Bar(
                    timestamp=timestamp,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row["volume"]),
                )
            )
    bars.sort(key=lambda bar: _utc(bar.timestamp))
    return bars


def sessions_from_bars(
    bars: Sequence[Bar],
    timezone_name: str = "UTC",
    session_start: str = "09:15",
    session_end: str = "15:30",
) -> list[list[Bar]]:
    zone = ZoneInfo(timezone_name)
    start = time.fromisoformat(session_start)
    end = time.fromisoformat(session_end)
    grouped: dict[str, list[Bar]] = {}
    for bar in bars:
        local = _utc(bar.timestamp).astimezone(zone)
        if not start <= local.time() <= end:
            continue
        grouped.setdefault(local.date().isoformat(), []).append(bar)
    return [grouped[key] for key in sorted(grouped) if grouped[key]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--lookback", type=int, default=100)
    parser.add_argument("--threshold-pct", type=float, default=51.0)
    parser.add_argument("--target-rupees", type=float)
    parser.add_argument("--cost-per-share", type=float, default=0.0)
    parser.add_argument("--timezone", default="UTC")
    parser.add_argument("--session-start", default="09:15")
    parser.add_argument("--session-end", default="15:30")
    parser.add_argument("--include-records", action="store_true")
    args = parser.parse_args()
    config = DominanceConfig(
        lookback=args.lookback,
        threshold_pct=args.threshold_pct,
        target_rupees=args.target_rupees,
        cost_per_share=args.cost_per_share,
    )
    bars = load_bars_csv(args.csv)
    sessions = sessions_from_bars(bars, args.timezone, args.session_start, args.session_end)
    result = backtest_dominance(sessions, config, include_records=args.include_records)
    payload = {
        "source_csv": str(args.csv),
        "timezone": args.timezone,
        "session_start": args.session_start,
        "session_end": args.session_end,
        "processed_sessions": len(sessions),
        **result,
    }
    Path(args.output).write_text(json.dumps(payload, indent=2))
    print(json.dumps({"processed_sessions": len(sessions), **result["overall"]}, indent=2))


if __name__ == "__main__":
    main()

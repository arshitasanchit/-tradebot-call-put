from __future__ import annotations

import argparse
import csv
import html
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from .indicators import Bar, ema


@dataclass(frozen=True)
class CandleConfluenceConfig:
    trend_fast_period: int = 9
    trend_slow_period: int = 21
    momentum_period: int = 10
    volume_lookback: int = 20
    level_lookback: int = 20
    atr_period: int = 14
    volume_confirmation_ratio: float = 2.0
    min_edge_proxy: float = 0.35
    min_aligned_indicators: int = 5
    forward_bars: int = 3
    cost_bps_per_side: float = 0.0

    def __post_init__(self) -> None:
        for name in (
            "trend_fast_period",
            "trend_slow_period",
            "momentum_period",
            "volume_lookback",
            "level_lookback",
            "atr_period",
            "forward_bars",
        ):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if self.trend_fast_period >= self.trend_slow_period:
            raise ValueError("trend_fast_period must be below trend_slow_period")
        if not math.isfinite(self.volume_confirmation_ratio) or self.volume_confirmation_ratio <= 1:
            raise ValueError("volume_confirmation_ratio must be finite and greater than 1")
        if not math.isfinite(self.min_edge_proxy) or not 0 <= self.min_edge_proxy <= 1:
            raise ValueError("min_edge_proxy must be between 0 and 1")
        if (
            isinstance(self.min_aligned_indicators, bool)
            or not isinstance(self.min_aligned_indicators, int)
            or not 1 <= self.min_aligned_indicators <= 5
        ):
            raise ValueError("min_aligned_indicators must be an integer between 1 and 5")
        if not math.isfinite(self.cost_bps_per_side) or self.cost_bps_per_side < 0:
            raise ValueError("cost_bps_per_side must be finite and non-negative")


def _clamp(value: float, minimum: float = -1.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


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


def _atr_series(bars: Sequence[Bar], period: int) -> list[float | None]:
    output: list[float | None] = [None] * len(bars)
    true_ranges = []
    for i, bar in enumerate(bars):
        if i == 0:
            true_range = bar.high - bar.low
        else:
            previous_close = bars[i - 1].close
            true_range = max(
                bar.high - bar.low,
                abs(bar.high - previous_close),
                abs(bar.low - previous_close),
            )
        true_ranges.append(true_range)
        if i >= period:
            output[i] = sum(true_ranges[i - period + 1 : i + 1]) / period
    return output


def _base_record(bar: Bar) -> dict:
    return {
        "timestamp": _timestamp(bar.timestamp),
        "open": bar.open,
        "high": bar.high,
        "low": bar.low,
        "close": bar.close,
        "volume": bar.volume,
        "candle_color": "green" if bar.close >= bar.open else "red",
        "status": "warmup",
        "reason": None,
        "data_basis": "OHLCV_proxy",
        "order_flow_genuine": False,
        "edge_status": "unverified_proxy",
        "volume_ratio": None,
        "volume_confirmation": None,
        "momentum_return": None,
        "momentum_score": None,
        "ema_fast": None,
        "ema_slow": None,
        "trend_score": None,
        "support": None,
        "resistance": None,
        "level_distance_atr": None,
        "level_score": None,
        "candle_score": None,
        "volume_score": None,
        "edge_proxy": None,
        "red_overpower": None,
        "green_overpower": None,
        "overpower": "neutral",
        "aligned_indicators": [],
        "aligned_count": 0,
        "all_indicators_aligned": False,
        "signal": None,
    }


def _not_ready(bar: Bar, reason: str) -> dict:
    record = _base_record(bar)
    record["status"] = "not_ready"
    record["reason"] = reason
    return record


def _features_at(
    bars: Sequence[Bar],
    index: int,
    config: CandleConfluenceConfig,
    fast_ema: Sequence[float | None],
    slow_ema: Sequence[float | None],
    atr_series: Sequence[float | None],
) -> dict:
    bar = bars[index]
    warmup = max(
        config.trend_slow_period,
        config.momentum_period + 1,
        config.volume_lookback + 1,
        config.level_lookback + 1,
        config.atr_period + 1,
    )
    if index + 1 < warmup:
        return _not_ready(bar, "warmup")
    atr = atr_series[index]
    if atr is None or atr <= 0:
        return _not_ready(bar, "atr_unavailable")
    fast = fast_ema[index]
    slow = slow_ema[index]
    if fast is None or slow is None:
        return _not_ready(bar, "trend_warmup")

    previous_volumes = [item.volume for item in bars[index - config.volume_lookback : index]]
    average_volume = sum(previous_volumes) / len(previous_volumes)
    if average_volume <= 0:
        return _not_ready(bar, "volume_baseline_unavailable")
    prior_bars = bars[index - config.level_lookback : index]
    support = min(item.low for item in prior_bars)
    resistance = max(item.high for item in prior_bars)
    if resistance <= support:
        return _not_ready(bar, "level_range_unavailable")

    candle_range = bar.high - bar.low
    candle_score = 0.0 if candle_range == 0 else _clamp(2 * (bar.close - bar.low) / candle_range - 1)
    volume_ratio = bar.volume / average_volume
    volume_confirmation = _clamp(
        (volume_ratio - 1) / (config.volume_confirmation_ratio - 1),
        0.0,
        1.0,
    )
    volume_score = volume_confirmation * candle_score
    momentum_return = (bar.close - bars[index - config.momentum_period].close) / bars[
        index - config.momentum_period
    ].close
    momentum_score = _clamp((bar.close - bars[index - config.momentum_period].close) / atr)
    trend_score = _clamp((fast - slow) / atr)
    midpoint = (support + resistance) / 2
    half_range = (resistance - support) / 2
    level_score = _clamp((bar.close - midpoint) / half_range)
    components = {
        "candle": candle_score,
        "volume": volume_score,
        "momentum": momentum_score,
        "trend": trend_score,
        "level": level_score,
    }
    edge_proxy = sum(components.values()) / len(components)
    green_overpower = max(0.0, edge_proxy)
    red_overpower = max(0.0, -edge_proxy)
    if edge_proxy > 0 and edge_proxy >= config.min_edge_proxy:
        overpower = "green"
    elif edge_proxy < 0 and -edge_proxy >= config.min_edge_proxy:
        overpower = "red"
    else:
        overpower = "neutral"
    aligned_indicators = [
        name
        for name, score in components.items()
        if (overpower == "green" and score > 0) or (overpower == "red" and score < 0)
    ]
    aligned_count = len(aligned_indicators)
    all_aligned = overpower != "neutral" and aligned_count == len(components)
    signal = (
        overpower
        if overpower != "neutral" and aligned_count >= config.min_aligned_indicators
        else None
    )
    record = _base_record(bar)
    record.update(
        {
            "status": "ready",
            "volume_ratio": volume_ratio,
            "volume_confirmation": volume_confirmation,
            "momentum_return": momentum_return,
            "momentum_score": momentum_score,
            "ema_fast": fast,
            "ema_slow": slow,
            "trend_score": trend_score,
            "support": support,
            "resistance": resistance,
            "level_distance_atr": min(abs(bar.close - support), abs(bar.close - resistance)) / atr,
            "level_score": level_score,
            "candle_score": candle_score,
            "volume_score": volume_score,
            "edge_proxy": edge_proxy,
            "red_overpower": red_overpower,
            "green_overpower": green_overpower,
            "overpower": overpower,
            "aligned_indicators": aligned_indicators,
            "aligned_count": aligned_count,
            "all_indicators_aligned": all_aligned,
            "signal": signal,
            "components": components,
        }
    )
    return record


def candle_confluence_series(
    bars: Sequence[Bar], config: CandleConfluenceConfig | None = None
) -> list[dict]:
    config = config or CandleConfluenceConfig()
    _validate_bars(bars)
    closes = [bar.close for bar in bars]
    fast_ema = ema(closes, config.trend_fast_period)
    slow_ema = ema(closes, config.trend_slow_period)
    atr_series = _atr_series(bars, config.atr_period)
    return [
        _features_at(bars, index, config, fast_ema, slow_ema, atr_series)
        for index in range(len(bars))
    ]


def candle_confluence_features(
    bars: Sequence[Bar], config: CandleConfluenceConfig | None = None
) -> dict:
    if not bars:
        raise ValueError("at least one bar is required")
    return candle_confluence_series(bars, config)[-1]


def backtest_candle_confluence(
    bars: Sequence[Bar], config: CandleConfluenceConfig | None = None
) -> dict:
    config = config or CandleConfluenceConfig()
    candles = candle_confluence_series(bars, config)
    trades = []
    signals = 0
    next_allowed = 0
    round_trip_cost = 2 * config.cost_bps_per_side / 10000.0
    for index, candle in enumerate(candles):
        if candle["signal"] is None:
            continue
        signals += 1
        if index < next_allowed:
            continue
        entry_index = index + 1
        if entry_index >= len(bars):
            continue
        exit_index = entry_index + config.forward_bars - 1
        if exit_index >= len(bars):
            continue
        direction = 1 if candle["signal"] == "green" else -1
        entry_price = bars[entry_index].open
        exit_price = bars[exit_index].close
        gross_return = direction * (exit_price - entry_price) / entry_price
        net_return = gross_return - round_trip_cost
        trades.append(
            {
                "signal_index": index,
                "signal_timestamp": candle["timestamp"],
                "entry_index": entry_index,
                "entry_timestamp": _timestamp(bars[entry_index].timestamp),
                "entry_price": entry_price,
                "exit_index": exit_index,
                "exit_timestamp": _timestamp(bars[exit_index].timestamp),
                "exit_price": exit_price,
                "direction": "green" if direction == 1 else "red",
                "edge_proxy": candle["edge_proxy"],
                "gross_return_pct": gross_return * 100,
                "net_return_pct": net_return * 100,
                "round_trip_cost_bps": 2 * config.cost_bps_per_side,
            }
        )
        next_allowed = exit_index

    wins = [trade for trade in trades if trade["net_return_pct"] > 0]
    losses = [trade for trade in trades if trade["net_return_pct"] <= 0]
    cumulative = 0.0
    cumulative_return_curve = [0.0]
    peak = 0.0
    max_drawdown = 0.0
    for trade in trades:
        cumulative += trade["net_return_pct"]
        cumulative_return_curve.append(cumulative)
        peak = max(peak, cumulative)
        max_drawdown = max(max_drawdown, peak - cumulative)
    average_return = sum(trade["net_return_pct"] for trade in trades) / len(trades) if trades else 0.0
    return {
        "data_basis": "OHLCV_proxy",
        "return_basis": "underlying_price_proxy_not_option_pnl",
        "order_flow_genuine": False,
        "edge_status": "sample_measurement_only",
        "bars": len(bars),
        "signals": signals,
        "trades": len(trades),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate_pct": len(wins) / len(trades) * 100 if trades else 0.0,
        "cumulative_return_pct": cumulative,
        "average_return_pct": average_return,
        "realized_edge_bps": average_return * 100,
        "max_cumulative_drawdown_pct": max_drawdown,
        "cumulative_return_curve": cumulative_return_curve,
        "return_aggregation": "sum_of_per_trade_net_returns_not_compounded",
        "cost_bps_per_side": config.cost_bps_per_side,
        "round_trip_cost_bps": 2 * config.cost_bps_per_side,
        "forward_bars": config.forward_bars,
        "entry_rule": "signal at closed bar; enter at next bar open",
        "exit_rule": "close of entry bar + forward_bars - 1",
        "trade_records": trades,
    }


def render_confluence_svg(candles: Sequence[dict], max_candles: int = 80) -> str:
    if max_candles < 1:
        raise ValueError("max_candles must be positive")
    visible = [candle for candle in candles if candle.get("open") is not None][-max_candles:]
    if not visible:
        raise ValueError("no candles to render")
    width, height = 1200, 600
    left, right, top, bottom = 45, 20, 75, 445
    low = min(float(candle["low"]) for candle in visible)
    high = max(float(candle["high"]) for candle in visible)
    padding = (high - low) * 0.05 or 1.0
    low -= padding
    high += padding
    plot_height = bottom - top
    step = (width - left - right) / len(visible)
    body_width = max(2.0, step * 0.58)
    max_volume = max(float(candle["volume"]) for candle in visible) or 1.0

    def y_price(price: float) -> float:
        return bottom - (price - low) / (high - low) * plot_height

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#111827"/>',
        '<text x="45" y="28" fill="#f9fafb" font-family="sans-serif" font-size="18">Candle confluence proxy — not genuine order flow</text>',
        '<text x="45" y="50" fill="#9ca3af" font-family="sans-serif" font-size="12">Transparent red/green overlay = OHLCV confluence proxy; backtest measured edge separately</text>',
    ]
    for index, candle in enumerate(visible):
        x = left + index * step + (step - body_width) / 2
        center = x + body_width / 2
        high_y = y_price(float(candle["high"]))
        low_y = y_price(float(candle["low"]))
        open_y = y_price(float(candle["open"]))
        close_y = y_price(float(candle["close"]))
        body_top = min(open_y, close_y)
        body_height = max(1.0, abs(close_y - open_y))
        red = float(candle.get("red_overpower") or 0.0)
        green = float(candle.get("green_overpower") or 0.0)
        strength = max(red, green)
        if candle.get("overpower") == "neutral" or strength <= 0:
            color = "#9ca3af"
        else:
            color = "#ef4444" if red > green else "#22c55e"
        opacity = 0.12 + 0.58 * strength if candle.get("status") == "ready" else 0.08
        title = html.escape(
            f"{candle['timestamp']} | {candle['overpower']} | volume={candle.get('volume_ratio')} | "
            f"momentum={candle.get('momentum_score')} | trend={candle.get('trend_score')} | "
            f"level={candle.get('level_score')} | edge_proxy={candle.get('edge_proxy')}",
            quote=True,
        )
        parts.extend(
            [
                f'<line x1="{center:.2f}" y1="{high_y:.2f}" x2="{center:.2f}" y2="{low_y:.2f}" stroke="#d1d5db" stroke-width="1"><title>{title}</title></line>',
                f'<rect x="{x:.2f}" y="{body_top:.2f}" width="{body_width:.2f}" height="{body_height:.2f}" fill="#ffffff" fill-opacity="0.08" stroke="#e5e7eb" stroke-width="1"/>',
                f'<rect x="{x:.2f}" y="{body_top:.2f}" width="{body_width:.2f}" height="{body_height:.2f}" fill="{color}" fill-opacity="{opacity:.3f}"><title>{title}</title></rect>',
            ]
        )
        volume_height = float(candle["volume"]) / max_volume * 75
        parts.append(
            f'<rect x="{x:.2f}" y="{550 - volume_height:.2f}" width="{body_width:.2f}" height="{volume_height:.2f}" fill="#9ca3af" fill-opacity="0.55"><title>Volume {candle["volume"]}</title></rect>'
        )
    latest = visible[-1]
    summary = (
        f"Latest: {latest['overpower']} | edge_proxy={latest.get('edge_proxy')} | "
        f"volume_ratio={latest.get('volume_ratio')} | momentum={latest.get('momentum_score')} | "
        f"trend={latest.get('trend_score')} | level={latest.get('level_score')}"
    )
    parts.append(
        f'<text x="45" y="585" fill="#f9fafb" font-family="sans-serif" font-size="13">{html.escape(summary)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def load_bars_csv(path: str | Path) -> list[Bar]:
    bars = []
    with Path(path).open(newline="") as handle:
        for row in csv.DictReader(handle):
            if not row.get("volume"):
                raise ValueError("volume column is required; missing volume is not replaced with fake data")
            timestamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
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
    if not bars:
        raise ValueError("no bars found in CSV")
    return bars


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="OHLCV candle-confluence proxy tester")
    parser.add_argument("--csv", required=True, help="CSV with timestamp,open,high,low,close,volume")
    parser.add_argument("--output", required=True, help="JSON output path")
    parser.add_argument("--svg", help="optional transparent-candle SVG output path")
    parser.add_argument("--max-candles", type=int, default=80)
    parser.add_argument("--forward-bars", type=int, default=3)
    parser.add_argument("--min-edge-proxy", type=float, default=0.35)
    parser.add_argument("--min-aligned-indicators", type=int, default=5)
    parser.add_argument("--cost-bps-per-side", type=float, default=0.0)
    args = parser.parse_args(argv)
    config = CandleConfluenceConfig(
        forward_bars=args.forward_bars,
        min_edge_proxy=args.min_edge_proxy,
        min_aligned_indicators=args.min_aligned_indicators,
        cost_bps_per_side=args.cost_bps_per_side,
    )
    bars = load_bars_csv(args.csv)
    candles = candle_confluence_series(bars, config)
    result = backtest_candle_confluence(bars, config)
    payload = {
        "metadata": {
            "data_basis": "OHLCV_proxy",
            "order_flow_genuine": False,
            "edge_status": "unverified_proxy_until_backtested",
        },
        "candles": candles,
        "backtest": result,
    }
    Path(args.output).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
    if args.svg:
        Path(args.svg).write_text(render_confluence_svg(candles, args.max_candles) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

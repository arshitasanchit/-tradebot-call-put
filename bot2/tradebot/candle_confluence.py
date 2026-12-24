from __future__ import annotations

import argparse
import csv
from collections import deque
import html
import json
import math
from dataclasses import dataclass, replace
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
    loss_rate_component: bool = False
    loss_rate_lookback: int = 100
    loss_rate_threshold_pct: float = 55.0
    break_even_exit: bool = False

    def __post_init__(self) -> None:
        for name in (
            "trend_fast_period",
            "trend_slow_period",
            "momentum_period",
            "volume_lookback",
            "level_lookback",
            "atr_period",
            "forward_bars",
            "loss_rate_lookback",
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
            or not 1 <= self.min_aligned_indicators <= 6
        ):
            raise ValueError("min_aligned_indicators must be an integer between 1 and 6")
        if not math.isfinite(self.cost_bps_per_side) or self.cost_bps_per_side < 0:
            raise ValueError("cost_bps_per_side must be finite and non-negative")
        if not isinstance(self.loss_rate_component, bool):
            raise ValueError("loss_rate_component must be boolean")
        if not self.loss_rate_component and self.min_aligned_indicators > 5:
            raise ValueError("min_aligned_indicators=6 requires loss_rate_component")
        if not isinstance(self.break_even_exit, bool):
            raise ValueError("break_even_exit must be boolean")
        if not math.isfinite(self.loss_rate_threshold_pct) or not 0 <= self.loss_rate_threshold_pct <= 100:
            raise ValueError("loss_rate_threshold_pct must be between 0 and 100")
        if self.break_even_exit and 2 * self.cost_bps_per_side / 10000 >= 1:
            raise ValueError("break-even exit requires round-trip cost below 100%")


def _clamp(value: float, minimum: float = -1.0, maximum: float = 1.0) -> float:
    return max(minimum, min(maximum, value))


def _overpower_label(edge_proxy: float, threshold: float) -> str:
    if edge_proxy > 0 and edge_proxy >= threshold:
        return "green"
    if edge_proxy < 0 and -edge_proxy >= threshold:
        return "red"
    return "neutral"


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
        "loss_rate_score": None,
        "green_loss_pct": None,
        "red_loss_pct": None,
        "green_loss_samples": 0,
        "red_loss_samples": 0,
        "loss_rate_direction": None,
        "loss_rate_active": False,
        "loss_rate_threshold_pct": None,
        "loss_rate_basis": None,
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
    loss_rate_values: Sequence[dict | None] | None = None,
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
    loss_rate = loss_rate_values[index] if loss_rate_values is not None else None
    if config.loss_rate_component and (
        loss_rate is None
        or loss_rate.get("green_samples", 0) < config.loss_rate_lookback
        or loss_rate.get("red_samples", 0) < config.loss_rate_lookback
    ):
        return _not_ready(bar, "loss_rate_warmup")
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
    loss_rate_score = None
    green_loss_pct = None
    red_loss_pct = None
    green_loss_samples = 0
    red_loss_samples = 0
    loss_rate_direction = None
    loss_rate_active = False
    loss_rate_threshold_pct = None
    loss_rate_basis = None
    if config.loss_rate_component:
        green_loss_pct = float(loss_rate["green_loss_pct"])
        red_loss_pct = float(loss_rate["red_loss_pct"])
        green_loss_samples = int(loss_rate["green_samples"])
        red_loss_samples = int(loss_rate["red_samples"])
        green_losing = green_loss_pct > config.loss_rate_threshold_pct
        red_losing = red_loss_pct > config.loss_rate_threshold_pct
        if green_losing != red_losing:
            loss_rate_active = True
            if green_losing:
                loss_rate_direction = "red"
                loss_rate_score = -1.0
            else:
                loss_rate_direction = "green"
                loss_rate_score = 1.0
        else:
            loss_rate_score = 0.0
        loss_rate_threshold_pct = config.loss_rate_threshold_pct
        loss_rate_basis = "prior_closed_forward_baseline_trades_by_direction"
    components = {
        "candle": candle_score,
        "volume": volume_score,
        "momentum": momentum_score,
        "trend": trend_score,
        "level": level_score,
    }
    if config.loss_rate_component:
        components["loss_rate"] = loss_rate_score
    edge_proxy = sum(components.values()) / len(components)
    green_overpower = max(0.0, edge_proxy)
    red_overpower = max(0.0, -edge_proxy)
    overpower = _overpower_label(edge_proxy, config.min_edge_proxy)
    aligned_indicators = [
        name
        for name, score in components.items()
        if (overpower == "green" and score > 0) or (overpower == "red" and score < 0)
    ]
    aligned_count = len(aligned_indicators)
    all_aligned = overpower != "neutral" and aligned_count == len(components)
    loss_rate_allowed = not config.loss_rate_component or loss_rate_active
    signal = (
        overpower
        if overpower != "neutral"
        and aligned_count >= config.min_aligned_indicators
        and loss_rate_allowed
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
            "loss_rate_score": loss_rate_score,
            "green_loss_pct": green_loss_pct,
            "red_loss_pct": red_loss_pct,
            "green_loss_samples": green_loss_samples,
            "red_loss_samples": red_loss_samples,
            "loss_rate_direction": loss_rate_direction,
            "loss_rate_active": loss_rate_active,
            "loss_rate_threshold_pct": loss_rate_threshold_pct,
            "loss_rate_basis": loss_rate_basis,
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


def _baseline_loss_rate_values(
    bars: Sequence[Bar], config: CandleConfluenceConfig
) -> list[dict | None]:
    baseline_config = replace(
        config,
        loss_rate_component=False,
        min_aligned_indicators=5,
        break_even_exit=False,
    )
    baseline_candles = candle_confluence_series(bars, baseline_config)
    baseline = _backtest_with_candles(bars, baseline_config, baseline_candles)
    ordered = sorted(
        baseline["trade_records"],
        key=lambda trade: (trade["exit_index"], trade["entry_index"]),
    )
    values: list[dict | None] = [None] * len(bars)
    green = deque(maxlen=config.loss_rate_lookback)
    red = deque(maxlen=config.loss_rate_lookback)
    cursor = 0
    for index in range(len(bars)):
        while cursor < len(ordered) and ordered[cursor]["exit_index"] <= index:
            trade = ordered[cursor]
            if trade["direction"] == "green":
                green.append(trade)
            else:
                red.append(trade)
            cursor += 1
        if len(green) == config.loss_rate_lookback and len(red) == config.loss_rate_lookback:
            values[index] = {
                "green_loss_pct": sum(trade["net_return_pct"] <= 0 for trade in green) / len(green) * 100,
                "red_loss_pct": sum(trade["net_return_pct"] <= 0 for trade in red) / len(red) * 100,
                "green_samples": len(green),
                "red_samples": len(red),
            }
    return values


def candle_confluence_series(
    bars: Sequence[Bar],
    config: CandleConfluenceConfig | None = None,
    loss_rate_values: Sequence[dict | None] | None = None,
) -> list[dict]:
    config = config or CandleConfluenceConfig()
    _validate_bars(bars)
    if config.loss_rate_component and loss_rate_values is None:
        loss_rate_values = _baseline_loss_rate_values(bars, config)
    if loss_rate_values is not None and len(loss_rate_values) != len(bars):
        raise ValueError("loss_rate_values must match bars length")
    closes = [bar.close for bar in bars]
    fast_ema = ema(closes, config.trend_fast_period)
    slow_ema = ema(closes, config.trend_slow_period)
    atr_series = _atr_series(bars, config.atr_period)
    return [
        _features_at(bars, index, config, fast_ema, slow_ema, atr_series, loss_rate_values)
        for index in range(len(bars))
    ]


def candle_confluence_features(
    bars: Sequence[Bar],
    config: CandleConfluenceConfig | None = None,
    loss_rate_values: Sequence[dict | None] | None = None,
) -> dict:
    if not bars:
        raise ValueError("at least one bar is required")
    return candle_confluence_series(bars, config, loss_rate_values)[-1]


def _find_break_even_exit(
    bars: Sequence[Bar],
    entry_index: int,
    scheduled_exit_index: int,
    direction: int,
    break_even_price: float,
    round_trip_cost: float,
) -> tuple[int, float] | None:
    start_index = entry_index + (1 if round_trip_cost == 0 else 0)
    for index in range(start_index, scheduled_exit_index + 1):
        bar = bars[index]
        if direction == 1:
            if bar.open >= break_even_price:
                return index, bar.open
            if bar.high >= break_even_price:
                return index, break_even_price
        else:
            if bar.open <= break_even_price:
                return index, bar.open
            if bar.low <= break_even_price:
                return index, break_even_price
    return None


def _backtest_with_candles(
    bars: Sequence[Bar], config: CandleConfluenceConfig, candles: Sequence[dict]
) -> dict:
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
        scheduled_exit_index = entry_index + config.forward_bars - 1
        if scheduled_exit_index >= len(bars):
            continue
        direction = 1 if candle["signal"] == "green" else -1
        entry_price = bars[entry_index].open
        break_even_price = entry_price * (1 + direction * round_trip_cost)
        exit_index = scheduled_exit_index
        exit_price = bars[scheduled_exit_index].close
        exit_reason = "forward_bars"
        exit_price_basis = "scheduled_close"
        if config.break_even_exit:
            break_even_hit = _find_break_even_exit(
                bars,
                entry_index,
                scheduled_exit_index,
                direction,
                break_even_price,
                round_trip_cost,
            )
            if break_even_hit is not None:
                exit_index, exit_price = break_even_hit
                exit_reason = "break_even"
                exit_price_basis = "open_or_level_touch"
        gross_return = direction * (exit_price - entry_price) / entry_price
        net_return = gross_return - round_trip_cost
        trades.append(
            {
                "signal_index": index,
                "signal_timestamp": candle["timestamp"],
                "entry_index": entry_index,
                "entry_timestamp": _timestamp(bars[entry_index].timestamp),
                "entry_price": entry_price,
                "scheduled_exit_index": scheduled_exit_index,
                "scheduled_exit_timestamp": _timestamp(bars[scheduled_exit_index].timestamp),
                "scheduled_exit_price": bars[scheduled_exit_index].close,
                "break_even_price": break_even_price,
                "exit_index": exit_index,
                "exit_timestamp": _timestamp(bars[exit_index].timestamp),
                "exit_price": exit_price,
                "exit_reason": exit_reason,
                "exit_price_basis": exit_price_basis,
                "direction": "green" if direction == 1 else "red",
                "edge_proxy": candle["edge_proxy"],
                "green_loss_pct": candle.get("green_loss_pct"),
                "red_loss_pct": candle.get("red_loss_pct"),
                "green_loss_samples": candle.get("green_loss_samples", 0),
                "red_loss_samples": candle.get("red_loss_samples", 0),
                "loss_rate_direction": candle.get("loss_rate_direction"),
                "loss_rate_active": candle.get("loss_rate_active", False),
                "gross_return_pct": gross_return * 100,
                "net_return_pct": net_return * 100,
                "round_trip_cost_bps": 2 * config.cost_bps_per_side,
            }
        )
        next_allowed = exit_index

    wins = [trade for trade in trades if trade["net_return_pct"] > 0]
    losses = [trade for trade in trades if trade["net_return_pct"] <= 0]
    break_even_exits = sum(trade["exit_reason"] == "break_even" for trade in trades)
    break_even_trades = sum(abs(trade["net_return_pct"]) <= 1e-8 for trade in trades)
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
        "loss_rate_component_enabled": config.loss_rate_component,
        "loss_rate_lookback": config.loss_rate_lookback,
        "loss_rate_threshold_pct": config.loss_rate_threshold_pct,
        "loss_rate_basis": (
            f"prior_{config.loss_rate_lookback}_closed_forward_baseline_trades_by_direction"
            if config.loss_rate_component
            else None
        ),
        "break_even_exit_enabled": config.break_even_exit,
        "break_even_exits": break_even_exits,
        "break_even_trades": break_even_trades,
        "break_even_net_tolerance_pct": 1e-8,
        "break_even_price_rule": "long=entry*(1+round_trip_cost); short=entry*(1-round_trip_cost)",
        "entry_rule": "signal at closed bar; enter at next bar open",
        "exit_rule": "scheduled close of entry bar + forward_bars - 1; optional earlier break-even touch",
        "trade_records": trades,
    }


def backtest_candle_confluence(
    bars: Sequence[Bar],
    config: CandleConfluenceConfig | None = None,
    loss_rate_values: Sequence[dict | None] | None = None,
) -> dict:
    config = config or CandleConfluenceConfig()
    candles = candle_confluence_series(bars, config, loss_rate_values)
    return _backtest_with_candles(bars, config, candles)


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
    parser.add_argument("--loss-rate-component", action="store_true")
    parser.add_argument("--loss-rate-lookback", type=int, default=100)
    parser.add_argument("--loss-rate-threshold-pct", type=float, default=55.0)
    parser.add_argument("--break-even-exit", action="store_true")
    args = parser.parse_args(argv)
    config = CandleConfluenceConfig(
        forward_bars=args.forward_bars,
        min_edge_proxy=args.min_edge_proxy,
        min_aligned_indicators=args.min_aligned_indicators,
        cost_bps_per_side=args.cost_bps_per_side,
        loss_rate_component=args.loss_rate_component,
        loss_rate_lookback=args.loss_rate_lookback,
        loss_rate_threshold_pct=args.loss_rate_threshold_pct,
        break_even_exit=args.break_even_exit,
    )
    bars = load_bars_csv(args.csv)
    candles = candle_confluence_series(bars, config)
    result = _backtest_with_candles(bars, config, candles)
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

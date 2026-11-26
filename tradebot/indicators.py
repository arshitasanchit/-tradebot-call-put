from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class Bar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

    @property
    def ohlc4(self) -> float:
        return (self.open + self.high + self.low + self.close) / 4.0


def ema(values: Iterable[float], period: int) -> List[Optional[float]]:
    values = list(values)
    out: List[Optional[float]] = [None] * len(values)
    if len(values) < period:
        return out
    seed = sum(values[:period]) / period
    out[period - 1] = seed
    k = 2.0 / (period + 1)
    prev = seed
    for i in range(period, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def session_key(ts: datetime) -> str:
    if ts.tzinfo is None:
        dt = ts.replace(tzinfo=timezone.utc)
    else:
        dt = ts.astimezone(timezone.utc)
    return dt.strftime("%Y-%m-%d")


def filter_closed_bars(bars: List[Bar], now: datetime, timeframe_minutes: int = 3) -> List[Bar]:
    out = []
    for bar in bars:
        ts = bar.timestamp if bar.timestamp.tzinfo else bar.timestamp.replace(tzinfo=timezone.utc)
        if ts + timedelta(minutes=timeframe_minutes) <= now:
            out.append(bar)
    return out


def session_vwap(bars: List[Bar]) -> List[Optional[float]]:
    out: List[Optional[float]] = []
    cum_pv = 0.0
    cum_v = 0.0
    current_session: Optional[str] = None
    for bar in bars:
        key = session_key(bar.timestamp)
        if key != current_session:
            current_session = key
            cum_pv = 0.0
            cum_v = 0.0
        src = bar.ohlc4
        vol = bar.volume if bar.volume > 0 else 0.0
        cum_pv += src * vol
        cum_v += vol
        out.append(cum_pv / cum_v if cum_v > 0 else None)
    return out


def detect_cross(ema_series: List[Optional[float]], vwap_series: List[Optional[float]]) -> Optional[str]:
    if len(ema_series) < 2 or len(vwap_series) < 2:
        return None
    prev_e, curr_e = ema_series[-2], ema_series[-1]
    prev_v, curr_v = vwap_series[-2], vwap_series[-1]
    if None in (prev_e, curr_e, prev_v, curr_v):
        return None
    prev_diff = prev_e - prev_v
    curr_diff = curr_e - curr_v
    if prev_diff <= 0 and curr_diff > 0:
        return "cross_up"
    if prev_diff >= 0 and curr_diff < 0:
        return "cross_down"
    return None

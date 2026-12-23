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


def adx(bars: List[Bar], period: int = 14) -> Optional[float]:
    if len(bars) < period * 2:
        return None
    trs, plus_dm, minus_dm = [], [], []
    for i in range(1, len(bars)):
        h, l, pc = bars[i].high, bars[i].low, bars[i - 1].close
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
        up, dn = h - bars[i - 1].high, bars[i - 1].low - l
        plus_dm.append(up if up > dn and up > 0 else 0.0)
        minus_dm.append(dn if dn > up and dn > 0 else 0.0)
    tr = sum(trs[-period:]) / period
    pdm = sum(plus_dm[-period:]) / period
    mdm = sum(minus_dm[-period:]) / period
    if tr <= 0:
        return None
    pdi = 100 * pdm / tr
    mdi = 100 * mdm / tr
    denom = pdi + mdi
    if denom <= 0:
        return None
    return 100 * abs(pdi - mdi) / denom


def macd_hist(closes: List[float]) -> Optional[float]:
    e12 = ema(closes, 12)
    e26 = ema(closes, 26)
    if e12 is None or e26 is None:
        return None
    pairs = [a - b for a, b in zip(e12, e26) if a is not None and b is not None]
    if len(pairs) < 11:
        return None
    sig = ema(pairs, 9)
    if sig is None or sig[-1] is None or sig[-2] is None or len(pairs) < 2:
        return None
    return (pairs[-1] - sig[-1]) - (pairs[-2] - sig[-2])


def rsi(closes: List[float], period: int = 14) -> Optional[float]:
    values = list(closes)
    if len(values) < period + 1:
        return None
    gains = 0.0
    losses = 0.0
    for i in range(len(values) - period, len(values)):
        diff = values[i] - values[i - 1]
        if diff > 0:
            gains += diff
        else:
            losses -= diff
    if losses == 0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + gains / losses)


def trend_r2(closes: List[float], period: int = 20) -> Optional[float]:
    values = list(closes)[-period:]
    if len(values) < 3:
        return None
    n = len(values)
    xs = list(range(n))
    mx = sum(xs) / n
    my = sum(values) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, values))
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return None
    ss_tot = sum((y - my) ** 2 for y in values)
    if ss_tot <= 0:
        return None
    ss_res = sum((y - (num / den * (x - mx) + my)) ** 2 for x, y in zip(xs, values))
    return 1.0 - ss_res / ss_tot


def volume_at_price_ratio(bars: List, lookback: int = 60, buckets: int = 24) -> Optional[float]:
    segment = list(bars)[-lookback:]
    if len(segment) < 3:
        return None
    low = min(x.low for x in segment)
    high = max(x.high for x in segment)
    rng = high - low
    if rng <= 0:
        return None
    width = rng / buckets
    profile = [0.0] * buckets
    for bar in segment:
        if bar.volume is None or bar.volume <= 0:
            continue
        lo_i = max(0, int((bar.low - low) / width))
        hi_i = min(buckets - 1, int((bar.high - low) / width))
        span = hi_i - lo_i + 1
        for i in range(lo_i, hi_i + 1):
            profile[i] += bar.volume / span
    peak = max(profile)
    if peak <= 0:
        return None
    idx = min(buckets - 1, max(0, int((segment[-1].close - low) / width)))
    return profile[idx] / peak


def round_number_dist(bars: List, grid: float = 5.0, atr_period: int = 14) -> Optional[float]:
    if len(bars) < atr_period + 1 or grid <= 0:
        return None
    trs = []
    for i in range(len(bars) - atr_period, len(bars)):
        h, l, pc = bars[i].high, bars[i].low, bars[i - 1].close
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    atr = sum(trs) / len(trs)
    if atr <= 0:
        return None
    nearest = round(bars[-1].close / grid) * grid
    return abs(bars[-1].close - nearest) / atr

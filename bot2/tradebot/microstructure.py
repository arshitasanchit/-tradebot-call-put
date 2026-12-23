from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable, Iterable, Mapping, Optional, Sequence


def _utc(value) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    else:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _number(value, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if result != result or result in (float("inf"), float("-inf")):
        raise ValueError(f"{name} must be finite")
    return result


def _level(level, name: str) -> tuple[float, float]:
    if isinstance(level, Mapping):
        price = level.get("price")
        quantity = level.get("quantity", level.get("size"))
    else:
        try:
            price, quantity = level
        except (TypeError, ValueError) as exc:
            raise ValueError(f"invalid {name} level") from exc
    price_value = _number(price, f"{name} price")
    quantity_value = _number(quantity, f"{name} quantity")
    if price_value <= 0 or quantity_value < 0:
        raise ValueError(f"invalid {name} level")
    return price_value, quantity_value


def order_book_features(snapshot: Mapping, levels: int = 5) -> dict:
    if levels < 1:
        raise ValueError("levels must be positive")
    bids = sorted(
        (_level(x, "bid") for x in snapshot.get("bids", [])),
        key=lambda x: x[0],
        reverse=True,
    )[:levels]
    asks = sorted(
        (_level(x, "ask") for x in snapshot.get("asks", [])),
        key=lambda x: x[0],
    )[:levels]
    if not bids or not asks:
        raise ValueError("order book needs bids and asks")
    best_bid, best_bid_qty = bids[0]
    best_ask, best_ask_qty = asks[0]
    if best_bid >= best_ask:
        raise ValueError("best bid must be below best ask")
    bid_depth = sum(x[1] for x in bids)
    ask_depth = sum(x[1] for x in asks)
    total_depth = bid_depth + ask_depth
    midpoint = (best_bid + best_ask) / 2.0
    microprice_denominator = best_bid_qty + best_ask_qty
    return {
        "bid_ask_imbalance": (bid_depth - ask_depth) / total_depth if total_depth else None,
        "spread_bps": (best_ask - best_bid) / midpoint * 10000.0,
        "microprice": (
            (best_bid * best_ask_qty + best_ask * best_bid_qty) / microprice_denominator
            if microprice_denominator
            else midpoint
        ),
        "levels": min(levels, len(bids), len(asks)),
    }


def _trade_side(trade: Mapping) -> str:
    if "aggressor_side" in trade:
        side = str(trade["aggressor_side"]).lower()
        if side in ("buy", "buyer", "buyer_initiated"):
            return "buy"
        if side in ("sell", "seller", "seller_initiated"):
            return "sell"
    if "buyer_initiated" in trade:
        value = trade["buyer_initiated"]
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in ("true", "yes", "1"):
                return "buy"
            if normalized in ("false", "no", "0"):
                return "sell"
            raise ValueError("invalid buyer_initiated value")
        return "buy" if bool(value) else "sell"
    raise ValueError(
        "trade needs explicit aggressor_side or buyer_initiated; order_side is not market initiation"
    )


def order_flow_features(
    trades: Iterable[Mapping],
    as_of,
    lookback_minutes: int = 60,
) -> dict:
    if lookback_minutes < 0:
        raise ValueError("lookback_minutes cannot be negative")
    cutoff = _utc(as_of)
    start = cutoff - timedelta(minutes=lookback_minutes)
    cumulative_delta = 0.0
    window_buy = 0.0
    window_sell = 0.0
    window_count = 0
    for trade in trades:
        timestamp = _utc(trade["timestamp"])
        if timestamp > cutoff:
            continue
        quantity = _number(trade.get("quantity", trade.get("size")), "trade quantity")
        if quantity <= 0:
            raise ValueError("trade quantity must be positive")
        quantity_unit = trade.get("quantity_unit")
        if quantity_unit == "lots":
            lot_size = _number(trade.get("lot_size"), "lot size")
            if lot_size <= 0 or lot_size != int(lot_size):
                raise ValueError("lot size must be a positive integer")
            quantity *= lot_size
        elif quantity_unit not in (None, "shares"):
            raise ValueError("trade quantity_unit must be shares or lots")
        side = _trade_side(trade)
        signed_quantity = quantity if side == "buy" else -quantity
        cumulative_delta += signed_quantity
        if timestamp >= start:
            window_count += 1
            if side == "buy":
                window_buy += quantity
            else:
                window_sell += quantity
    window_total = window_buy + window_sell
    return {
        "cumulative_delta_volume": cumulative_delta,
        "window_delta_volume": window_buy - window_sell,
        "order_flow_imbalance": (window_buy - window_sell) / window_total if window_total else None,
        "buy_volume": window_buy,
        "sell_volume": window_sell,
        "trade_count": window_count,
        "as_of": cutoff,
    }


_POSITIVE_WORDS = {
    "beat", "beats", "bullish", "gain", "gains", "growth", "outperform",
    "outperforms", "positive", "profit", "profits", "rally", "record", "rise",
    "rises", "strong", "surge", "upgrade", "upgraded",
}
_NEGATIVE_WORDS = {
    "bearish", "crash", "cut", "cuts", "decline", "declines", "fall", "falls",
    "falling", "loss", "losses", "miss", "misses", "recession", "risk", "weak",
    "weakness", "warning", "downgrade", "downgraded",
}


def lexicon_sentiment(text: str) -> float:
    words = re.findall(r"[a-z]+", str(text).lower())
    positive = sum(word in _POSITIVE_WORDS for word in words)
    negative = sum(word in _NEGATIVE_WORDS for word in words)
    total = positive + negative
    return (positive - negative) / total if total else 0.0


def news_features(
    items: Iterable[Mapping],
    as_of,
    lookback_minutes: int = 60,
    allow_lexicon_proxy: bool = False,
) -> dict:
    if lookback_minutes < 0:
        raise ValueError("lookback_minutes cannot be negative")
    cutoff = _utc(as_of)
    start = cutoff - timedelta(minutes=lookback_minutes)
    scores = []
    sources = set()
    positive = 0
    negative = 0
    count = 0
    missing_sentiment = 0
    for item in items:
        timestamp = _utc(item["timestamp"])
        if timestamp > cutoff or timestamp < start:
            continue
        count += 1
        if item.get("sentiment") is not None:
            score = _number(item["sentiment"], "news sentiment")
            if not -1.0 <= score <= 1.0:
                raise ValueError("news sentiment must be between -1 and 1")
            sources.add(str(item.get("sentiment_source") or "provided"))
        elif allow_lexicon_proxy:
            text = " ".join(str(item.get(key, "")) for key in ("title", "text", "description"))
            if not text.strip():
                missing_sentiment += 1
                continue
            score = lexicon_sentiment(text)
            sources.add("lexicon_proxy")
        else:
            missing_sentiment += 1
            continue
        scores.append(score)
        positive += score > 0
        negative += score < 0
    if missing_sentiment and not allow_lexicon_proxy:
        average_sentiment = None
    else:
        average_sentiment = sum(scores) / len(scores) if scores else None
    if not sources:
        sentiment_source = "unavailable"
    elif len(sources) == 1:
        sentiment_source = next(iter(sources))
    else:
        sentiment_source = "mixed"
    return {
        "event_count": count,
        "average_sentiment": average_sentiment,
        "positive_count": positive,
        "negative_count": negative,
        "missing_sentiment_count": missing_sentiment,
        "sentiment_source": sentiment_source,
        "as_of": cutoff,
    }


def _bar_value(bar, name: str):
    if isinstance(bar, Mapping):
        return bar.get(name)
    return getattr(bar, name, None)


def ohlcv_pressure_proxy(bars: Sequence, lookback: int = 20) -> dict:
    if lookback < 1:
        raise ValueError("lookback must be positive")
    segment = list(bars)[-lookback:]
    if not segment:
        return {"pressure_proxy": None, "relative_volume": None, "bar_count": 0}
    locations = []
    volumes = []
    for bar in segment:
        high = _number(_bar_value(bar, "high"), "bar high")
        low = _number(_bar_value(bar, "low"), "bar low")
        close = _number(_bar_value(bar, "close"), "bar close")
        if high < low or not low <= close <= high:
            raise ValueError("invalid OHLC bar")
        locations.append((close - low) / (high - low) if high > low else 0.5)
        volume = _bar_value(bar, "volume")
        volumes.append(max(0.0, _number(volume or 0, "bar volume")))
    total_volume = sum(volumes)
    if total_volume:
        weighted_location = sum(x * v for x, v in zip(locations, volumes)) / total_volume
    else:
        weighted_location = sum(locations) / len(locations)
    average_volume = total_volume / len(volumes)
    last_volume = volumes[-1]
    return {
        "pressure_proxy": 2.0 * weighted_location - 1.0,
        "relative_volume": last_volume / average_volume if average_volume else None,
        "bar_count": len(segment),
    }


@dataclass(frozen=True)
class MicrostructureConfig:
    min_book_imbalance: Optional[float] = None
    min_flow_imbalance: Optional[float] = None
    min_news_sentiment: Optional[float] = None
    min_proxy_pressure: Optional[float] = None
    allow_lexicon_news_proxy: bool = False
    lookback_minutes: int = 60
    proxy_lookback: int = 20

    @property
    def enabled(self) -> bool:
        return any(value is not None for value in (
            self.min_book_imbalance,
            self.min_flow_imbalance,
            self.min_news_sentiment,
            self.min_proxy_pressure,
        ))


class MicrostructureEntryFilter:
    def __init__(
        self,
        config: Optional[MicrostructureConfig] = None,
        order_book_provider: Optional[Callable] = None,
        trade_provider: Optional[Callable] = None,
        news_provider: Optional[Callable] = None,
    ):
        self.config = config or MicrostructureConfig()
        self.order_book_provider = order_book_provider
        self.trade_provider = trade_provider
        self.news_provider = news_provider

    @staticmethod
    def _direction(value) -> str:
        value = getattr(value, "value", value)
        value = str(value).lower()
        if value in ("call", "long", "buy", "up"):
            return "call"
        if value in ("put", "short", "sell", "down"):
            return "put"
        raise ValueError(f"unknown direction: {value}")

    @staticmethod
    def _allowed(direction: str, value: Optional[float], threshold: Optional[float]) -> bool:
        if threshold is None:
            return True
        if value is None:
            return False
        return value >= threshold if direction == "call" else value <= -threshold

    def __call__(self, direction, bars: Sequence) -> bool:
        if not self.config.enabled:
            return True
        if not bars:
            return False
        direction = self._direction(direction)
        as_of = _utc(_bar_value(bars[-1], "timestamp"))
        config = self.config
        if config.min_book_imbalance is not None:
            snapshot = self.order_book_provider(as_of) if self.order_book_provider else None
            if snapshot is None:
                return False
            try:
                snapshot_timestamp = _utc(snapshot["timestamp"])
            except (KeyError, TypeError, ValueError):
                return False
            if snapshot_timestamp > as_of:
                return False
            features = order_book_features(snapshot)
            if not self._allowed(direction, features["bid_ask_imbalance"], config.min_book_imbalance):
                return False
        if config.min_flow_imbalance is not None:
            trades = self.trade_provider(as_of) if self.trade_provider else None
            if trades is None:
                return False
            features = order_flow_features(trades, as_of, config.lookback_minutes)
            if not self._allowed(direction, features["order_flow_imbalance"], config.min_flow_imbalance):
                return False
        if config.min_news_sentiment is not None:
            items = self.news_provider(as_of) if self.news_provider else None
            if items is None:
                return False
            features = news_features(
                items,
                as_of,
                config.lookback_minutes,
                allow_lexicon_proxy=config.allow_lexicon_news_proxy,
            )
            if not self._allowed(direction, features["average_sentiment"], config.min_news_sentiment):
                return False
        if config.min_proxy_pressure is not None:
            features = ohlcv_pressure_proxy(bars, config.proxy_lookback)
            if not self._allowed(direction, features["pressure_proxy"], config.min_proxy_pressure):
                return False
        return True

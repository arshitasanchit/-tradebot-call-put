from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone
from typing import Iterable, Mapping

from .contract_master import ContractLotSizeMaster


_INDIA_TIME = timezone(timedelta(hours=5, minutes=30))
_GDELT_COMPACT = re.compile(r"^\d{14}$")


def _get(record, *names: str, default=None):
    for name in names:
        if isinstance(record, Mapping):
            value = record.get(name)
        else:
            value = getattr(record, name, None)
        if value is not None:
            return value
    return default


def _number(value, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def _timezone(value):
    if value is None:
        raise ValueError("timestamp timezone must be explicitly provided")
    if isinstance(value, str):
        from zoneinfo import ZoneInfo

        return ZoneInfo(value)
    return value


def parse_timestamp(value, naive_timezone=timezone.utc) -> datetime:
    if value is None:
        raise ValueError("timestamp is required")
    if isinstance(value, datetime):
        parsed = value
    else:
        text = str(value).strip()
        if not text:
            raise ValueError("timestamp is required")
        if _GDELT_COMPACT.fullmatch(text):
            try:
                parsed = datetime.strptime(text, "%Y%m%d%H%M%S")
            except ValueError as exc:
                raise ValueError("invalid GDELT seendate") from exc
            return parsed.replace(tzinfo=timezone.utc)
        parsed = None
        for fmt in (
            "%d-%b-%Y %H:%M:%S.%f",
            "%d-%b-%Y %H:%M:%S",
            "%Y%m%dT%H%M%S%z",
            "%Y%m%dT%H%M%S",
        ):
            try:
                parsed = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue
        if parsed is None:
            try:
                epoch = float(text)
            except ValueError:
                try:
                    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
                except ValueError as exc:
                    raise ValueError(f"unsupported timestamp: {text}") from exc
            else:
                magnitude = abs(epoch)
                if magnitude >= 1e14:
                    epoch /= 1e6
                elif magnitude >= 1e11:
                    epoch /= 1e3
                try:
                    return datetime.fromtimestamp(epoch, timezone.utc)
                except (OverflowError, OSError, ValueError) as exc:
                    raise ValueError(f"invalid epoch timestamp: {text}") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=_timezone(naive_timezone))
    return parsed.astimezone(timezone.utc)


def nse_jiffies_to_datetime(value, epoch_timezone) -> datetime:
    epoch_timezone = _timezone(epoch_timezone)
    jiffies = _number(value, "NSE jiffies")
    if jiffies < 0:
        raise ValueError("NSE jiffies cannot be negative")
    parsed = datetime(1980, 1, 1, tzinfo=epoch_timezone) + timedelta(
        seconds=jiffies / 65536.0
    )
    return parsed.astimezone(timezone.utc)


def _depth_level(price, quantity, name: str) -> dict:
    price_value = _number(price, f"{name} price")
    quantity_value = _number(quantity, f"{name} quantity")
    if price_value <= 0 or quantity_value < 0:
        raise ValueError(f"invalid {name} level")
    return {"price": price_value, "quantity": quantity_value}


def _upstox_feed_parts(feed, instrument_key=None):
    if feed is None:
        raise ValueError("Upstox feed is required")
    envelope_timestamp = _get(feed, "currentTs", "timestamp", "datetime")
    feeds = _get(feed, "feeds")
    if feeds is not None:
        if isinstance(feeds, Mapping):
            keys = list(feeds.keys())
            if instrument_key is None:
                if len(keys) != 1:
                    raise ValueError("instrument_key is required for multiple Upstox feeds")
                instrument_key = keys[0]
            selected = _get(feeds, instrument_key)
        else:
            selected = _get(feeds, instrument_key) if instrument_key is not None else None
        if selected is None:
            raise ValueError("selected Upstox instrument feed is missing")
        feed = selected
    full_feed = _get(feed, "fullFeed", "full_feed")
    container = full_feed if full_feed is not None else feed
    market_feed = _get(container, "marketFF", "market_ff")
    if market_feed is None:
        market_feed = container
    return market_feed, container, envelope_timestamp


def order_book_from_upstox(feed: Mapping, timestamp=None, instrument_key=None) -> dict:
    market_feed, container, envelope_timestamp = _upstox_feed_parts(feed, instrument_key)
    raw_timestamp = timestamp if timestamp is not None else envelope_timestamp
    if raw_timestamp is None:
        raw_timestamp = _get(market_feed, "currentTs", "timestamp", "datetime")
    if raw_timestamp is None:
        raise ValueError("Upstox feed needs currentTs or an explicit timestamp")
    market_level = _get(market_feed, "marketLevel", "market_level", default={}) or {}
    quotes = _get(market_level, "bidAskQuote", "bid_ask_quote", default=[])
    if not quotes:
        quotes = _get(market_feed, "bidAskQuote", "bid_ask_quote", default=[]) or []
    bids = []
    asks = []
    for quote in quotes or []:
        if not any(
            _get(quote, name) is not None
            for name in ("bidP", "bid_price", "bidQ", "bid_quantity", "askP", "ask_price", "askQ", "ask_quantity")
        ):
            raise ValueError("invalid Upstox depth quote")
        bid_price = _get(quote, "bidP", "bid_price")
        bid_quantity = _get(quote, "bidQ", "bid_quantity")
        ask_price = _get(quote, "askP", "ask_price")
        ask_quantity = _get(quote, "askQ", "ask_quantity")
        if (bid_price is None) != (bid_quantity is None):
            raise ValueError("incomplete Upstox bid quote")
        if (ask_price is None) != (ask_quantity is None):
            raise ValueError("incomplete Upstox ask quote")
        if bid_price is not None:
            bids.append(_depth_level(bid_price, bid_quantity, "bid"))
        if ask_price is not None:
            asks.append(_depth_level(ask_price, ask_quantity, "ask"))
    first_depth = _get(market_feed, "firstDepth", "first_depth")
    if first_depth is None:
        first_depth = _get(container, "firstDepth", "first_depth", default={}) or {}
    if not bids:
        bid_price = _get(first_depth, "bidP", "bid_price")
        bid_quantity = _get(first_depth, "bidQ", "bid_quantity")
        if bid_price is not None and bid_quantity is not None:
            bids.append(_depth_level(bid_price, bid_quantity, "bid"))
    if not asks:
        ask_price = _get(first_depth, "askP", "ask_price")
        ask_quantity = _get(first_depth, "askQ", "ask_quantity")
        if ask_price is not None and ask_quantity is not None:
            asks.append(_depth_level(ask_price, ask_quantity, "ask"))
    if not bids or not asks:
        raise ValueError("Upstox feed needs bid and ask depth")
    bids.sort(key=lambda level: level["price"], reverse=True)
    asks.sort(key=lambda level: level["price"])
    if bids[0]["price"] >= asks[0]["price"]:
        raise ValueError("Upstox feed has a crossed market")
    return {
        "timestamp": parse_timestamp(raw_timestamp),
        "bids": bids,
        "asks": asks,
        "source": "upstox_market_data_v3",
    }


def order_flow_from_upstox_order_history(trades: Iterable[Mapping]) -> list[dict]:
    result = []
    for trade in trades:
        timestamp = _get(
            trade,
            "exchange_timestamp",
            "order_timestamp",
            "timestamp",
            "datetime",
        )
        if timestamp is None:
            raise ValueError("Upstox trade needs exchange_timestamp")
        quantity_value = _get(trade, "quantity", "size", "trade_quantity", "qty")
        if quantity_value is None:
            raise ValueError("Upstox trade needs quantity")
        quantity = _number(quantity_value, "trade quantity")
        if quantity <= 0:
            raise ValueError("trade quantity must be positive")
        record = {
            "timestamp": parse_timestamp(timestamp, naive_timezone=_INDIA_TIME),
            "quantity": quantity,
            "source": "upstox_user_order_history",
            "side_role": "user_order",
        }
        optional = {
            "price": _get(trade, "average_price", "price", "fillprice", "fill_price"),
            "order_side": _get(trade, "transaction_type", "order_side", "side"),
            "trade_id": _get(trade, "trade_id"),
            "order_id": _get(trade, "order_id", "exchange_order_id"),
            "exchange_order_id": _get(trade, "exchange_order_id"),
            "trading_symbol": _get(trade, "trading_symbol"),
            "instrument_token": _get(trade, "instrument_token"),
        }
        for key, value in optional.items():
            if value is not None:
                record[key] = value
        for side_key in ("aggressor_side", "buyer_initiated"):
            value = _get(trade, side_key)
            if value is not None:
                record[side_key] = value
                record["side_role"] = "provided_initiation"
        result.append(record)
    return result


def _nse_timestamp(record, epoch_timezone, order: bool = False) -> datetime:
    epoch_timezone = _timezone(epoch_timezone)
    if order:
        jiffies = _get(
            record,
            "Transaction Time (Jiffies)",
            "transaction_time_jiffies",
        )
        fallback = _get(record, "timestamp", "datetime")
    else:
        jiffies = _get(
            record,
            "Trade Time (Jiffies)",
            "trade_time_jiffies",
        )
        fallback = _get(record, "timestamp", "datetime")
    if jiffies is not None:
        return nse_jiffies_to_datetime(jiffies, epoch_timezone)
    if fallback is None:
        raise ValueError("NSE record needs a jiffies or timestamp field")
    return parse_timestamp(fallback, naive_timezone=epoch_timezone)


def _nse_price(record, official_names, canonical_names):
    official = _get(record, *official_names)
    if official is not None:
        return _number(official, "NSE price") / 100.0
    canonical = _get(record, *canonical_names)
    return _number(canonical, "price") if canonical is not None else None


def _nse_quantity(record, official_names, canonical_names, name: str):
    value = _get(record, *official_names)
    if value is None:
        value = _get(record, *canonical_names)
    if value is None:
        raise ValueError(f"NSE record needs {name}")
    result = _number(value, name)
    if result <= 0:
        raise ValueError(f"{name} must be positive")
    return result


def _nse_option_fields(record) -> dict:
    fields = {
        "symbol": _get(record, "Symbol", "symbol"),
        "instrument": _get(record, "Instrument", "instrument"),
        "expiry": _get(record, "Expiry Date", "expiry", "expiry_date"),
        "option_type": _get(record, "Option Type", "option_type"),
    }
    return {key: value for key, value in fields.items() if value is not None}


def _nse_contract_for_lot_size(record) -> dict:
    contract = _nse_option_fields(record)
    contract["strike"] = _nse_price(
        record, ("Strike Price", "strike_price"), ("strike",)
    )
    record_date = _get(record, "trade_date", "Trade Date", "trade_date_iso")
    if record_date is not None:
        contract["trade_date"] = record_date
    return contract


def _validate_quantity_unit(quantity_unit: str) -> str:
    if quantity_unit not in ("shares", "lots"):
        raise ValueError("quantity_unit must be shares or lots")
    return quantity_unit


def _validate_nse_lot_master(quantity_unit: str, contract_master) -> None:
    if quantity_unit == "lots" and not isinstance(
        contract_master, ContractLotSizeMaster
    ):
        raise ValueError("NSE lots require a ContractLotSizeMaster with dated lot sizes")


def _nse_lot_details(record, quantity_unit: str, contract_master, trade_date):
    if quantity_unit != "lots":
        return None
    return contract_master.details(_nse_contract_for_lot_size(record), trade_date)


def _nse_add_lot_metadata(record: dict, details) -> None:
    if details is None:
        return
    record["lot_size"] = details["lot_size"]
    record["lot_size_source"] = details["lot_size_source"]
    record["lot_size_trade_date"] = details["trade_date"].isoformat()


def order_flow_from_nse_fao_trades(
    trades: Iterable[Mapping],
    epoch_timezone,
    quantity_unit: str,
    *,
    contract_master=None,
    trade_date=None,
) -> list[dict]:
    quantity_unit = _validate_quantity_unit(quantity_unit)
    _validate_nse_lot_master(quantity_unit, contract_master)
    result = []
    for trade in trades:
        details = _nse_lot_details(trade, quantity_unit, contract_master, trade_date)
        lot_size = details["lot_size"] if details else 1
        record = {
            "timestamp": _nse_timestamp(trade, epoch_timezone),
            "quantity": _nse_quantity(
                trade,
                ("Trade Quantity", "trade_quantity"),
                ("quantity", "size"),
                "trade quantity",
            )
            * lot_size,
            "quantity_unit": "shares" if details else quantity_unit,
            "source": "nse_fao_historical_trades",
        }
        _nse_add_lot_metadata(record, details)
        price = _nse_price(trade, ("Trade Price", "trade_price"), ("price",))
        strike = _nse_price(trade, ("Strike Price", "strike_price"), ("strike",))
        if price is not None:
            record["price"] = price
        if strike is not None:
            record["strike"] = strike
        record.update(_nse_option_fields(trade))
        optional = {
            "trade_id": _get(trade, "Trade Number", "trade_number", "trade_id"),
            "buy_order_number": _get(trade, "Buy Order Number", "buy_order_number"),
            "sell_order_number": _get(trade, "Sell Order Number", "sell_order_number"),
            "buy_algo_indicator": _get(trade, "Buy Algo Indicator", "buy_algo_indicator"),
            "sell_algo_indicator": _get(trade, "Sell Algo Indicator", "sell_algo_indicator"),
            "buy_client_identity": _get(trade, "Buy Client Identity", "buy_client_identity"),
            "sell_client_identity": _get(trade, "Sell Client Identity", "sell_client_identity"),
            "side_method": _get(trade, "side_method"),
        }
        for key, value in optional.items():
            if value is not None:
                record[key] = value
        for side_key in ("aggressor_side", "buyer_initiated"):
            value = _get(trade, side_key)
            if value is not None:
                record[side_key] = value
        result.append(record)
    return result


def _nse_activity_type(value) -> str:
    text = str(value).strip()
    if text.endswith(".0"):
        text = text[:-2]
    if text not in ("1", "3", "4"):
        raise ValueError("NSE activity type must be 1, 3, or 4")
    return text


def _nse_order_side(value) -> str:
    normalized = str(value).strip().lower()
    if normalized in ("b", "buy"):
        return "buy"
    if normalized in ("s", "sell"):
        return "sell"
    raise ValueError("NSE order side must be B or S")


def order_events_from_nse_fao(
    orders: Iterable[Mapping],
    epoch_timezone,
    quantity_unit: str,
    *,
    contract_master=None,
    trade_date=None,
) -> list[dict]:
    quantity_unit = _validate_quantity_unit(quantity_unit)
    _validate_nse_lot_master(quantity_unit, contract_master)
    result = []
    for order in orders:
        side = _get(order, "Buy / Sell Indicator", "buy_sell_indicator", "order_side")
        activity = _get(order, "Activity Type", "activity_type")
        if side is None or activity is None:
            raise ValueError("NSE order event needs side and activity type")
        details = _nse_lot_details(order, quantity_unit, contract_master, trade_date)
        lot_size = details["lot_size"] if details else 1
        record = {
            "timestamp": _nse_timestamp(order, epoch_timezone, order=True),
            "order_id": _get(order, "Order Number", "order_number", "order_id"),
            "order_side": _nse_order_side(side),
            "activity_type": _nse_activity_type(activity),
            "quantity": _nse_quantity(
                order,
                (
                    "Volume Original Order Qty",
                    "Buy/Sell Order Quantity",
                    "volume_original_order_qty",
                    "buy_sell_order_quantity",
                ),
                ("quantity", "size"),
                "order quantity",
            )
            * lot_size,
            "quantity_unit": "shares" if details else quantity_unit,
            "source": "nse_fao_historical_orders",
        }
        _nse_add_lot_metadata(record, details)
        if record["order_id"] is None:
            raise ValueError("NSE order event needs order number")
        price = _nse_price(
            order,
            ("Limit Price", "Buy/Sell Price", "limit_price", "buy_sell_price"),
            ("price",),
        )
        strike = _nse_price(order, ("Strike Price", "strike_price"), ("strike",))
        if strike is not None:
            record["strike"] = strike
        disclosed = _get(order, "Volume Disclosed", "volume_disclosed")
        disclosed_value = (
            _number(disclosed, "disclosed quantity")
            if disclosed is not None
            else None
        )
        if disclosed_value is not None and details:
            disclosed_value *= lot_size
        optional = {
            "price": price,
            "disclosed_quantity": disclosed_value,
            "trigger_price": _nse_price(
                order,
                ("Trigger Price", "trigger_price"),
                (),
            ),
            "market_order_flag": _get(order, "MKT Flag", "Market Order Flag", "market_order_flag"),
            "stop_loss_flag": _get(order, "On Stop Flag", "Stop Loss Flag", "stop_loss_flag"),
            "ioc_flag": _get(order, "IO Flag", "FOK Flag", "ioc_flag"),
            "spread_combination_type": _get(
                order,
                "Spread / Combination Type",
                "Spread / Comb Type",
                "spread_combination_type",
            ),
            "algo_indicator": _get(order, "Algo Indicator", "algo_indicator"),
            "client_identity": _get(order, "Client Identity", "client_identity"),
            "limit_price_indicator": _get(
                order,
                "Limit Price Indicator",
                "Spread Price Indicator",
                "limit_price_indicator",
            ),
        }
        record.update(_nse_option_fields(order))
        for key, value in optional.items():
            if value is not None:
                record[key] = value
        result.append(record)
    return result


def news_from_gdelt(items: Iterable[Mapping]) -> list[dict]:
    result = []
    for item in items:
        timestamp = None
        timestamp_basis = "provided_timestamp"
        for name in ("seendate", "timestamp", "published_at", "pubDate", "date"):
            value = _get(item, name)
            if value is not None:
                timestamp = value
                if name == "seendate":
                    timestamp_basis = "gdelt_seendate"
                break
        if timestamp is None:
            raise ValueError("GDELT item needs seendate or timestamp")
        sentiment = _get(item, "sentiment", "score")
        tone = _get(item, "tone")
        sentiment_source = _get(item, "sentiment_source")
        if sentiment is None and tone is not None:
            tone_value = _number(tone, "GDELT tone")
            if not -100.0 <= tone_value <= 100.0:
                raise ValueError("GDELT tone must be between -100 and 100")
            sentiment = tone_value / 100.0
            sentiment_source = "gdelt_tone_scaled"
        elif sentiment is not None:
            sentiment = _number(sentiment, "news sentiment")
            if not -1.0 <= sentiment <= 1.0:
                raise ValueError("news sentiment must be between -1 and 1")
            if sentiment_source is None:
                sentiment_source = "provided"
        record = {
            "timestamp": parse_timestamp(timestamp),
            "source": "gdelt_doc_2_0",
            "timestamp_basis": timestamp_basis,
        }
        optional = {
            "title": _get(item, "title", "headline"),
            "text": _get(item, "text", "description", "content", "article"),
            "url": _get(item, "url", "link"),
            "sentiment": sentiment,
            "tone": tone,
            "sentiment_source": sentiment_source,
        }
        for key, value in optional.items():
            if value is not None:
                record[key] = value
        result.append(record)
    return result

from __future__ import annotations

import gzip
from pathlib import Path
from typing import Iterable, Iterator

from .microstructure_adapters import nse_jiffies_to_datetime


def _layout(specs) -> tuple:
    result = []
    offset = 0
    for name, length, kind in specs:
        result.append((name, offset, length, kind))
        offset += length
    return tuple(result), offset


_FULL_ORDER_SPECS = [
    ("record_indicator", 2, "str"),
    ("segment", 4, "segment"),
    ("order_id", 16, "id"),
    ("txn_time_jiffies", 14, "jiffies"),
    ("order_side", 1, "side"),
    ("activity_type", 1, "int"),
    ("symbol", 10, "symbol"),
    ("instrument", 6, "str"),
    ("expiry", 9, "str"),
    ("strike", 8, "price"),
    ("option_type", 2, "str"),
    ("disclosed_quantity", 8, "int"),
    ("quantity", 8, "int"),
    ("price", 8, "price"),
    ("trigger_price", 8, "price"),
    ("market_order_flag", 1, "str"),
    ("stop_loss_flag", 1, "str"),
    ("ioc_flag", 1, "str"),
    ("spread_type", 1, "str"),
    ("algo_indicator", 1, "int"),
    ("client_identity", 1, "int"),
]

_FULL_TRADE_SPECS = [
    ("record_indicator", 2, "str"),
    ("segment", 4, "segment"),
    ("trade_id", 16, "id"),
    ("txn_time_jiffies", 14, "jiffies"),
    ("symbol", 10, "symbol"),
    ("instrument", 6, "str"),
    ("expiry", 9, "str"),
    ("strike", 8, "price"),
    ("option_type", 2, "str"),
    ("price", 8, "price"),
    ("quantity", 8, "int"),
    ("buy_order_number", 16, "id"),
    ("buy_algo_indicator", 1, "int"),
    ("buy_client_identity", 1, "int"),
    ("sell_order_number", 16, "id"),
    ("sell_algo_indicator", 1, "int"),
    ("sell_client_identity", 1, "int"),
]

_TRIM_ORDER_SPECS = [
    ("record_indicator", 2, "str"),
    ("segment", 4, "segment"),
    ("order_id", 16, "id"),
    ("txn_time_jiffies", 14, "jiffies"),
    ("order_side", 1, "side"),
    ("activity_type", 1, "int"),
    ("symbol", 10, "symbol"),
    ("instrument", 6, "str"),
    ("expiry", 9, "str"),
    ("strike", 8, "price"),
    ("option_type", 2, "str"),
    ("quantity", 8, "int"),
    ("price", 8, "price"),
    ("spread_type", 1, "str"),
    ("spread_price_indicator", 1, "str"),
]

_TRIM_TRADE_SPECS = [
    ("record_indicator", 2, "str"),
    ("segment", 4, "segment"),
    ("txn_time_jiffies", 14, "jiffies"),
    ("symbol", 10, "symbol"),
    ("instrument", 6, "str"),
    ("expiry", 9, "str"),
    ("strike", 8, "price"),
    ("option_type", 2, "str"),
    ("price", 8, "price"),
    ("quantity", 8, "int"),
    ("buy_order_number", 16, "id"),
    ("sell_order_number", 16, "id"),
]


def _with_trade_id_length(specs, length: int):
    result = []
    for name, field_length, kind in specs:
        result.append((name, length if name == "trade_id" else field_length, kind))
    return result


def _with_limit_indicator(specs):
    return specs + [("limit_price_indicator", 1, "str")]


_LAYOUTS = {
    ("orders", 111): (*_layout(_FULL_ORDER_SPECS), "shares"),
    ("orders", 112): (*_layout(_with_limit_indicator(_FULL_ORDER_SPECS)), "shares"),
    ("orders", 91): (*_layout(_TRIM_ORDER_SPECS), "lots"),
    ("trades", 123): (*_layout(_with_trade_id_length(_FULL_TRADE_SPECS, 16)), "shares"),
    ("trades", 124): (*_layout(_with_trade_id_length(_FULL_TRADE_SPECS, 17)), "shares"),
    ("trades", 103): (*_layout(_TRIM_TRADE_SPECS), "lots"),
}


def _text(raw: bytes, kind: str) -> str:
    value = raw.decode("ascii")
    if kind == "symbol":
        return value.strip("b ")
    if kind == "segment":
        return value.rstrip("b ")
    return value.strip()


def _decode_value(raw: bytes, kind: str):
    if kind in ("str", "id", "symbol", "segment"):
        return _text(raw, kind)
    text = raw.decode("ascii").strip()
    if not text:
        return None
    if kind == "int" or kind == "jiffies":
        return int(text)
    if kind == "price":
        return int(text) / 100.0
    if kind == "side":
        normalized = text.upper()
        if normalized == "B":
            return "buy"
        if normalized == "S":
            return "sell"
        raise ValueError(f"invalid NSE order side: {text}")
    raise ValueError(f"unsupported NSE field type: {kind}")


def decode_nse_fao_record(record: str | bytes, kind: str, epoch_timezone) -> dict:
    if kind not in ("orders", "trades"):
        raise ValueError("kind must be orders or trades")
    if isinstance(record, str):
        raw = record.encode("ascii")
    elif isinstance(record, (bytes, bytearray)):
        raw = bytes(record)
    else:
        raise ValueError("NSE record must be text or bytes")
    raw = raw.rstrip(b"\r\n")
    layout_entry = _LAYOUTS.get((kind, len(raw)))
    if layout_entry is None:
        raise ValueError(f"unsupported NSE FAO {kind} record length: {len(raw)}")
    fields, expected_length, quantity_unit = layout_entry
    if len(raw) != expected_length:
        raise ValueError("NSE record layout length mismatch")
    result = {
        "source": "nse_fao_fixed_width",
        "record_length": len(raw),
        "quantity_unit": quantity_unit,
    }
    for name, offset, length, field_kind in fields:
        result[name] = _decode_value(raw[offset:offset + length], field_kind)
    if result.get("record_indicator") not in ("RM", "PO"):
        raise ValueError("invalid NSE FAO record indicator")
    if result.get("segment") != "FAO":
        raise ValueError("NSE record is not FAO segment")
    if result.get("txn_time_jiffies") is None:
        raise ValueError("NSE record needs transaction time")
    result["timestamp"] = nse_jiffies_to_datetime(
        result["txn_time_jiffies"], epoch_timezone
    )
    if kind == "orders":
        if result.get("activity_type") not in (1, 3, 4):
            raise ValueError("NSE activity type must be 1, 3, or 4")
        result["activity_type"] = str(result["activity_type"])
    if result.get("quantity") is None or result["quantity"] <= 0:
        raise ValueError("NSE record quantity must be positive")
    return result


def decode_nse_fao_records(
    records: Iterable[str | bytes],
    kind: str,
    epoch_timezone,
) -> Iterator[dict]:
    for line_number, record in enumerate(records, 1):
        if isinstance(record, str):
            raw = record.encode("ascii")
        else:
            raw = bytes(record)
        if not raw.rstrip(b"\r\n"):
            continue
        try:
            yield decode_nse_fao_record(raw, kind, epoch_timezone)
        except (ValueError, UnicodeError) as exc:
            raise ValueError(f"invalid NSE record at line {line_number}: {exc}") from exc


def decode_nse_fao_file(
    path: str | Path,
    kind: str,
    epoch_timezone,
) -> Iterator[dict]:
    source = Path(path)
    opener = gzip.open if source.suffix == ".gz" else open
    with opener(source, "rb") as handle:
        yield from decode_nse_fao_records(handle, kind, epoch_timezone)

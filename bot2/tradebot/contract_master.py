from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date, datetime
from decimal import Decimal, InvalidOperation


def _get(record, *names, default=None):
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
    if not result == result or result in (float("inf"), float("-inf")):
        raise ValueError(f"{name} must be finite")
    return result


def _decimal(value, name: str) -> Decimal:
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{name} must be numeric") from exc
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result


def _date(value, name: str) -> date:
    if isinstance(value, datetime):
        raise ValueError(f"{name} must be an exchange date, not a timestamp")
    if isinstance(value, date):
        return value
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d%b%Y", "%d-%b-%Y", "%Y%m%d", "%d%m%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"invalid {name}: {value}")


def _resolve_trade_date(record, trade_date) -> date:
    if callable(trade_date):
        trade_date = trade_date(record)
    if trade_date is None:
        trade_date = _get(record, "trade_date", "Trade Date", "trade_date_iso")
    if trade_date is None:
        raise ValueError("trade_date is required for dated lot-size lookup")
    return _date(trade_date, "trade_date")


def _contract_key(record) -> tuple:
    symbol = _get(record, "symbol", "Symbol", "underlying", "Underlying")
    instrument = _get(record, "instrument", "Instrument")
    expiry = _get(record, "expiry", "Expiry Date", "expiry_date")
    option_type = _get(record, "option_type", "Option Type")
    canonical_strike = _get(record, "strike", "strike_price")
    official_strike = _get(record, "Strike Price")
    if symbol is None or instrument is None or expiry is None or option_type is None:
        raise ValueError("contract needs symbol, instrument, expiry, and option_type")
    normalized_symbol = " ".join(
        str(symbol).strip().lstrip("b ").rstrip().upper().split()
    )
    if not normalized_symbol:
        raise ValueError("contract symbol cannot be empty")
    normalized_instrument = str(instrument).strip().upper()
    normalized_option = str(option_type).strip().upper()
    if normalized_instrument not in ("FUTIDX", "FUTSTK", "OPTIDX", "OPTSTK"):
        raise ValueError(f"unsupported NSE instrument: {instrument}")
    if canonical_strike is None and official_strike is None:
        raw_strike = None
        strike_scale = 1
    elif canonical_strike is not None:
        raw_strike = canonical_strike
        strike_scale = 1
    else:
        raw_strike = official_strike
        strike_scale = 100
    if raw_strike is None or not str(raw_strike).strip():
        if not normalized_instrument.startswith("FUT"):
            raise ValueError("option contract needs strike")
        strike = Decimal(0)
    else:
        strike = _decimal(raw_strike, "strike") / strike_scale
    if strike < 0:
        raise ValueError("strike cannot be negative")
    if normalized_instrument.startswith("FUT"):
        if normalized_option != "FF" or strike != 0:
            raise ValueError("futures contract needs FF option type and zero strike")
    elif normalized_option not in ("CE", "PE", "CA", "PA") or strike <= 0:
        raise ValueError("option contract needs CE/PE/CA/PA and positive strike")
    return (
        normalized_symbol,
        normalized_instrument,
        _date(expiry, "expiry"),
        strike.normalize(),
        normalized_option,
    )


def _lot_size(value) -> int:
    number = _decimal(value, "lot_size")
    if number <= 0 or number != number.to_integral_value():
        raise ValueError("lot_size must be a positive integer")
    return int(number)


class ContractLotSizeMaster:
    def __init__(self, rows: Iterable[Mapping]):
        normalized = []
        for row in rows:
            effective_from = _get(row, "effective_from", "Effective From", "valid_from")
            if effective_from is None:
                raise ValueError("contract master row needs effective_from")
            start = _date(effective_from, "effective_from")
            effective_to = _get(row, "effective_to", "Effective To", "valid_to")
            if effective_to is None or not str(effective_to).strip():
                end = None
            else:
                end = _date(effective_to, "effective_to")
            if end is not None and end < start:
                raise ValueError("effective_to cannot be before effective_from")
            lot_size_value = _get(row, "lot_size", "Lot Size", "lotSize")
            if lot_size_value is None:
                raise ValueError("contract master row needs lot_size")
            source = _get(row, "source", "Source", default="provided_contract_master")
            normalized.append(
                (
                    _contract_key(row),
                    start,
                    end,
                    _lot_size(lot_size_value),
                    str(source),
                )
            )
        self._rows = tuple(normalized)

    def details(self, contract: Mapping, trade_date=None) -> dict:
        day = _resolve_trade_date(contract, trade_date)
        key = _contract_key(contract)
        matches = [
            row
            for row in self._rows
            if row[0] == key
            and row[1] <= day
            and (row[2] is None or day <= row[2])
        ]
        if not matches:
            raise ValueError(f"no contract lot-size mapping for {day.isoformat()}")
        if len(matches) != 1:
            raise ValueError(f"ambiguous contract lot-size mapping for {day.isoformat()}")
        _, _, _, lot_size, source = matches[0]
        return {
            "trade_date": day,
            "lot_size": lot_size,
            "lot_size_source": source,
        }

    def convert_quantity(
        self,
        contract: Mapping,
        quantity,
        trade_date=None,
        quantity_unit: str = "lots",
    ) -> dict:
        if quantity_unit not in ("shares", "lots"):
            raise ValueError("quantity_unit must be shares or lots")
        value = _number(quantity, "quantity")
        if value < 0:
            raise ValueError("quantity cannot be negative")
        if quantity_unit == "shares":
            return {
                "quantity": value,
                "quantity_unit": "shares",
                "lot_size": None,
                "lot_size_source": None,
            }
        details = self.details(contract, trade_date)
        return {
            "quantity": value * details["lot_size"],
            "quantity_unit": "shares",
            "lot_size": details["lot_size"],
            "lot_size_source": details["lot_size_source"],
        }

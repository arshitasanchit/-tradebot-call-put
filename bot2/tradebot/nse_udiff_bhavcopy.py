from __future__ import annotations

import csv
import hashlib
import io
import re
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .contract_master import ContractLotSizeMaster, _date, _lot_size


NSE_UDIFF_FNO_URL = (
    "https://nsearchives.nseindia.com/content/fo/"
    "BhavCopy_NSE_FO_0_0_0_{date}_F_0000.csv.zip"
)
_INSTRUMENTS = {
    "STO": "OPTSTK",
    "IDO": "OPTIDX",
    "STF": "FUTSTK",
    "IDF": "FUTIDX",
}
_REQUIRED_FIELDS = (
    "TradDt",
    "FinInstrmTp",
    "TckrSymb",
    "XpryDt",
    "StrkPric",
    "OptnTp",
    "NewBrdLotQty",
)
_OPTIONAL_FIELDS = (
    "FinInstrmId",
    "FinInstrmNm",
    "TtlTradgVol",
    "LastPric",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _verify_sha256(path: Path, expected_sha256: str | None) -> None:
    if expected_sha256 is None:
        return
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
        raise ValueError("expected_sha256 must be a SHA-256 hex digest")
    if _sha256(path).lower() != expected_sha256.lower():
        raise ValueError("NSE UDiff F&O bhavcopy ZIP SHA-256 mismatch")


def udiff_fno_url(trade_date) -> str:
    day = _date(trade_date, "trade_date")
    return NSE_UDIFF_FNO_URL.format(date=day.strftime("%Y%m%d"))


def download_nse_udiff_fno(
    trade_date,
    destination: str | Path,
    *,
    expected_sha256: str,
) -> Path:
    day = _date(trade_date, "trade_date")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256 or ""):
        raise ValueError("a valid expected_sha256 is required for NSE UDiff download")
    target = Path(destination)
    if target.exists():
        _verify_sha256(target, expected_sha256)
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = tempfile.NamedTemporaryFile(
        dir=target.parent,
        prefix=f".{target.name}.",
        suffix=".tmp",
        delete=False,
    )
    temporary_path = Path(temporary.name)
    try:
        request = urllib.request.Request(
            udiff_fno_url(day), headers={"User-Agent": "Mozilla/5.0"}
        )
        with temporary as handle:
            with urllib.request.urlopen(request, timeout=60) as response:
                shutil.copyfileobj(response, handle)
        _verify_sha256(temporary_path, expected_sha256)
        temporary_path.replace(target)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return target


def _header_key(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def _header_index(header: list[str]) -> dict[str, int]:
    return {_header_key(cell): index for index, cell in enumerate(header)}


def _strike(value: str, symbol: str, line_number: int, future: bool) -> Decimal:
    try:
        strike = Decimal((value or "0").strip() or "0")
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f"invalid strike for {symbol} at line {line_number}") from exc
    if not strike.is_finite() or strike < 0:
        raise ValueError(f"invalid strike for {symbol} at line {line_number}")
    if future and strike != 0:
        raise ValueError(f"futures contract needs zero strike for {symbol}")
    if not future and strike <= 0:
        raise ValueError(f"option contract needs positive strike for {symbol}")
    return strike.normalize()


def parse_nse_udiff_fno_contracts(
    path: str | Path,
    trade_date=None,
    *,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> list[dict]:
    source_path = Path(path)
    _verify_sha256(source_path, expected_sha256)
    if not zipfile.is_zipfile(source_path):
        raise ValueError("NSE UDiff F&O bhavcopy source must be a ZIP archive")
    requested_day = _date(trade_date, "trade_date") if trade_date is not None else None
    rows = []
    seen = set()
    days = set()
    with zipfile.ZipFile(source_path) as archive:
        members = [name for name in archive.namelist() if not name.endswith("/")]
        if len(members) != 1 or not members[0].lower().endswith(".csv"):
            raise ValueError("NSE UDiff ZIP must contain exactly one CSV file")
        member_name = members[0]
        with archive.open(member_name) as handle:
            reader = csv.reader(io.TextIOWrapper(handle, encoding="utf-8-sig", newline=""))
            header = next(reader, None)
            if header is None:
                raise ValueError(f"{member_name} is empty")
            columns = _header_index(header)
            missing = {_header_key(name) for name in _REQUIRED_FIELDS} - columns.keys()
            if missing:
                raise ValueError(f"{member_name} is missing columns: {sorted(missing)}")
            names = _REQUIRED_FIELDS + _OPTIONAL_FIELDS
            for line_number, values in enumerate(reader, 2):
                if not values or not any(cell.strip() for cell in values):
                    continue
                record = {
                    name: values[columns[_header_key(name)]].strip()
                    for name in names
                    if _header_key(name) in columns
                }
                row_day = _date(record["TradDt"], "TradDt")
                if requested_day is not None and row_day != requested_day:
                    raise ValueError(
                        f"UDiff trade date {row_day} does not match requested {requested_day}"
                    )
                days.add(row_day)
                day = requested_day or row_day
                expected_member = (
                    f"BhavCopy_NSE_FO_0_0_0_{day.strftime('%Y%m%d')}_F_0000.csv"
                )
                if member_name != expected_member:
                    raise ValueError(
                        f"UDiff ZIP member {member_name} does not match trade date {day}"
                    )
                instrument_type = record["FinInstrmTp"].upper()
                if instrument_type not in _INSTRUMENTS:
                    raise ValueError(
                        f"unexpected FinInstrmTp at {member_name}:{line_number}: {instrument_type}"
                    )
                symbol = record["TckrSymb"].upper()
                if not symbol:
                    raise ValueError(f"missing symbol at {member_name}:{line_number}")
                expiry = _date(record["XpryDt"], "expiry")
                future = instrument_type in ("STF", "IDF")
                option_type = record["OptnTp"].upper()
                if future:
                    if option_type not in ("", "FF"):
                        raise ValueError(f"invalid futures option type for {symbol}")
                    option_type = "FF"
                elif option_type not in ("CE", "PE", "CA", "PA"):
                    raise ValueError(f"invalid option type for {symbol}")
                strike = _strike(record["StrkPric"], symbol, line_number, future)
                lot_size = _lot_size(record["NewBrdLotQty"])
                instrument = _INSTRUMENTS[instrument_type]
                identity = (instrument, symbol, expiry.isoformat(), strike, option_type)
                if identity in seen:
                    raise ValueError(
                        f"duplicate contract at {member_name}:{line_number}: {identity}"
                    )
                seen.add(identity)
                rows.append(
                    {
                        "symbol": symbol,
                        "instrument": instrument,
                        "expiry": expiry.isoformat(),
                        "strike": strike,
                        "option_type": option_type,
                        "lot_size": lot_size,
                        "effective_from": day.isoformat(),
                        "effective_to": day.isoformat(),
                        "source": source or udiff_fno_url(day),
                        "trade_date": day.isoformat(),
                    }
                )
    if requested_day is None:
        if len(days) != 1:
            raise ValueError("UDiff file must contain exactly one trade date")
    if not rows:
        raise ValueError("no NSE UDiff F&O contract rows found")
    return rows


def build_contract_lot_size_master(
    path: str | Path,
    trade_date=None,
    *,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> ContractLotSizeMaster:
    return ContractLotSizeMaster(
        parse_nse_udiff_fno_contracts(
            path,
            trade_date,
            expected_sha256=expected_sha256,
            source=source,
        )
    )

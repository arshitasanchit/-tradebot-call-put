from __future__ import annotations

import csv
import gzip
import hashlib
import re
import shutil
import tempfile
import urllib.request
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .contract_master import ContractLotSizeMaster, _date, _lot_size


NSE_FO_CONTRACT_URL = (
    "https://nsearchives.nseindia.com/content/fo/"
    "NSE_FO_contract_{date}.csv.gz"
)
_NSE_MASTERS_EPOCH = datetime(1980, 1, 1, tzinfo=timezone.utc)
_INSTRUMENTS = {"FUTIDX", "FUTSTK", "OPTIDX", "OPTSTK"}
_REQUIRED_FIELDS = (
    "FinInstrmNm",
    "TckrSymb",
    "StockNm",
    "XpryDt",
    "StrkPric",
    "OptnTp",
    "PrtdToTrad",
    "MinLot",
    "NewBrdLotQty",
    "DelFlg",
)
_OPTIONAL_FIELDS = (
    "FinInstrmId",
    "ISIN",
    "StartDt",
    "EndDt",
    "MtrtyDt",
    "TradgStsNrmlMkt",
    "ElgbltyNrmlMkt",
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
        raise ValueError("NSE F&O contract-master gzip SHA-256 mismatch")


def nse_fo_contract_url(snapshot_date) -> str:
    day = _date(snapshot_date, "snapshot_date")
    return NSE_FO_CONTRACT_URL.format(date=day.strftime("%d%m%Y"))


def download_nse_fo_contract_master(
    snapshot_date,
    destination: str | Path,
    *,
    expected_sha256: str,
) -> Path:
    day = _date(snapshot_date, "snapshot_date")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256 or ""):
        raise ValueError("a valid expected_sha256 is required for NSE F&O contract download")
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
            nse_fo_contract_url(day), headers={"User-Agent": "Mozilla/5.0"}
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
    columns = {}
    for index, cell in enumerate(header):
        key = _header_key(cell)
        if key in columns:
            raise ValueError(f"duplicate NSE contract-master column: {cell}")
        columns[key] = index
    return columns


def _resolve_timezone(value) -> tzinfo:
    if value is None:
        raise ValueError("epoch_timezone is required for NSE 1980-epoch fields")
    if isinstance(value, str):
        try:
            return ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"unknown epoch_timezone: {value}") from exc
    if isinstance(value, tzinfo):
        return value
    raise ValueError("epoch_timezone must be an IANA name or tzinfo")


def _expiry_date(value: str, epoch_timezone: tzinfo):
    if not re.fullmatch(r"[0-9]+", value or ""):
        raise ValueError(f"invalid NSE 1980-epoch expiry: {value}")
    seconds = int(value)
    if seconds <= 0:
        raise ValueError(f"invalid NSE 1980-epoch expiry: {value}")
    try:
        moment = _NSE_MASTERS_EPOCH + timedelta(seconds=seconds)
    except OverflowError as exc:
        raise ValueError(f"NSE expiry is out of range: {value}") from exc
    return moment.astimezone(epoch_timezone).date()


def _strike(value: str, instrument: str, symbol: str, line_number: int) -> Decimal:
    if not re.fullmatch(r"-?[0-9]+", value or ""):
        raise ValueError(f"invalid strike at line {line_number} for {symbol}")
    strike_paise = Decimal(value)
    future = instrument.startswith("FUT")
    if future:
        if strike_paise != -1:
            raise ValueError(f"futures contract needs strike -1 for {symbol}")
        return Decimal(0)
    if strike_paise <= 0:
        raise ValueError(f"option contract needs positive paise strike for {symbol}")
    return (strike_paise / Decimal(100)).normalize()


def _is_placeholder(record: dict[str, str]) -> bool:
    return (
        not record["FinInstrmNm"]
        and not record["TckrSymb"]
        and not record["StockNm"]
        and record["XpryDt"] in ("", "0")
        and record["StrkPric"] in ("", "0")
        and not record["OptnTp"]
        and record["MinLot"] in ("", "0")
        and record["NewBrdLotQty"] in ("", "0")
    )


def _is_test_contract(record: dict[str, str]) -> bool:
    return "NSETEST" in (
        record["TckrSymb"].upper() + " " + record["StockNm"].upper()
    )


def parse_nse_fo_contract_master(
    path: str | Path,
    snapshot_date,
    *,
    epoch_timezone,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> list[dict]:
    source_path = Path(path)
    _verify_sha256(source_path, expected_sha256)
    day = _date(snapshot_date, "snapshot_date")
    zone = _resolve_timezone(epoch_timezone)
    rows = []
    seen = set()
    try:
        with gzip.open(source_path, "rt", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header is None:
                raise ValueError("NSE F&O contract master is empty")
            columns = _header_index(header)
            missing = {_header_key(name) for name in _REQUIRED_FIELDS} - columns.keys()
            if missing:
                raise ValueError(
                    f"NSE F&O contract master is missing columns: {sorted(missing)}"
                )
            names = _REQUIRED_FIELDS + _OPTIONAL_FIELDS
            for line_number, values in enumerate(reader, 2):
                if not values or not any(cell.strip() for cell in values):
                    continue
                if len(values) != len(header):
                    raise ValueError(
                        f"NSE contract-master row has {len(values)} columns instead of {len(header)} at line {line_number}"
                    )
                record = {
                    name: values[columns[_header_key(name)]].strip()
                    for name in names
                    if _header_key(name) in columns
                }
                if _is_placeholder(record):
                    continue
                if _is_test_contract(record):
                    continue
                instrument = record["FinInstrmNm"].upper()
                if instrument not in _INSTRUMENTS:
                    raise ValueError(
                        f"unexpected instrument at line {line_number}: {instrument!r}"
                    )
                symbol = record["TckrSymb"].upper()
                if not symbol:
                    raise ValueError(f"missing symbol at line {line_number}")
                if record["DelFlg"].upper() != "N":
                    raise ValueError(
                        f"deleted contract row at line {line_number} requires explicit handling"
                    )
                expiry = _expiry_date(record["XpryDt"], zone)
                option_type = record["OptnTp"].upper()
                future = instrument.startswith("FUT")
                if future:
                    if option_type != "XX":
                        raise ValueError(f"invalid futures option type for {symbol}")
                    option_type = "FF"
                elif option_type not in ("CE", "PE", "CA", "PA"):
                    raise ValueError(f"invalid option type for {symbol}")
                strike = _strike(record["StrkPric"], instrument, symbol, line_number)
                lot_size = _lot_size(record["NewBrdLotQty"])
                minimum_lot_size = _lot_size(record["MinLot"])
                identity = (instrument, symbol, expiry.isoformat(), strike, option_type)
                if identity in seen:
                    raise ValueError(
                        f"duplicate contract at line {line_number}: {identity}"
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
                        "minimum_lot_size": minimum_lot_size,
                        "contract_name": record["StockNm"],
                        "permitted_to_trade": record["PrtdToTrad"],
                        "effective_from": day.isoformat(),
                        "effective_to": day.isoformat(),
                        "source": source or nse_fo_contract_url(day),
                        "trade_date": day.isoformat(),
                    }
                )
    except (OSError, EOFError, UnicodeError, csv.Error) as exc:
        raise ValueError(f"invalid NSE F&O contract-master gzip/CSV: {exc}") from exc
    if not rows:
        raise ValueError("no active NSE F&O contract rows found")
    return rows


def build_contract_lot_size_master(
    path: str | Path,
    snapshot_date,
    *,
    epoch_timezone,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> ContractLotSizeMaster:
    return ContractLotSizeMaster(
        parse_nse_fo_contract_master(
            path,
            snapshot_date,
            epoch_timezone=epoch_timezone,
            expected_sha256=expected_sha256,
            source=source,
        )
    )

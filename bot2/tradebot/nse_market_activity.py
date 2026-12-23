from __future__ import annotations

import csv
import hashlib
import io
import re
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .contract_master import ContractLotSizeMaster, _date


NSE_MARKET_ACTIVITY_URL = "https://nsearchives.nseindia.com/archives/fo/mkt/fo{date}.zip"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _report_date(value) -> date:
    return _date(value, "report_date")


def market_activity_url(report_date) -> str:
    day = _report_date(report_date)
    return NSE_MARKET_ACTIVITY_URL.format(date=day.strftime("%d%m%Y"))


def _verify_sha256(path: Path, expected_sha256: str | None) -> None:
    if expected_sha256 is None:
        return
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
        raise ValueError("expected_sha256 must be a SHA-256 hex digest")
    if _sha256(path).lower() != expected_sha256.lower():
        raise ValueError("NSE market-activity ZIP SHA-256 mismatch")


def download_nse_market_activity(
    report_date,
    destination: str | Path,
    *,
    expected_sha256: str,
) -> Path:
    _verify_sha256_format = re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256 or "")
    if not _verify_sha256_format:
        raise ValueError("a valid expected_sha256 is required for NSE market-activity download")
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
            market_activity_url(report_date), headers={"User-Agent": "Mozilla/5.0"}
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


def _header_index(header: list[str]) -> dict[str, int]:
    return {
        re.sub(r"\s+", "", cell.upper()).rstrip("*"): index
        for index, cell in enumerate(header)
    }


def _integer(value: str, name: str, symbol: str) -> Decimal:
    try:
        number = Decimal(value.strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValueError(f"invalid {name} for {symbol}: {value}") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise ValueError(f"{name} must be an integer for {symbol}: {value}")
    return number


def parse_nse_market_activity_options(
    path: str | Path,
    report_date,
    *,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> list[dict]:
    day = _report_date(report_date)
    source_path = Path(path)
    _verify_sha256(source_path, expected_sha256)
    if not zipfile.is_zipfile(source_path):
        raise ValueError("NSE market-activity source must be a ZIP archive")
    member_name = f"op{day.strftime('%d%m%Y')}.csv"
    source_url = source or market_activity_url(day)
    rows = []
    seen = set()
    with zipfile.ZipFile(source_path) as archive:
        if member_name not in archive.namelist():
            raise ValueError(f"NSE market-activity ZIP is missing {member_name}")
        with archive.open(member_name) as handle:
            reader = csv.reader(io.TextIOWrapper(handle, encoding="utf-8-sig", newline=""))
            header = next(reader, None)
            if header is None:
                raise ValueError(f"{member_name} is empty")
            columns = _header_index(header)
            required = {"INSTRUMENT", "SYMBOL", "EXP_DATE", "STR_PRICE", "OPT_TYPE", "TRD_QTY", "NO_OF_CONT"}
            missing = required - columns.keys()
            if missing:
                raise ValueError(f"{member_name} is missing columns: {sorted(missing)}")
            for line_number, values in enumerate(reader, 2):
                if not values or not any(cell.strip() for cell in values):
                    continue
                record = {
                    name: values[index].strip() if index < len(values) else ""
                    for name, index in columns.items()
                }
                symbol = record["SYMBOL"].upper()
                instrument = record["INSTRUMENT"].upper()
                if instrument not in ("OPTIDX", "OPTSTK"):
                    if not record["EXP_DATE"] and not record["SYMBOL"]:
                        continue
                    raise ValueError(f"unexpected instrument at {member_name}:{line_number}: {instrument}")
                try:
                    expiry = datetime.strptime(record["EXP_DATE"], "%d/%m/%Y").date()
                except ValueError as exc:
                    raise ValueError(f"invalid expiry at {member_name}:{line_number}: {record['EXP_DATE']}") from exc
                quantity = _integer(record["TRD_QTY"], "TRD_QTY", symbol)
                contracts = _integer(record["NO_OF_CONT"], "NO_OF_CONT", symbol)
                if quantity == 0 and contracts == 0:
                    continue
                if quantity <= 0 or contracts <= 0:
                    raise ValueError(f"TRD_QTY and NO_OF_CONT must be positive for {symbol}")
                lot = quantity / contracts
                if lot != lot.to_integral_value() or lot <= 0:
                    raise ValueError(f"lot size is not an exact integer for {symbol} at {member_name}:{line_number}")
                try:
                    strike = Decimal(record["STR_PRICE"])
                except InvalidOperation as exc:
                    raise ValueError(f"invalid strike for {symbol}: {record['STR_PRICE']}") from exc
                if not strike.is_finite() or strike <= 0:
                    raise ValueError(f"invalid strike for {symbol}: {record['STR_PRICE']}")
                option_type = record["OPT_TYPE"].upper()
                if option_type not in ("CE", "PE", "CA", "PA"):
                    raise ValueError(f"invalid option type for {symbol}: {option_type}")
                identity = (instrument, symbol, expiry.isoformat(), str(strike), option_type)
                if identity in seen:
                    raise ValueError(f"duplicate contract at {member_name}:{line_number}: {identity}")
                seen.add(identity)
                rows.append(
                    {
                        "symbol": symbol,
                        "instrument": instrument,
                        "expiry": expiry.isoformat(),
                        "strike": strike,
                        "option_type": option_type,
                        "lot_size": int(lot),
                        "effective_from": day.isoformat(),
                        "effective_to": day.isoformat(),
                        "source": source_url,
                    }
                )
    if not rows:
        raise ValueError(f"no traded option contracts found in {member_name}")
    return rows


def build_contract_lot_size_master(
    path: str | Path,
    report_date,
    *,
    expected_sha256: str | None = None,
    source: str | None = None,
) -> ContractLotSizeMaster:
    return ContractLotSizeMaster(
        parse_nse_market_activity_options(
            path,
            report_date,
            expected_sha256=expected_sha256,
            source=source,
        )
    )

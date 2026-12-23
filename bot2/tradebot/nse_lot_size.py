from __future__ import annotations

import csv
import hashlib
import io
import shutil
import tempfile
import urllib.request
from datetime import datetime
from pathlib import Path

from .contract_master import (
    ContractLotSizeMaster,
    _contract_key,
    _date,
    _lot_size,
    _resolve_trade_date,
)


NSE_FO_MKT_LOTS_SOURCES = {
    "latest": {
        "url": "https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv",
        "size_bytes": 48_816,
        "sha256": "8dd55767192f814b4710c9fa240235651a096570e7f9c6958b057b3840ebeed9",
    },
    "31102023": {
        "url": "https://nsearchives.nseindia.com/content/fo/fo_mktlots_31102023.csv",
        "size_bytes": 41_040,
        "sha256": "5526afbfe20c7229090e7fcdcdd86a7f86f51356c452cbaab4d2354d71d361d8",
    },
    "28092023": {
        "url": "https://nsearchives.nseindia.com/content/fo/fo_mktlots_28092023.csv",
        "size_bytes": 43_320,
        "sha256": "68384ea340e8c4f58745ba53e5a81363943c7ec7dbe7feea6852fbb881001472",
    },
    "2019_inline": {
        "url": "https://nsearchives.nseindia.com/web/sites/default/files/inline-files/fo_mktlots%20(2)_3.csv",
        "size_bytes": 43_416,
        "sha256": "5d6a3b519bbee768e68b1ae32752b942373b27774dcd2bef71a3930484b86f68",
    },
}


def _expiry_month(value: str) -> tuple[int, int]:
    text = value.strip().upper()
    try:
        parsed = datetime.strptime(text, "%b-%y")
    except ValueError as exc:
        raise ValueError(f"invalid NSE expiry-month column: {value}") from exc
    return parsed.year, parsed.month


def parse_nse_fo_mktlots(
    content: str | bytes,
    *,
    effective_from,
    effective_to=None,
    source: str,
) -> list[dict]:
    if not source or not str(source).strip():
        raise ValueError("source is required for NSE lot-size provenance")
    start = _date(effective_from, "effective_from")
    end = _date(effective_to, "effective_to") if effective_to is not None else None
    if end is not None and end < start:
        raise ValueError("effective_to cannot be before effective_from")
    if isinstance(content, bytes):
        content = content.decode("utf-8-sig")
    else:
        content = content.lstrip("\ufeff")
    reader = csv.reader(io.StringIO(content))
    section = None
    expiry_columns = None
    rows = []
    seen = {}
    for line_number, raw_row in enumerate(reader, 1):
        cells = [cell.strip() for cell in raw_row]
        if not any(cells):
            continue
        first = cells[0].upper() if cells else ""
        second = cells[1].upper() if len(cells) > 1 else ""
        if first == "UNDERLYING" and second == "SYMBOL":
            section = "IDX"
            expiry_columns = cells[2:]
            continue
        if first.startswith("DERIVATIVES ON INDIVIDUAL SECURITIES") and second == "SYMBOL":
            section = "STK"
            expiry_columns = cells[2:]
            continue
        if section is None or expiry_columns is None:
            raise ValueError(f"unexpected NSE lot-size row at line {line_number}")
        if len(cells) < 2 or not cells[1]:
            raise ValueError(f"missing symbol at NSE lot-size line {line_number}")
        symbol = cells[1].upper()
        for index, label in enumerate(expiry_columns, 2):
            value = cells[index] if index < len(cells) else ""
            if not value:
                continue
            if not label:
                raise ValueError(f"missing expiry-month header at line {line_number}")
            year, month = _expiry_month(label)
            try:
                lot_size = int(value)
            except ValueError as exc:
                raise ValueError(
                    f"invalid lot size at NSE line {line_number}: {value}"
                ) from exc
            if lot_size == 0:
                continue
            if lot_size < 0:
                raise ValueError(f"negative lot size at NSE line {line_number}")
            row = {
                "symbol": symbol,
                "segment": section,
                "expiry_year": year,
                "expiry_month": month,
                "lot_size": lot_size,
                "effective_from": start,
                "effective_to": end,
                "source": str(source),
            }
            key = (symbol, section, year, month)
            if key in seen:
                if seen[key]["lot_size"] != lot_size:
                    raise ValueError(
                        f"conflicting lot sizes for {symbol} {year}-{month:02d}"
                    )
                continue
            seen[key] = row
            rows.append(row)
    if not rows:
        raise ValueError("no positive NSE lot-size rows found")
    return rows


class NseFoMktLotsMaster(ContractLotSizeMaster):
    def __init__(self, rows):
        normalized = []
        for row in rows:
            symbol = str(row["symbol"]).strip().upper()
            segment = str(row["segment"]).strip().upper()
            if not symbol or segment not in ("IDX", "STK"):
                raise ValueError("invalid NSE lot-size symbol or segment")
            year = int(row["expiry_year"])
            month = int(row["expiry_month"])
            if not 1 <= month <= 12:
                raise ValueError("invalid expiry month")
            start = _date(row["effective_from"], "effective_from")
            effective_to = row.get("effective_to")
            end = (
                _date(effective_to, "effective_to")
                if effective_to is not None and str(effective_to).strip()
                else None
            )
            if end is not None and end < start:
                raise ValueError("effective_to cannot be before effective_from")
            normalized.append(
                (
                    symbol,
                    segment,
                    year,
                    month,
                    start,
                    end,
                    _lot_size(row["lot_size"]),
                    str(row.get("source") or "provided_contract_master"),
                )
            )
        self._rows = tuple(normalized)

    @classmethod
    def from_csv(
        cls,
        content: str | bytes,
        *,
        effective_from,
        effective_to=None,
        source: str,
    ):
        return cls(
            parse_nse_fo_mktlots(
                content,
                effective_from=effective_from,
                effective_to=effective_to,
                source=source,
            )
        )

    def details(self, contract, trade_date=None) -> dict:
        day = _resolve_trade_date(contract, trade_date)
        key = _contract_key(contract)
        symbol, instrument, expiry = key[0], key[1], key[2]
        segment = "IDX" if instrument.endswith("IDX") else "STK"
        matches = [
            row
            for row in self._rows
            if row[0] == symbol
            and row[1] == segment
            and row[2] == expiry.year
            and row[3] == expiry.month
            and row[4] <= day
            and (row[5] is None or day <= row[5])
        ]
        if not matches:
            raise ValueError(f"no NSE market-lot mapping for {day.isoformat()}")
        if len(matches) != 1:
            raise ValueError(f"ambiguous NSE market-lot mapping for {day.isoformat()}")
        _, _, _, _, _, _, lot_size, source = matches[0]
        return {
            "trade_date": day,
            "lot_size": lot_size,
            "lot_size_source": source,
        }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_nse_fo_mktlots(
    source: str,
    destination: str | Path,
    *,
    expected_sha256: str | None = None,
) -> Path:
    if source not in NSE_FO_MKT_LOTS_SOURCES:
        raise ValueError(f"unknown NSE lot-size source: {source}")
    metadata = NSE_FO_MKT_LOTS_SOURCES[source]
    expected = expected_sha256 or metadata["sha256"]
    target = Path(destination)
    if target.exists():
        if _sha256(target).lower() != expected.lower():
            raise ValueError("existing NSE lot-size file SHA-256 mismatch")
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
            metadata["url"], headers={"User-Agent": "Mozilla/5.0"}
        )
        with temporary as handle:
            with urllib.request.urlopen(request, timeout=60) as response:
                shutil.copyfileobj(response, handle)
        if _sha256(temporary_path).lower() != expected.lower():
            raise ValueError("NSE lot-size download SHA-256 mismatch")
        temporary_path.replace(target)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return target

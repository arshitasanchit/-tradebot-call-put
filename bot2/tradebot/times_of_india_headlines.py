from __future__ import annotations

import csv
import hashlib
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Iterator

from .contract_master import _date


SOURCE_URL = "https://huggingface.co/datasets/community-datasets/times_of_india_news_headlines"
OFFICIAL_DOI = "https://doi.org/10.7910/DVN/DPQMQH"
LICENSE_ID = "CC0-1.0"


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
        raise ValueError("Times of India headlines CSV SHA-256 mismatch")


def _publish_date(value: str):
    text = value.strip()
    if not re.fullmatch(r"[0-9]{8}", text):
        raise ValueError(f"invalid publish_date: {value!r}")
    try:
        return datetime.strptime(text, "%Y%m%d").date()
    except ValueError as exc:
        raise ValueError(f"invalid publish_date: {value!r}") from exc


def _header_key(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def iter_times_of_india_headlines(
    path: str | Path,
    *,
    expected_sha256: str | None = None,
    start_date=None,
    end_date=None,
    keywords: Iterable[str] | None = None,
) -> Iterator[dict]:
    source_path = Path(path)
    _verify_sha256(source_path, expected_sha256)
    start = _date(start_date, "start_date") if start_date is not None else None
    end = _date(end_date, "end_date") if end_date is not None else None
    if start is not None and end is not None and end < start:
        raise ValueError("end_date cannot be before start_date")
    terms = None
    if keywords is not None:
        raw_terms = tuple(keywords)
        if not raw_terms or any(
            not isinstance(term, str) or not term.strip() for term in raw_terms
        ):
            raise ValueError("keywords must contain non-empty strings")
        terms = tuple(term.strip().casefold() for term in raw_terms)
    try:
        with source_path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            first = next(reader, None)
            if first is None:
                return
            normalized = [_header_key(cell) for cell in first]
            has_header = (
                "PUBLISHDATE" in normalized
                and "HEADLINECATEGORY" in normalized
                and "HEADLINETEXT" in normalized
            )
            if has_header:
                columns = {key: index for index, key in enumerate(normalized)}
                if len(columns) != len(normalized):
                    raise ValueError("duplicate Times of India CSV column name")
                date_index = columns["PUBLISHDATE"]
                category_index = columns["HEADLINECATEGORY"]
                text_index = columns["HEADLINETEXT"]
                width = len(first)
                rows = reader
            else:
                if len(first) != 3:
                    raise ValueError("Times of India CSV rows must have exactly three columns")
                date_index, category_index, text_index = 0, 1, 2
                width = 3
                rows = _prepend(first, reader)
            for line_number, values in enumerate(rows, 2 if has_header else 1):
                if not values or not any(cell.strip() for cell in values):
                    continue
                if len(values) != width:
                    raise ValueError(
                        f"Times of India CSV row has {len(values)} columns instead of {width} at line {line_number}"
                    )
                day = _publish_date(values[date_index])
                if start is not None and day < start:
                    continue
                if end is not None and day > end:
                    continue
                category = values[category_index].strip()
                text = values[text_index].strip()
                if not text:
                    raise ValueError(f"empty headline_text at line {line_number}")
                if terms is not None and not any(term in text.casefold() for term in terms):
                    continue
                yield {
                    "publish_date": day.isoformat(),
                    "timestamp": None,
                    "timestamp_basis": "day",
                    "headline_category": category,
                    "title": text,
                    "sentiment": None,
                    "sentiment_source": "unavailable",
                    "source": SOURCE_URL,
                    "origin": OFFICIAL_DOI,
                    "license": LICENSE_ID,
                }
    except (OSError, UnicodeError, csv.Error) as exc:
        raise ValueError(f"invalid Times of India headlines CSV: {exc}") from exc


def _prepend(first: list[str], rows: Iterator[list[str]]) -> Iterator[list[str]]:
    yield first
    yield from rows

from __future__ import annotations

import csv
import hashlib
import io
import math
import re
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Iterable, Iterator

from .contract_master import _date


GDELT_GKG_FILE_URL_PATTERN = "https://data.gdeltproject.org/gkg/{date}.gkg.csv.zip"
GDELT_GKG_CODEBOOK_URL = (
    "https://data.gdeltproject.org/documentation/"
    "GDELT-Global_Knowledge_Graph_Codebook.pdf"
)
_REQUIRED_FIELDS = (
    "DATE",
    "NUMARTS",
    "COUNTS",
    "THEMES",
    "LOCATIONS",
    "PERSONS",
    "ORGANIZATIONS",
    "TONE",
    "CAMEOEVENTIDS",
    "SOURCES",
    "SOURCEURLS",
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
        raise ValueError("GDELT GKG ZIP SHA-256 mismatch")


def gdelt_gkg_url(day) -> str:
    return GDELT_GKG_FILE_URL_PATTERN.format(date=_date(day, "day").strftime("%Y%m%d"))


def download_gdelt_gkg_file(
    day,
    destination: str | Path,
    *,
    expected_sha256: str,
) -> Path:
    day = _date(day, "day")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256 or ""):
        raise ValueError("a valid expected_sha256 is required for GDELT GKG download")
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
            gdelt_gkg_url(day), headers={"User-Agent": "Mozilla/5.0"}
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
            raise ValueError(f"duplicate GDELT GKG column: {cell}")
        columns[key] = index
    return columns


def _split(value: str, delimiter: str = ";") -> list[str]:
    return [part.strip() for part in value.split(delimiter) if part.strip()]


def _tone_values(value: str, line_number: int) -> list[float]:
    parts = value.split(",")
    if len(parts) != 6:
        raise ValueError(f"GDELT GKG TONE needs six values at line {line_number}")
    ranges = ((-100.0, 100.0), (0.0, 100.0), (0.0, 100.0), (0.0, 100.0), (0.0, 100.0), (0.0, 100.0))
    result = []
    for part, (minimum, maximum) in zip(parts, ranges):
        try:
            number = float(part.strip())
        except ValueError as exc:
            raise ValueError(f"invalid GDELT GKG TONE at line {line_number}") from exc
        if not math.isfinite(number) or not minimum <= number <= maximum:
            raise ValueError(f"GDELT GKG TONE out of range at line {line_number}")
        result.append(number)
    return result


def _keywords(value) -> tuple[str, ...] | None:
    if value is None:
        return None
    if isinstance(value, str):
        value = (value,)
    terms = tuple(term.strip().casefold() for term in value)
    if not terms or any(not term for term in terms):
        raise ValueError("keywords must contain non-empty strings")
    return terms


def iter_gdelt_gkg_namesets(
    path: str | Path,
    day,
    *,
    expected_sha256: str | None = None,
    keywords: Iterable[str] | None = None,
) -> Iterator[dict]:
    source_path = Path(path)
    _verify_sha256(source_path, expected_sha256)
    requested_day = _date(day, "day")
    terms = _keywords(keywords)
    try:
        with zipfile.ZipFile(source_path) as archive:
            members = [name for name in archive.namelist() if not name.endswith("/")]
            expected_member = f"{requested_day.strftime('%Y%m%d')}.gkg.csv"
            if members != [expected_member]:
                raise ValueError(
                    f"GDELT GKG ZIP must contain exactly {expected_member}"
                )
            with archive.open(members[0]) as raw:
                reader = csv.reader(
                    io.TextIOWrapper(raw, encoding="utf-8-sig", newline=""),
                    delimiter="\t",
                )
                header = next(reader, None)
                if header is None:
                    raise ValueError("GDELT GKG CSV is empty")
                columns = _header_index(header)
                missing = {_header_key(name) for name in _REQUIRED_FIELDS} - columns.keys()
                if missing:
                    raise ValueError(f"GDELT GKG CSV is missing columns: {sorted(missing)}")
                for line_number, values in enumerate(reader, 2):
                    if not values or not any(cell.strip() for cell in values):
                        continue
                    if len(values) != len(header):
                        raise ValueError(
                            f"GDELT GKG row has {len(values)} columns instead of {len(header)} at line {line_number}"
                        )
                    record = {
                        name: values[columns[_header_key(name)]].strip()
                        for name in _REQUIRED_FIELDS
                    }
                    row_day = _date(record["DATE"], "GDELT GKG DATE")
                    if row_day != requested_day:
                        raise ValueError(
                            f"GDELT GKG date {row_day} does not match {requested_day}"
                        )
                    if not re.fullmatch(r"[0-9]+", record["NUMARTS"]):
                        raise ValueError(f"invalid NUMARTS at line {line_number}")
                    num_articles = int(record["NUMARTS"])
                    if num_articles <= 0:
                        raise ValueError(f"NUMARTS must be positive at line {line_number}")
                    tone, positive, negative, polarity, activity, self_group = _tone_values(
                        record["TONE"], line_number
                    )
                    organizations = _split(record["ORGANIZATIONS"])
                    themes = _split(record["THEMES"])
                    locations = _split(record["LOCATIONS"])
                    persons = _split(record["PERSONS"])
                    sources = _split(record["SOURCES"])
                    article_urls = _split(record["SOURCEURLS"], "<UDIV>")
                    if terms is not None:
                        haystack = " ".join(
                            (record["ORGANIZATIONS"], record["THEMES"], record["SOURCEURLS"])
                        ).casefold()
                        if not any(term in haystack for term in terms):
                            continue
                    yield {
                        "publish_date": requested_day.isoformat(),
                        "timestamp": None,
                        "timestamp_basis": "gdelt_gkg_publication_day",
                        "num_articles": num_articles,
                        "counts": _split(record["COUNTS"]),
                        "themes": themes,
                        "locations": locations,
                        "persons": persons,
                        "organizations": organizations,
                        "tone": tone,
                        "sentiment": tone / 100.0,
                        "sentiment_source": "gdelt_gkg_nameset_tone_scaled",
                        "sentiment_basis": "nameset_average_daily_not_article_level",
                        "positive_score": positive,
                        "negative_score": negative,
                        "polarity": polarity,
                        "activity_reference_density": activity,
                        "self_group_reference_density": self_group,
                        "cameo_event_ids": _split(record["CAMEOEVENTIDS"], ","),
                        "sources": sources,
                        "article_urls": article_urls,
                        "source": "gdelt_gkg_1_0_nameset",
                        "source_file": gdelt_gkg_url(requested_day),
                        "codebook": GDELT_GKG_CODEBOOK_URL,
                    }
    except (OSError, EOFError, UnicodeError, csv.Error, zipfile.BadZipFile) as exc:
        raise ValueError(f"invalid GDELT GKG ZIP/CSV: {exc}") from exc

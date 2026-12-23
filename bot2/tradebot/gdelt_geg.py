from __future__ import annotations

import gzip
import hashlib
import json
import re
import shutil
import tempfile
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Iterator, Mapping

from .microstructure_adapters import _number, parse_timestamp


GDELT_GEG_MASTER_FILE_LIST_URL = (
    "https://data.gdeltproject.org/gdeltv3/geg_gcnlapi/MASTERFILELIST.TXT"
)
GDELT_GEG_FILE_URL_PATTERN = (
    "https://data.gdeltproject.org/gdeltv3/geg_gcnlapi/"
    "{timestamp}.geg-gcnlapi.json.gz"
)


def _required_text(item: Mapping, name: str) -> str:
    value = item.get(name)
    if value is None or not str(value).strip():
        raise ValueError(f"GDELT GEG article needs {name}")
    return str(value).strip()


def _optional_number(item: Mapping, name: str, minimum=None, maximum=None):
    value = item.get(name)
    if value is None or value == "":
        return None
    number = _number(value, f"GDELT GEG {name}")
    if minimum is not None and number < minimum:
        raise ValueError(f"GDELT GEG {name} must be at least {minimum}")
    if maximum is not None and number > maximum:
        raise ValueError(f"GDELT GEG {name} must be at most {maximum}")
    return number


def _entities(value) -> list[dict]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError("GDELT GEG entities must be a list")
    result = []
    for entity in value:
        if not isinstance(entity, Mapping):
            raise ValueError("GDELT GEG entity must be an object")
        _required_text(entity, "name")
        normalized = dict(entity)
        if entity.get("numMentions") is not None:
            mentions = _number(entity["numMentions"], "GDELT GEG numMentions")
            if mentions < 0 or mentions != int(mentions):
                raise ValueError("GDELT GEG numMentions must be a non-negative integer")
            normalized["numMentions"] = int(mentions)
        if entity.get("avgSalience") is not None:
            salience = _number(entity["avgSalience"], "GDELT GEG avgSalience")
            if not 0.0 <= salience <= 1.0:
                raise ValueError("GDELT GEG avgSalience must be between 0 and 1")
            normalized["avgSalience"] = salience
        result.append(normalized)
    return result


def gdelt_geg_article_from_mapping(item: Mapping) -> dict:
    if not isinstance(item, Mapping):
        raise ValueError("GDELT GEG article must be an object")
    date_text = _required_text(item, "date")
    url = _required_text(item, "url")
    lang = _required_text(item, "lang")
    score = _optional_number(item, "score", minimum=-1.0, maximum=1.0)
    record = {
        "timestamp": parse_timestamp(date_text),
        "timestamp_basis": "gdelt_geg_date_seen_utc",
        "source": "gdelt_geg_gcnlapi",
        "date": date_text,
        "url": url,
        "lang": lang,
        "score": score,
        "polarity": _optional_number(item, "polarity"),
        "magnitude": _optional_number(item, "magnitude", minimum=0.0),
        "entities": _entities(item.get("entities")),
    }
    if score is not None:
        record["sentiment"] = score
        record["sentiment_source"] = "gdelt_geg_gcnlapi_score"
    else:
        record["sentiment_source"] = "unavailable"
    return record


def _verify_md5(path: Path, expected: str | None) -> None:
    if expected is None:
        return
    if not re.fullmatch(r"[0-9a-fA-F]{32}", expected):
        raise ValueError("a valid expected MD5 is required for GDELT GEG data")
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest().lower() != expected.lower():
        raise ValueError("GDELT GEG file MD5 mismatch")


def _open_text(path: Path):
    with path.open("rb") as handle:
        compressed = handle.read(2) == b"\x1f\x8b"
    if compressed:
        return gzip.open(path, "rt", encoding="utf-8-sig")
    return path.open("r", encoding="utf-8-sig")


def iter_gdelt_geg_articles(
    path: str | Path, expected_md5: str | None = None
) -> Iterator[dict]:
    source = Path(path)
    _verify_md5(source, expected_md5)
    with _open_text(source) as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"invalid GDELT GEG JSON at line {line_number}"
                ) from exc
            yield gdelt_geg_article_from_mapping(item)


def load_gdelt_geg_articles(
    path: str | Path, expected_md5: str | None = None
) -> list[dict]:
    return list(iter_gdelt_geg_articles(path, expected_md5))


def _timestamp(value: str) -> str:
    text = str(value)
    if not re.fullmatch(r"\d{14}", text):
        raise ValueError("GDELT GEG timestamp must be YYYYMMDDHHMMSS")
    try:
        datetime.strptime(text, "%Y%m%d%H%M%S")
    except ValueError as exc:
        raise ValueError("invalid GDELT GEG timestamp") from exc
    return text


def _download_verified(url: str, destination: str | Path, expected_md5: str) -> Path:
    if not re.fullmatch(r"[0-9a-fA-F]{32}", expected_md5 or ""):
        raise ValueError("a valid expected MD5 is required for GDELT GEG download")
    target = Path(destination)
    if target.exists():
        _verify_md5(target, expected_md5)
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
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with temporary as handle:
            with urllib.request.urlopen(request, timeout=60) as response:
                shutil.copyfileobj(response, handle)
        _verify_md5(temporary_path, expected_md5)
        temporary_path.replace(target)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return target


def download_gdelt_geg_file(
    timestamp: str,
    destination: str | Path,
    *,
    expected_md5: str,
) -> Path:
    text = _timestamp(timestamp)
    url = GDELT_GEG_FILE_URL_PATTERN.format(timestamp=text)
    return _download_verified(url, destination, expected_md5)


def download_gdelt_geg_master_file_list(
    destination: str | Path, *, expected_md5: str
) -> Path:
    return _download_verified(
        GDELT_GEG_MASTER_FILE_LIST_URL, destination, expected_md5
    )

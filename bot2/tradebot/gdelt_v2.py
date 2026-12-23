from __future__ import annotations

import csv
import hashlib
import io
import re
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Iterator, Mapping, Sequence

from .microstructure_adapters import _number, parse_timestamp


GDELT_V2_SOURCE_FIELDS = (
    "GlobalEventID",
    "Day",
    "MonthYear",
    "Year",
    "FractionDate",
    "Actor1Code",
    "Actor1Name",
    "Actor1CountryCode",
    "Actor1KnownGroupCode",
    "Actor1EthnicCode",
    "Actor1Religion1Code",
    "Actor1Religion2Code",
    "Actor1Type1Code",
    "Actor1Type2Code",
    "Actor1Type3Code",
    "Actor2Code",
    "Actor2Name",
    "Actor2CountryCode",
    "Actor2KnownGroupCode",
    "Actor2EthnicCode",
    "Actor2Religion1Code",
    "Actor2Religion2Code",
    "Actor2Type1Code",
    "Actor2Type2Code",
    "Actor2Type3Code",
    "IsRootEvent",
    "EventCode",
    "EventBaseCode",
    "EventRootCode",
    "QuadClass",
    "GoldsteinScale",
    "NumMentions",
    "NumSources",
    "NumArticles",
    "AvgTone",
    "Actor1Geo_Type",
    "Actor1Geo_Fullname",
    "Actor1Geo_CountryCode",
    "Actor1Geo_ADM1Code",
    "Actor1Geo_ADM2Code",
    "Actor1Geo_Lat",
    "Actor1Geo_Long",
    "Actor1Geo_FeatureID",
    "Actor2Geo_Type",
    "Actor2Geo_Fullname",
    "Actor2Geo_CountryCode",
    "Actor2Geo_ADM1Code",
    "Actor2Geo_ADM2Code",
    "Actor2Geo_Lat",
    "Actor2Geo_Long",
    "Actor2Geo_FeatureID",
    "ActionGeo_Type",
    "ActionGeo_Fullname",
    "ActionGeo_CountryCode",
    "ActionGeo_ADM1Code",
    "ActionGeo_ADM2Code",
    "ActionGeo_Lat",
    "ActionGeo_Long",
    "ActionGeo_FeatureID",
    "DATEADDED",
    "SOURCEURL",
)

GDELT_V2_EVENT_FIELDS = (
    "global_event_id",
    "day",
    "month_year",
    "year",
    "fraction_date",
    "actor1_code",
    "actor1_name",
    "actor1_country_code",
    "actor1_known_group_code",
    "actor1_ethnic_code",
    "actor1_religion1_code",
    "actor1_religion2_code",
    "actor1_type1_code",
    "actor1_type2_code",
    "actor1_type3_code",
    "actor2_code",
    "actor2_name",
    "actor2_country_code",
    "actor2_known_group_code",
    "actor2_ethnic_code",
    "actor2_religion1_code",
    "actor2_religion2_code",
    "actor2_type1_code",
    "actor2_type2_code",
    "actor2_type3_code",
    "is_root_event",
    "event_code",
    "event_base_code",
    "event_root_code",
    "quad_class",
    "goldstein_scale",
    "num_mentions",
    "num_sources",
    "num_articles",
    "avg_tone",
    "actor1_geo_type",
    "actor1_geo_fullname",
    "actor1_geo_country_code",
    "actor1_geo_adm1_code",
    "actor1_geo_adm2_code",
    "actor1_geo_lat",
    "actor1_geo_long",
    "actor1_geo_feature_id",
    "actor2_geo_type",
    "actor2_geo_fullname",
    "actor2_geo_country_code",
    "actor2_geo_adm1_code",
    "actor2_geo_adm2_code",
    "actor2_geo_lat",
    "actor2_geo_long",
    "actor2_geo_feature_id",
    "action_geo_type",
    "action_geo_fullname",
    "action_geo_country_code",
    "action_geo_adm1_code",
    "action_geo_adm2_code",
    "action_geo_lat",
    "action_geo_long",
    "action_geo_feature_id",
    "dateadded",
    "sourceurl",
)

_NUMERIC_FIELDS = {
    "year": int,
    "fraction_date": float,
    "is_root_event": int,
    "quad_class": int,
    "goldstein_scale": float,
    "num_mentions": int,
    "num_sources": int,
    "num_articles": int,
    "avg_tone": float,
    "actor1_geo_type": int,
    "actor1_geo_lat": float,
    "actor1_geo_long": float,
    "actor2_geo_type": int,
    "actor2_geo_lat": float,
    "actor2_geo_long": float,
    "action_geo_type": int,
    "action_geo_lat": float,
    "action_geo_long": float,
}


def _normalize(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


_LOOKUP = {}
for _index, (_source, _canonical) in enumerate(zip(GDELT_V2_SOURCE_FIELDS, GDELT_V2_EVENT_FIELDS)):
    _LOOKUP[_normalize(_source)] = _index
    _LOOKUP[_normalize(_canonical)] = _index


def _mapping_values(item: Mapping) -> list:
    normalized = {_normalize(str(key)): value for key, value in item.items()}
    values = [None] * len(GDELT_V2_EVENT_FIELDS)
    for key, value in normalized.items():
        index = _LOOKUP.get(key)
        if index is not None:
            values[index] = value
    return values


def _convert(name: str, value):
    if value is None or value == "":
        return None
    converter = _NUMERIC_FIELDS.get(name)
    if converter is None:
        return value
    try:
        return converter(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid GDELT {name}: {value}") from exc


def gdelt_v2_event_from_row(row: Sequence | Mapping) -> dict:
    if isinstance(row, Mapping):
        values = _mapping_values(row)
    elif isinstance(row, Sequence) and not isinstance(row, (str, bytes, bytearray)):
        values = list(row)
    else:
        raise ValueError("GDELT v2 event must be a mapping or a field sequence")
    if len(values) != len(GDELT_V2_EVENT_FIELDS):
        raise ValueError(
            f"GDELT v2 event needs {len(GDELT_V2_EVENT_FIELDS)} fields; got {len(values)}"
        )
    record = {
        name: _convert(name, value)
        for name, value in zip(GDELT_V2_EVENT_FIELDS, values)
    }
    if record["dateadded"] is None:
        raise ValueError("GDELT v2 event needs DATEADDED")
    record["timestamp"] = parse_timestamp(str(record["dateadded"]))
    record["timestamp_basis"] = "gdelt_v2_dateadded_utc"
    record["source"] = "gdelt_v2_events"
    record["url"] = record["sourceurl"]
    if record["avg_tone"] is not None:
        tone = _number(record["avg_tone"], "GDELT AvgTone")
        if not -100.0 <= tone <= 100.0:
            raise ValueError("GDELT AvgTone must be between -100 and 100")
        record["sentiment"] = tone / 100.0
        record["sentiment_source"] = "gdelt_v2_avg_tone_scaled"
    else:
        record["sentiment_source"] = "unavailable"
    return record


def _verify_md5(path: Path, expected: str | None) -> None:
    if expected is None:
        return
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest().lower() != expected.lower():
        raise ValueError("GDELT file MD5 mismatch")


def download_gdelt_v2_event_file(
    timestamp: str,
    destination: str | Path,
    *,
    expected_md5: str,
) -> Path:
    if not re.fullmatch(r"\d{14}", str(timestamp)):
        raise ValueError("GDELT timestamp must be YYYYMMDDHHMMSS")
    try:
        datetime.strptime(str(timestamp), "%Y%m%d%H%M%S")
    except ValueError as exc:
        raise ValueError("invalid GDELT timestamp") from exc
    if not re.fullmatch(r"[0-9a-fA-F]{32}", expected_md5 or ""):
        raise ValueError("a valid expected MD5 is required for GDELT download")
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
        url = f"https://data.gdeltproject.org/gdeltv2/{timestamp}.export.CSV.zip"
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


def _rows(handle) -> Iterator[list]:
    text = io.TextIOWrapper(handle, encoding="utf-8-sig", newline="")
    for row in csv.reader(text, delimiter="\t", quoting=csv.QUOTE_NONE):
        if row and any(value != "" for value in row):
            yield row


def iter_gdelt_v2_events(path: str | Path, expected_md5: str | None = None) -> Iterator[dict]:
    source = Path(path)
    _verify_md5(source, expected_md5)
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as archive:
            members = [name for name in archive.namelist() if not name.endswith("/")]
            if len(members) != 1:
                raise ValueError("GDELT zip must contain exactly one event file")
            with archive.open(members[0]) as handle:
                for row in _rows(handle):
                    yield gdelt_v2_event_from_row(row)
    else:
        with source.open("rb") as handle:
            for row in _rows(handle):
                yield gdelt_v2_event_from_row(row)


def load_gdelt_v2_events(path: str | Path, expected_md5: str | None = None) -> list[dict]:
    return list(iter_gdelt_v2_events(path, expected_md5))

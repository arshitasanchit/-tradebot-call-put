from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Iterator

from .nse_decoder import decode_nse_fao_records


NSE_FAO_SAMPLE_URL = (
    "https://nsearchives.nseindia.com/web/sites/default/files/inline-files/"
    "Sample_FOsegment.zip"
)
NSE_FAO_SAMPLE_AGREEMENT_URL = (
    "https://nsearchives.nseindia.com/web/sites/default/files/inline-files/"
    "NDAL-v.2024-Historical%20Order%20and%20Trade%20Data%20Agreement.docx"
)
NSE_FAO_SAMPLE_SIZE = 9_267_715
NSE_FAO_SAMPLE_SHA256 = (
    "9d3eb704a03935b8a3c831c62a161a6070228dd17cce4f7320f400ab63062f85"
)
NSE_FAO_SAMPLE_MEMBERS = {
    "FAO/FAO_Orders_DDMMYYYY_XX.txt": ("orders", 33_900_000),
    "FAO/FAO_Trades_DDMMYYYY_XX.txt": ("trades", 37_500_000),
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_nse_fao_sample(
    path: str | Path,
    *,
    expected_sha256: str | None = NSE_FAO_SAMPLE_SHA256,
    expected_size: int | None = NSE_FAO_SAMPLE_SIZE,
    expected_members=NSE_FAO_SAMPLE_MEMBERS,
) -> dict:
    source = Path(path)
    if expected_size is not None and source.stat().st_size != expected_size:
        raise ValueError("NSE F&O sample size does not match the pinned metadata")
    digest = _sha256(source)
    if expected_sha256 is not None and digest.lower() != expected_sha256.lower():
        raise ValueError("NSE F&O sample SHA-256 mismatch")
    if not zipfile.is_zipfile(source):
        raise ValueError("NSE F&O sample must be a ZIP archive")
    with zipfile.ZipFile(source) as archive:
        infos = {
            info.filename: info
            for info in archive.infolist()
            if not info.is_dir()
        }
        if expected_members is not None:
            if set(infos) != set(expected_members):
                raise ValueError("NSE F&O sample ZIP members do not match the manifest")
            for name, (_, size) in expected_members.items():
                if infos[name].file_size != size:
                    raise ValueError(f"NSE F&O sample member size mismatch: {name}")
        elif not infos:
            raise ValueError("NSE F&O sample ZIP is empty")
        bad_member = archive.testzip()
        if bad_member is not None:
            raise ValueError(f"NSE F&O sample ZIP CRC failure: {bad_member}")
    return {
        "size": source.stat().st_size,
        "sha256": digest,
        "members": {
            name: {"size": info.file_size}
            for name, info in infos.items()
        },
    }


def iter_nse_fao_sample(
    path: str | Path,
    kind: str,
    epoch_timezone,
    *,
    spec_version: str,
    expected_sha256: str | None = NSE_FAO_SAMPLE_SHA256,
    expected_size: int | None = NSE_FAO_SAMPLE_SIZE,
    expected_members=NSE_FAO_SAMPLE_MEMBERS,
) -> Iterator[dict]:
    if kind not in ("orders", "trades"):
        raise ValueError("kind must be orders or trades")
    if expected_members is None:
        raise ValueError("expected_members is required to select a NSE sample stream")
    verify_nse_fao_sample(
        path,
        expected_sha256=expected_sha256,
        expected_size=expected_size,
        expected_members=expected_members,
    )
    members = [
        name
        for name, (member_kind, _) in expected_members.items()
        if member_kind == kind
    ]
    if len(members) != 1:
        raise ValueError(f"NSE sample manifest needs exactly one {kind} member")
    with zipfile.ZipFile(Path(path)) as archive:
        with archive.open(members[0]) as handle:
            yield from decode_nse_fao_records(
                handle, kind, epoch_timezone, spec_version=spec_version
            )


def download_nse_fao_sample(
    destination: str | Path,
    *,
    expected_sha256: str | None = NSE_FAO_SAMPLE_SHA256,
    expected_size: int | None = NSE_FAO_SAMPLE_SIZE,
    expected_members=NSE_FAO_SAMPLE_MEMBERS,
) -> Path:
    target = Path(destination)
    if target.exists():
        verify_nse_fao_sample(
            target,
            expected_sha256=expected_sha256,
            expected_size=expected_size,
            expected_members=expected_members,
        )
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
        with temporary as handle:
            request = urllib.request.Request(
                NSE_FAO_SAMPLE_URL,
                headers={"User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                shutil.copyfileobj(response, handle)
        verify_nse_fao_sample(
            temporary_path,
            expected_sha256=expected_sha256,
            expected_size=expected_size,
            expected_members=expected_members,
        )
        temporary_path.replace(target)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return target


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Verify or fetch NSE's public F&O sample")
    parser.add_argument("path", type=Path)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args(argv)
    path = args.path
    if args.download:
        path = download_nse_fao_sample(path)
    metadata = verify_nse_fao_sample(path)
    print(json.dumps(metadata, sort_keys=True))


if __name__ == "__main__":
    main()

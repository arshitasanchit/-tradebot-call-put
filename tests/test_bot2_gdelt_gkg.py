import csv
import hashlib
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.gdelt_gkg import (
    download_gdelt_gkg_file,
    gdelt_gkg_url,
    iter_gdelt_gkg_namesets,
)


FIELDS = [
    "DATE", "NUMARTS", "COUNTS", "THEMES", "LOCATIONS", "PERSONS",
    "ORGANIZATIONS", "TONE", "CAMEOEVENTIDS", "SOURCES", "SOURCEURLS",
]


def make_row(**changes):
    row = {field: "" for field in FIELDS}
    row.update(
        {
            "DATE": "20240101",
            "NUMARTS": "2",
            "COUNTS": "",
            "THEMES": "ECON_STOCKMARKET;",
            "LOCATIONS": "India#IN#IN",
            "PERSONS": "",
            "ORGANIZATIONS": "bank nifty;wipro",
            "TONE": "10,20,30,40,50,60",
            "CAMEOEVENTIDS": "1,2",
            "SOURCES": "indiatimes.com;moneycontrol.com",
            "SOURCEURLS": "https://example.com/a<UDIV>https://example.com/b",
        }
    )
    row.update(changes)
    return row


def make_zip(rows, member="20240101.gkg.csv"):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(member, text.getvalue().encode())
    return buffer.getvalue()


class GdeltGkgTests(unittest.TestCase):
    def test_nameset_parser_preserves_day_tone_and_article_metadata(self):
        other = make_row(
            NUMARTS="1",
            THEMES="SPORT;",
            ORGANIZATIONS="other",
            TONE="-10,0,0,0,0,0",
            SOURCES="example.com",
            SOURCEURLS="https://example.com/other",
        )
        payload = make_zip([make_row(), other])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gkg.zip"
            path.write_bytes(payload)
            rows = list(
                iter_gdelt_gkg_namesets(
                    path,
                    "2024-01-01",
                    expected_sha256=digest,
                    keywords=["nifty"],
                )
            )
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row["publish_date"], "2024-01-01")
            self.assertIsNone(row["timestamp"])
            self.assertEqual(row["timestamp_basis"], "gdelt_gkg_publication_day")
            self.assertEqual(row["num_articles"], 2)
            self.assertEqual(row["tone"], 10)
            self.assertEqual(row["sentiment"], 0.1)
            self.assertEqual(row["sentiment_source"], "gdelt_gkg_nameset_tone_scaled")
            self.assertEqual(row["positive_score"], 20)
            self.assertEqual(row["negative_score"], 30)
            self.assertEqual(row["polarity"], 40)
            self.assertEqual(row["activity_reference_density"], 50)
            self.assertEqual(row["self_group_reference_density"], 60)
            self.assertEqual(row["article_urls"], ["https://example.com/a", "https://example.com/b"])
            self.assertNotIn("title", row)
            self.assertEqual(len(list(iter_gdelt_gkg_namesets(path, "2024-01-01"))), 2)

    def test_invalid_tone_dates_counts_members_and_hash_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gkg.zip"
            for tone in ("1,2,3,4,5", "101,0,0,0,0,0", "1,-1,0,0,0,0", "x,0,0,0,0,0"):
                path.write_bytes(make_zip([make_row(TONE=tone)]))
                with self.assertRaises(ValueError):
                    list(iter_gdelt_gkg_namesets(path, "2024-01-01"))
            path.write_bytes(make_zip([make_row(NUMARTS="0")]))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01"))
            path.write_bytes(make_zip([make_row(DATE="20240102")]))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01"))
            path.write_bytes(make_zip([make_row()], member="wrong.csv"))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01"))
            path.write_bytes(b"not a zip")
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01"))
            path.write_bytes(make_zip([make_row()]))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01", expected_sha256="0" * 64))

    def test_downloader_verifies_url_hash_and_user_agent(self):
        payload = make_zip([make_row()])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "gkg.zip"
            with patch(
                "bot2.tradebot.gdelt_gkg.urllib.request.urlopen",
                return_value=io.BytesIO(payload),
            ) as urlopen:
                result = download_gdelt_gkg_file("2024-01-01", target, expected_sha256=digest)
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), payload)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            self.assertEqual(request.full_url, gdelt_gkg_url("2024-01-01"))
            self.assertIn("20240101.gkg.csv.zip", request.full_url)
            with self.assertRaises(ValueError):
                download_gdelt_gkg_file("2024-01-01", target, expected_sha256="0" * 64)
            with self.assertRaises(ValueError):
                download_gdelt_gkg_file("bad", target, expected_sha256=digest)

    def test_keyword_validation_and_empty_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "gkg.zip"
            path.write_bytes(make_zip([make_row()]))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01", keywords=[]))
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(path, "2024-01-01", keywords=[" "]))
            empty = Path(directory) / "empty.zip"
            with zipfile.ZipFile(empty, "w") as archive:
                archive.writestr("20240101.gkg.csv", b"")
            with self.assertRaises(ValueError):
                list(iter_gdelt_gkg_namesets(empty, "2024-01-01"))


if __name__ == "__main__":
    unittest.main()

import csv
import hashlib
import tempfile
import unittest
from pathlib import Path

from bot2.tradebot.times_of_india_headlines import iter_times_of_india_headlines


class TimesOfIndiaHeadlinesTests(unittest.TestCase):
    def write_csv(self, directory, rows, header=False):
        path = Path(directory) / "india-news-headlines.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            if header:
                writer.writerow(["publish_date", "headline_category", "headline_text"])
            writer.writerows(rows)
        return path

    def test_headerless_rows_preserve_day_precision_and_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(
                directory,
                [
                    ["20240101", "business.markets", "NIFTY rallies on growth"],
                    ["20240102", "sports.cricket", "India wins match"],
                    ["20240103", "business.markets", "Bank Nifty falls"],
                ],
            )
            rows = list(
                iter_times_of_india_headlines(
                    path,
                    start_date="2024-01-01",
                    end_date="2024-01-03",
                    keywords=["nifty"],
                )
            )
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["publish_date"], "2024-01-01")
            self.assertEqual(rows[0]["title"], "NIFTY rallies on growth")
            self.assertIsNone(rows[0]["timestamp"])
            self.assertEqual(rows[0]["timestamp_basis"], "day")
            self.assertIsNone(rows[0]["sentiment"])
            self.assertEqual(rows[0]["sentiment_source"], "unavailable")
            self.assertEqual(rows[0]["license"], "CC0-1.0")

    def test_header_and_pinned_hash_are_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(
                directory,
                [["20240102", "business.markets", "RBI keeps rates unchanged"]],
                header=True,
            )
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            rows = list(
                iter_times_of_india_headlines(
                    path,
                    expected_sha256=digest,
                    start_date="2024-01-02",
                    end_date="2024-01-02",
                )
            )
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["headline_category"], "business.markets")
            with self.assertRaises(ValueError):
                list(iter_times_of_india_headlines(path, expected_sha256="0" * 64))

    def test_invalid_dates_columns_keywords_and_ranges_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_csv(directory, [["2024-01-01", "business", "bad date"]])
            with self.assertRaises(ValueError):
                list(iter_times_of_india_headlines(path))
            path = self.write_csv(directory, [["20240101", "business"]])
            with self.assertRaises(ValueError):
                list(iter_times_of_india_headlines(path))
            path = self.write_csv(directory, [["20240101", "business", ""]])
            with self.assertRaises(ValueError):
                list(iter_times_of_india_headlines(path))
            path = self.write_csv(directory, [["20240101", "business", "valid"]])
            with self.assertRaises(ValueError):
                list(iter_times_of_india_headlines(path, keywords=[]))
            with self.assertRaises(ValueError):
                list(
                    iter_times_of_india_headlines(
                        path, start_date="2024-02-01", end_date="2024-01-01"
                    )
                )

    def test_empty_file_is_empty_not_fabricated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.csv"
            path.write_text("", encoding="utf-8")
            self.assertEqual(list(iter_times_of_india_headlines(path)), [])


if __name__ == "__main__":
    unittest.main()

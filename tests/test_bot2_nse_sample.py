import hashlib
import tempfile
import unittest
import zipfile
from datetime import timezone
from pathlib import Path

from bot2.tradebot.nse_decoder import NSE_SPEC_V1_15, NSE_SPEC_V1_19
from bot2.tradebot.nse_sample import (
    download_nse_fao_sample,
    iter_nse_fao_sample,
    verify_nse_fao_sample,
)
from tests.test_bot2_nse_decoder import full_order, full_trade


class NseSampleTests(unittest.TestCase):
    def make_sample(self, directory):
        path = Path(directory) / "sample.zip"
        order_record = full_order() + b"\n"
        trade_record = full_trade(124) + b"\n"
        members = {
            "FAO/FAO_Orders_DDMMYYYY_XX.txt": ("orders", len(order_record)),
            "FAO/FAO_Trades_DDMMYYYY_XX.txt": ("trades", len(trade_record)),
        }
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("FAO/FAO_Orders_DDMMYYYY_XX.txt", order_record)
            archive.writestr("FAO/FAO_Trades_DDMMYYYY_XX.txt", trade_record)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        return path, members, digest

    def test_verified_zip_streams_only_requested_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path, members, digest = self.make_sample(directory)
            metadata = verify_nse_fao_sample(
                path,
                expected_sha256=digest,
                expected_size=None,
                expected_members=members,
            )
            self.assertEqual(metadata["sha256"], digest)
            orders = list(
                iter_nse_fao_sample(
                    path,
                    "orders",
                    timezone.utc,
                    spec_version=NSE_SPEC_V1_15,
                    expected_sha256=digest,
                    expected_size=None,
                    expected_members=members,
                )
            )
            trades = list(
                iter_nse_fao_sample(
                    path,
                    "trades",
                    timezone.utc,
                    spec_version=NSE_SPEC_V1_19,
                    expected_sha256=digest,
                    expected_size=None,
                    expected_members=members,
                )
            )
            self.assertEqual(len(orders), 1)
            self.assertEqual(len(trades), 1)
            self.assertEqual(orders[0]["order_id"], "0000000000000001")
            self.assertEqual(trades[0]["trade_id"], "00000000000000001")
            self.assertNotIn("aggressor_side", trades[0])
            self.assertEqual(
                download_nse_fao_sample(
                    path,
                    expected_sha256=digest,
                    expected_size=None,
                    expected_members=members,
                ),
                path,
            )

    def test_hash_and_member_mismatch_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path, members, digest = self.make_sample(directory)
            with self.assertRaises(ValueError):
                verify_nse_fao_sample(
                    path,
                    expected_sha256="0" * 64,
                    expected_size=None,
                    expected_members=members,
                )
            with self.assertRaises(ValueError):
                verify_nse_fao_sample(
                    path,
                    expected_sha256=digest,
                    expected_size=None,
                    expected_members={},
                )


if __name__ == "__main__":
    unittest.main()

import csv
import gzip
import hashlib
import io
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.nse_fo_contract import (
    build_contract_lot_size_master,
    download_nse_fo_contract_master,
    nse_fo_contract_url,
    parse_nse_fo_contract_master,
)


FIELDS = [
    "FinInstrmId", "UndrlygFinInstrmId", "FinInstrmNm", "TckrSymb", "StockNm",
    "XpryDt", "StrkPric", "OptnTp", "PrtdToTrad", "MinLot", "NewBrdLotQty",
    "BidIntrvl", "StartDt", "EndDt", "MtrtyDt", "DelFlg", "TradgStsNrmlMkt",
    "ElgbltyNrmlMkt", "ISIN",
]


def make_row(**changes):
    row = {field: "" for field in FIELDS}
    row.update(
        {
            "FinInstrmId": "35000",
            "FinInstrmNm": "OPTIDX",
            "TckrSymb": "NIFTY",
            "StockNm": "NIFTY24SEP22000CE",
            "XpryDt": "1411828200",
            "StrkPric": "2200000",
            "OptnTp": "CE",
            "PrtdToTrad": "1",
            "MinLot": "25",
            "NewBrdLotQty": "25",
            "BidIntrvl": "5",
            "StartDt": "1404000000",
            "EndDt": "0",
            "MtrtyDt": "1411828200",
            "DelFlg": "N",
            "TradgStsNrmlMkt": "2",
            "ElgbltyNrmlMkt": "1",
            "ISIN": "INE000000000",
        }
    )
    row.update(changes)
    return row


def make_placeholder():
    return make_row(
        FinInstrmId="35238",
        FinInstrmNm="",
        TckrSymb="",
        StockNm="",
        XpryDt="0",
        StrkPric="0",
        OptnTp="",
        PrtdToTrad="0",
        MinLot="0",
        NewBrdLotQty="0",
        StartDt="1374019200",
        MtrtyDt="1404052200",
    )


def make_gzip(rows):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb") as handle:
        handle.write(text.getvalue().encode())
    return buffer.getvalue()


class NseFoContractTests(unittest.TestCase):
    def test_parser_decodes_official_schema_and_skips_non_contract_rows(self):
        future = make_row(
            FinInstrmNm="FUTIDX",
            StockNm="NIFTY24SEPFUT",
            StrkPric="-1",
            OptnTp="XX",
            PrtdToTrad="0",
        )
        test_row = make_row(
            FinInstrmNm="FUTSTK",
            TckrSymb="011NSETEST",
            StockNm="011NSETEST36DECFUT",
            StrkPric="-1",
            OptnTp="XX",
            NewBrdLotQty="50",
            MinLot="50",
        )
        payload = make_gzip([make_row(), future, make_placeholder(), test_row])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.csv.gz"
            path.write_bytes(payload)
            rows = parse_nse_fo_contract_master(
                path,
                "2024-08-29",
                epoch_timezone="UTC",
                expected_sha256=digest,
            )
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["expiry"], "2024-09-26")
            self.assertEqual(rows[0]["strike"], Decimal("22000"))
            self.assertEqual(rows[0]["lot_size"], 25)
            self.assertEqual(rows[0]["effective_from"], "2024-08-29")
            self.assertEqual(rows[0]["effective_to"], "2024-08-29")
            self.assertEqual(rows[1]["instrument"], "FUTIDX")
            self.assertEqual(rows[1]["option_type"], "FF")
            self.assertEqual(rows[1]["strike"], Decimal(0))
            self.assertEqual(rows[1]["permitted_to_trade"], "0")
            master = build_contract_lot_size_master(
                path,
                "2024-08-29",
                epoch_timezone="UTC",
                expected_sha256=digest,
            )
            details = master.details(
                {
                    "symbol": "NIFTY",
                    "instrument": "OPTIDX",
                    "expiry": "2024-09-26",
                    "strike": 22000,
                    "option_type": "CE",
                },
                date(2024, 8, 29),
            )
            self.assertEqual(details["lot_size"], 25)
            self.assertIn("NSE_FO_contract_29082024", details["lot_size_source"])

    def test_timezone_is_mandatory_and_expiry_uses_nse_epoch(self):
        payload = make_gzip([make_row()])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.csv.gz"
            path.write_bytes(payload)
            with self.assertRaises((TypeError, ValueError)):
                parse_nse_fo_contract_master(path, "2024-08-29")
            rows = parse_nse_fo_contract_master(
                path, "2024-08-29", epoch_timezone="Asia/Kolkata"
            )
            self.assertEqual(rows[0]["expiry"], "2024-09-26")
            self.assertEqual(
                nse_fo_contract_url("2024-08-29"),
                "https://nsearchives.nseindia.com/content/fo/NSE_FO_contract_29082024.csv.gz",
            )

    def test_invalid_lot_duplicate_date_status_and_hash_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.csv.gz"
            for bad_lot in ("0", "2.5", ""):
                path.write_bytes(make_gzip([make_row(NewBrdLotQty=bad_lot)]))
                with self.assertRaises(ValueError):
                    parse_nse_fo_contract_master(
                        path, "2024-08-29", epoch_timezone="UTC"
                    )
            path.write_bytes(make_gzip([make_row(), make_row()]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(make_gzip([make_row(XpryDt="0")]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(make_gzip([make_row(StrkPric="0", OptnTp="XX", FinInstrmNm="FUTIDX")]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(make_gzip([make_row(DelFlg="Y")]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(make_gzip([make_row(FinInstrmNm="UNKNOWN")]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(b"not a gzip")
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path, "2024-08-29", epoch_timezone="UTC"
                )
            path.write_bytes(make_gzip([make_row()]))
            with self.assertRaises(ValueError):
                parse_nse_fo_contract_master(
                    path,
                    "2024-08-29",
                    epoch_timezone="UTC",
                    expected_sha256="0" * 64,
                )

    def test_pinned_downloader_verifies_bytes_url_and_user_agent(self):
        payload = make_gzip([make_row()])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "contract.csv.gz"
            with patch(
                "bot2.tradebot.nse_fo_contract.urllib.request.urlopen",
                return_value=io.BytesIO(payload),
            ) as urlopen:
                result = download_nse_fo_contract_master(
                    "2024-08-29", target, expected_sha256=digest
                )
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), payload)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            self.assertIn("NSE_FO_contract_29082024.csv.gz", request.full_url)
            with self.assertRaises(ValueError):
                download_nse_fo_contract_master(
                    "2024-08-29", target, expected_sha256="0" * 64
                )
            with self.assertRaises(ValueError):
                download_nse_fo_contract_master("bad", target, expected_sha256=digest)


if __name__ == "__main__":
    unittest.main()

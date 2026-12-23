import csv
import hashlib
import io
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.nse_udiff_bhavcopy import (
    build_contract_lot_size_master,
    download_nse_udiff_fno,
    parse_nse_udiff_fno_contracts,
)


FIELDS = [
    "TradDt", "BizDt", "Sgmt", "Src", "FinInstrmTp", "FinInstrmId", "ISIN",
    "TckrSymb", "SctySrs", "XpryDt", "FininstrmActlXpryDt", "StrkPric",
    "OptnTp", "FinInstrmNm", "OpnPric", "HghPric", "LwPric", "ClsPric",
    "LastPric", "PrvsClsgPric", "UndrlygPric", "SttlmPric", "OpnIntrst",
    "ChngInOpnIntrst", "TtlTradgVol", "TtlTrfVal", "TtlNbOfTxsExctd", "SsnId",
    "NewBrdLotQty", "Rmks", "Rsvd1", "Rsvd2", "Rsvd3", "Rsvd4",
]
MEMBER = "BhavCopy_NSE_FO_0_0_0_20240829_F_0000.csv"


def make_row(**changes):
    row = {field: "" for field in FIELDS}
    row.update(
        {
            "TradDt": "2024-08-29",
            "BizDt": "2024-08-29",
            "Sgmt": "FO",
            "Src": "NSE",
            "FinInstrmTp": "IDO",
            "FinInstrmId": "1",
            "TckrSymb": "NIFTY",
            "XpryDt": "2024-09-26",
            "StrkPric": "22000.00",
            "OptnTp": "CE",
            "FinInstrmNm": "NIFTY24SEP22000CE",
            "NewBrdLotQty": "25",
            "TtlTradgVol": "10",
            "LastPric": "100.00",
        }
    )
    row.update(changes)
    return row


def make_zip(rows, member=MEMBER):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    payload = text.getvalue().encode()
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(member, payload)
    return buffer.getvalue()


class NseUdiffBhavcopyTests(unittest.TestCase):
    def test_parser_builds_exact_daily_contract_master(self):
        future = make_row(
            FinInstrmTp="STF",
            TckrSymb="RELIANCE",
            StrkPric="0.00",
            OptnTp="",
            FinInstrmNm="RELIANCE24SEP FUT",
            NewBrdLotQty="250",
        )
        payload = make_zip([make_row(), future])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "udiff.zip"
            path.write_bytes(payload)
            rows = parse_nse_udiff_fno_contracts(path, expected_sha256=digest)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["instrument"], "OPTIDX")
            self.assertEqual(rows[0]["lot_size"], 25)
            self.assertEqual(rows[0]["effective_from"], "2024-08-29")
            self.assertEqual(rows[0]["effective_to"], "2024-08-29")
            self.assertEqual(rows[1]["instrument"], "FUTSTK")
            self.assertEqual(rows[1]["option_type"], "FF")
            self.assertEqual(rows[1]["lot_size"], 250)
            master = build_contract_lot_size_master(path, expected_sha256=digest)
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
            self.assertIn("BhavCopy_NSE_FO_0_0_0_20240829", details["lot_size_source"])

    def test_invalid_lot_duplicate_and_wrong_date_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "udiff.zip"
            for bad_lot in ("0", "2.5", ""):
                path.write_bytes(make_zip([make_row(NewBrdLotQty=bad_lot)]))
                with self.assertRaises(ValueError):
                    parse_nse_udiff_fno_contracts(path)
            path.write_bytes(make_zip([make_row(), make_row()]))
            with self.assertRaises(ValueError):
                parse_nse_udiff_fno_contracts(path)
            path.write_bytes(make_zip([make_row()]))
            with self.assertRaises(ValueError):
                parse_nse_udiff_fno_contracts(path, "2024-08-30")
            path.write_bytes(make_zip([make_row()], member="wrong.csv"))
            with self.assertRaises(ValueError):
                parse_nse_udiff_fno_contracts(path)
            path.write_bytes(b"not a zip")
            with self.assertRaises(ValueError):
                parse_nse_udiff_fno_contracts(path)

    def test_pinned_downloader_verifies_bytes_url_and_user_agent(self):
        payload = make_zip([make_row()])
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "udiff.zip"
            with patch(
                "bot2.tradebot.nse_udiff_bhavcopy.urllib.request.urlopen",
                return_value=io.BytesIO(payload),
            ) as urlopen:
                result = download_nse_udiff_fno(
                    "2024-08-29", target, expected_sha256=digest
                )
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), payload)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            self.assertIn("20240829_F_0000.csv.zip", request.full_url)
            with self.assertRaises(ValueError):
                download_nse_udiff_fno(
                    "2024-08-29", target, expected_sha256="0" * 64
                )
            with self.assertRaises(ValueError):
                download_nse_udiff_fno("bad", target, expected_sha256=digest)


if __name__ == "__main__":
    unittest.main()

import hashlib
import io
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

from bot2.tradebot.microstructure_adapters import order_flow_from_nse_fao_trades
from bot2.tradebot.nse_lot_size import (
    NseFoMktLotsMaster,
    download_nse_fo_mktlots,
    parse_nse_fo_mktlots,
)


SYNTHETIC_CSV = """UNDERLYING,SYMBOL,JAN-24,FEB-24
NIFTY 50,NIFTY,50,50
BANKNIFTY,BANKNIFTY,15,15
Derivatives on Individual Securities,Symbol,JAN-24,FEB-24
TEST LTD,TEST,10,0
OTHER LTD,OTHER,20,
"""
AS_OF = datetime(2024, 1, 5, 10, 0, tzinfo=timezone.utc)
EPOCH = datetime(1980, 1, 1, tzinfo=timezone.utc)
JIFFIES = str(int((AS_OF - EPOCH).total_seconds() * 65536))


def contract(symbol="NIFTY", instrument="OPTIDX", expiry="25JAN2024"):
    return {
        "symbol": symbol,
        "instrument": instrument,
        "expiry": expiry,
        "strike": 0 if instrument.startswith("FUT") else 101.5,
        "option_type": "FF" if instrument.startswith("FUT") else "CE",
    }


def trade():
    return {
        "Trade Time (Jiffies)": JIFFIES,
        "Trade Price": "0000012345",
        "Strike Price": "00010150",
        "Trade Quantity": "00000002",
        "Symbol": "NIFTY",
        "Instrument": "OPTIDX",
        "Expiry Date": "25JAN2024",
        "Option Type": "CE",
        "Trade Number": "123",
    }


class NseLotSizeTests(unittest.TestCase):
    def setUp(self):
        self.master = NseFoMktLotsMaster.from_csv(
            SYNTHETIC_CSV,
            effective_from="2024-01-01",
            effective_to="2024-12-31",
            source="synthetic-official-format",
        )

    def test_official_csv_sections_expiry_months_and_zero_handling(self):
        rows = parse_nse_fo_mktlots(
            "\ufeff" + SYNTHETIC_CSV,
            effective_from="2024-01-01",
            source="synthetic-official-format",
        )
        self.assertEqual(len(rows), 6)
        self.assertEqual(
            self.master.details(contract(), date(2024, 1, 15))["lot_size"], 50
        )
        self.assertEqual(
            self.master.details(contract(instrument="FUTIDX"), date(2024, 2, 15))[
                "lot_size"
            ],
            50,
        )
        self.assertEqual(
            self.master.details(contract(symbol="TEST", instrument="OPTSTK"), date(2024, 1, 15))[
                "lot_size"
            ],
            10,
        )
        with self.assertRaises(ValueError):
            self.master.details(
                contract(symbol="TEST", instrument="OPTSTK", expiry="23FEB2024"),
                date(2024, 2, 15),
            )
        with self.assertRaises(ValueError):
            self.master.details(contract(expiry="25MAR2024"), date(2024, 3, 15))

    def test_adapter_uses_nse_market_lot_master(self):
        adapted = order_flow_from_nse_fao_trades(
            [trade()],
            timezone.utc,
            "lots",
            contract_master=self.master,
            trade_date=date(2024, 1, 15),
        )[0]
        self.assertEqual(adapted["quantity"], 100)
        self.assertEqual(adapted["quantity_unit"], "shares")
        self.assertEqual(adapted["lot_size"], 50)
        self.assertEqual(adapted["lot_size_source"], "synthetic-official-format")
        self.assertNotIn("aggressor_side", adapted)

    def test_invalid_or_ambiguous_input_fails_closed(self):
        with self.assertRaises(ValueError):
            parse_nse_fo_mktlots(
                SYNTHETIC_CSV,
                effective_from=None,
                source="synthetic-official-format",
            )
        with self.assertRaises(ValueError):
            parse_nse_fo_mktlots(
                SYNTHETIC_CSV.replace("NIFTY,50,50", "NIFTY,abc,50"),
                effective_from="2024-01-01",
                source="synthetic-official-format",
            )
        duplicate = SYNTHETIC_CSV + "TEST LTD,TEST,75,0\n"
        with self.assertRaises(ValueError):
            parse_nse_fo_mktlots(
                duplicate,
                effective_from="2024-01-01",
                source="synthetic-official-format",
            )
        with self.assertRaises(ValueError):
            self.master.details(contract(), AS_OF)

    def test_pinned_downloader_verifies_bytes_and_user_agent(self):
        payload = SYNTHETIC_CSV.encode()
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "lots.csv"
            with patch(
                "bot2.tradebot.nse_lot_size.urllib.request.urlopen",
                return_value=io.BytesIO(payload),
            ) as urlopen:
                result = download_nse_fo_mktlots(
                    "31102023", target, expected_sha256=digest
                )
            self.assertEqual(result, target)
            self.assertEqual(target.read_bytes(), payload)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("User-agent"), "Mozilla/5.0")
            with self.assertRaises(ValueError):
                download_nse_fo_mktlots(
                    "31102023", target, expected_sha256="0" * 64
                )


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import logging
import os
import time
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import requests

from tradebot.broker.base import Broker, OrderResult, Quote
from tradebot.indicators import filter_closed_bars
from tradebot.strategy import Direction, Position

log = logging.getLogger("tradebot")


class AlpacaBroker(Broker):
    BASE = {
        "paper": "https://paper-api.alpaca.markets/v2",
        "live": "https://api.alpaca.markets/v2",
    }
    DATA = {
        "paper": "https://data.alpaca.markets/v2",
        "live": "https://data.alpaca.markets/v2",
    }

    def __init__(self, mode: str = "paper", underlying: str = "SPY"):
        self.mode = mode
        self.underlying = underlying
        self.key_id = os.environ.get("ALPACA_KEY_ID", "")
        self.secret_key = os.environ.get("ALPACA_SECRET_KEY", "")
        if not self.key_id or not self.secret_key:
            raise RuntimeError(
                "Alpaca credentials missing. Set ALPACA_KEY_ID and ALPACA_SECRET_KEY environment variables."
            )
        self.session = requests.Session()
        self.session.headers.update(
            {"APCA-API-KEY-ID": self.key_id, "APCA-API-SECRET-KEY": self.secret_key}
        )

    def is_market_open(self) -> bool:
        resp = self.session.get(f"{self.BASE[self.mode]}/clock", timeout=10)
        resp.raise_for_status()
        return bool(resp.json().get("is_open", False))

    @staticmethod
    def _keep_closed(bars: List, timeframe_minutes: int = 3) -> List:
        return filter_closed_bars(bars, datetime.now(timezone.utc), timeframe_minutes)

    def get_bars(self, symbol: str, timeframe: str = "3Min", limit: int = 100) -> List:
        tf_map = {"3Min": "3Min", "3min": "3Min", "1Min": "1Min", "5Min": "5Min"}
        tf = tf_map.get(timeframe, timeframe)
        resp = self.session.get(
            f"{self.DATA[self.mode]}/stocks/{symbol}/bars",
            params={"timeframe": tf, "limit": limit, "feed": "iex"},
            timeout=10,
        )
        resp.raise_for_status()
        bars = []
        for b in (resp.json().get("bars") or []):
            bars.append(
                type(
                    "Bar",
                    (),
                    {
                        "timestamp": datetime.fromisoformat(b["t"].replace("Z", "+00:00")),
                        "open": b["o"],
                        "high": b["h"],
                        "low": b["l"],
                        "close": b["c"],
                        "volume": b["v"],
                        "ohlc4": (b["o"] + b["h"] + b["l"] + b["c"]) / 4.0,
                    },
                )()
            )
        return self._keep_closed(bars)

    def get_option_premium(self, contract: str) -> Quote:
        resp = self.session.get(
            f"{self.DATA[self.mode]}/options/snapshots/{self.underlying}",
            params={"feed": "indicative"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json().get("snapshots", {}).get(contract)
        if not data:
            return Quote(premium=0.0)
        quote = data.get("latestQuote", {})
        bid, ask = quote.get("bp", 0.0), quote.get("ap", 0.0)
        if bid > 0 and ask > 0:
            return Quote(premium=(bid + ask) / 2.0)
        trade = data.get("latestTrade", {})
        return Quote(premium=float(trade.get("p", 0.0)))

    def pick_contract(self, symbol: str, direction: Direction) -> str:
        raise NotImplementedError(
            "Contract selection requires expiry preference. Use pick_atm_contract(expiry='YYYY-MM-DD')."
        )

    def pick_atm_contract(self, expiry: str, direction: Direction) -> str:
        spot = self._spot_price()
        cp = "C" if direction == Direction.CALL else "P"
        resp = self.session.get(
            f"{self.DATA[self.mode]}/options/contracts",
            params={
                "underlying_symbols": self.underlying,
                "type": "call" if direction == Direction.CALL else "put",
                "expiration_date": expiry,
                "status": "active",
                "limit": 500,
            },
            timeout=10,
        )
        resp.raise_for_status()
        contracts = resp.json().get("option_contracts", [])
        near = [
            c
            for c in contracts
            if abs(float(c["strike_price"]) - spot) <= spot * 0.02
        ]
        pool = near or contracts
        best = min(pool, key=lambda c: abs(float(c["strike_price"]) - spot), default=None)
        if best is None:
            raise RuntimeError(f"No {cp} contracts found for {self.underlying} expiring {expiry}")
        return best["symbol"]

    def _spot_price(self) -> float:
        bars = self.get_bars(self.underlying, "3Min", 1)
        if not bars:
            raise RuntimeError(f"No bars available for {self.underlying}")
        return bars[-1].close

    def _submit_option_order(self, contract: str, qty: int, side: str) -> str:
        resp = self.session.post(
            f"{self.BASE[self.mode]}/orders",
            json={
                "symbol": contract,
                "qty": str(qty),
                "side": side,
                "type": "market",
                "time_in_force": "day",
                "asset_class": "us_option",
                "client_order_id": f"tradebot-{int(time.time() * 1000)}",
            },
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()["id"]

    TERMINAL_FAILURE_STATES = frozenset({"canceled", "cancelled", "rejected", "expired"})

    def _wait_fill_price(self, order_id: str, contract: str, timeout_s: float = 6.0) -> Optional[float]:
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            resp = self.session.get(f"{self.BASE[self.mode]}/orders/{order_id}", timeout=10)
            resp.raise_for_status()
            order = resp.json()
            status = str(order.get("status", "")).lower()
            if status in self.TERMINAL_FAILURE_STATES:
                log.error("order %s for %s ended in status=%s, treating as not filled", order_id, contract, status)
                return None
            if status == "filled" and order.get("filled_avg_price"):
                return float(order["filled_avg_price"])
            time.sleep(0.5)
        log.error("order %s for %s not filled within %.1fs, treating as not filled", order_id, contract, timeout_s)
        return None

    def buy_option(self, contract: str, qty: int, premium: float, direction=None) -> OrderResult:
        order_id = self._submit_option_order(contract, qty, "buy")
        fill_price = self._wait_fill_price(order_id, contract)
        if fill_price is None:
            return OrderResult(filled=False, qty=qty, premium=0.0, contract=contract)
        return OrderResult(filled=True, qty=qty, premium=fill_price, contract=contract)

    def sell_option(self, contract: str, qty: int) -> OrderResult:
        order_id = self._submit_option_order(contract, qty, "sell")
        fill_price = self._wait_fill_price(order_id, contract)
        if fill_price is None:
            return OrderResult(filled=False, qty=qty, premium=0.0, contract=contract)
        return OrderResult(filled=True, qty=qty, premium=fill_price, contract=contract)

    def open_position(self, expected_contract: Optional[str] = None) -> Optional[Position]:
        if not expected_contract:
            return None
        resp = self.session.get(f"{self.BASE[self.mode]}/positions", timeout=10)
        resp.raise_for_status()
        for p in resp.json():
            if p.get("symbol") != expected_contract:
                continue
            side = p["symbol"].rsplit("-", 1)[-1]
            direction = Direction.CALL if side.startswith("C") else Direction.PUT
            return Position(
                direction=direction,
                entry_time=datetime.now(timezone.utc),
                entry_premium=float(p.get("avg_entry_price", 0.0)),
                qty=int(float(p.get("qty", 0))),
                contract=p["symbol"],
            )
        return None

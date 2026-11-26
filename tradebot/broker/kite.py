from __future__ import annotations

from typing import List, Optional

from tradebot.broker.base import Broker, OrderResult, Quote
from tradebot.strategy import Direction, Position


class KiteBroker(Broker):
    def __init__(self, underlying: str = "NIFTY"):
        self.underlying = underlying
        self.api_key = None
        self.access_token = None

    def connect(self, api_key: str, access_token: str) -> None:
        try:
            from kiteconnect import KiteConnect
        except ImportError as exc:
            raise RuntimeError(
                "Install kiteconnect: pip install kiteconnect  (requires Kite Connect app subscription on Zerodha developer portal)"
            ) from exc
        self.api_key = api_key
        self.access_token = access_token
        self.kite = KiteConnect(api_key=api_key)
        self.kite.set_access_token(access_token)

    def is_market_open(self) -> bool:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def get_bars(self, symbol: str, timeframe: str, limit: int) -> List:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def get_option_premium(self, contract: str) -> Quote:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def pick_contract(self, symbol: str, direction: Direction) -> str:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def buy_option(self, contract: str, qty: int, premium: float, direction=None) -> OrderResult:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def sell_option(self, contract: str, qty: int) -> OrderResult:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

    def open_position(self, expected_contract: Optional[str] = None) -> Optional[Position]:
        raise NotImplementedError("Connect Zerodha credentials first: bot.connect(api_key, access_token)")

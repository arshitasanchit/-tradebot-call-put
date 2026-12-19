from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional

from tradebot.indicators import Bar
from tradebot.strategy import Direction, Position


@dataclass
class Quote:
    premium: float


@dataclass
class OrderResult:
    filled: bool
    qty: int
    premium: float
    contract: str


class Broker(ABC):
    @abstractmethod
    def is_market_open(self) -> bool:
        ...

    @abstractmethod
    def get_bars(self, symbol: str, timeframe: str, limit: int) -> List[Bar]:
        ...

    @abstractmethod
    def get_option_premium(self, contract: str) -> Quote:
        ...

    @abstractmethod
    def pick_contract(self, symbol: str, direction: Direction) -> str:
        ...

    @abstractmethod
    def buy_option(self, contract: str, qty: int, premium: float, direction=None) -> OrderResult:
        ...

    @abstractmethod
    def sell_option(self, contract: str, qty: int) -> OrderResult:
        ...

    @abstractmethod
    def open_position(self, expected_contract: Optional[str] = None) -> Optional[Position]:
        ...

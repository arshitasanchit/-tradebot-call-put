from __future__ import annotations

import logging
from typing import Dict, List, Optional

from tradebot.broker.base import Broker, OrderResult, Quote
from tradebot.indicators import Bar
from tradebot.strategy import Direction, Position

log = logging.getLogger("tradebot")


class DualBroker(Broker):
    def __init__(self, primary: Broker, mirrors: Optional[List[Broker]] = None):
        self.primary = primary
        self.mirrors = list(mirrors or [])
        self.symbol = "SPY"
        self._mirror_contracts: Dict[str, Dict[int, str]] = {}

    def is_market_open(self) -> bool:
        return self.primary.is_market_open()

    def get_bars(self, symbol: str, timeframe: str, limit: int) -> List[Bar]:
        bars = self.primary.get_bars(symbol, timeframe, limit)
        for mirror in self.mirrors:
            if hasattr(mirror, "feed_bars"):
                mirror.feed_bars(bars)
        self.symbol = symbol
        return bars

    def get_option_premium(self, contract: str) -> Quote:
        return self.primary.get_option_premium(contract)

    def pick_contract(self, symbol: str, direction: Direction) -> str:
        return self.primary.pick_contract(symbol, direction)

    def pick_atm_contract(self, expiry: str, direction: Direction) -> str:
        picker = getattr(self.primary, "pick_atm_contract", None)
        if picker is None:
            raise NotImplementedError(
                f"{type(self.primary).__name__} does not support ATM contract selection"
            )
        return picker(expiry, direction)

    def buy_option(self, contract: str, qty: int, premium: float, direction: Optional[Direction] = None) -> OrderResult:
        primary_result = self.primary.buy_option(contract, qty, premium)
        direction = direction or Direction.CALL
        mirror_map: Dict[int, str] = {}
        if not primary_result.filled:
            log.warning("primary buy failed for %s, skipping mirrors", contract)
            return primary_result
        for i, mirror in enumerate(self.mirrors):
            try:
                mirror_contract = mirror.pick_contract(self.symbol, direction)
                mirror_result = mirror.buy_option(mirror_contract, qty, premium)
                if mirror_result.filled:
                    mirror_map[i] = mirror_contract
                    log.info("MIRROR ENTRY %s on %s", mirror_contract, type(mirror).__name__)
            except NotImplementedError:
                continue
        if primary_result.filled:
            self._mirror_contracts[contract] = mirror_map
        return primary_result

    def sell_option(self, contract: str, qty: int) -> OrderResult:
        primary_result = self.primary.sell_option(contract, qty)
        mirror_map = self._mirror_contracts.pop(contract, {})
        for i, mirror in enumerate(self.mirrors):
            mirror_contract = mirror_map.get(i)
            if not mirror_contract:
                continue
            try:
                mirror_result = mirror.sell_option(mirror_contract, qty)
                if mirror_result.filled:
                    log.info("MIRROR EXIT %s on %s", mirror_contract, type(mirror).__name__)
            except NotImplementedError:
                continue
        return primary_result

    def open_position(self, expected_contract: Optional[str] = None) -> Optional[Position]:
        return self.primary.open_position(expected_contract=expected_contract)

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Dict, List, Optional

from tradebot.broker.base import Broker, OrderResult, Quote
from tradebot.strategy import Direction, Position


class PaperBroker(Broker):
    def __init__(
        self,
        starting_balance: float = 10000.0,
        leverage_proxy: float = 8.0,
        underlying: str = "SPY",
        contract_delta: float = 0.001,
        day_lev_scale: Optional[Dict[str, float]] = None,
    ):
        self.balance = starting_balance
        self.leverage_proxy = leverage_proxy
        self.day_lev_scale = day_lev_scale or None
        self.underlying = underlying
        self.contract_delta = contract_delta
        self.position: Optional[Position] = None
        self._bars: List = []
        self._contract_counter = 0

    def feed_bars(self, bars: List) -> None:
        self._bars = bars

    def is_market_open(self) -> bool:
        return True

    def _simulate_premium(self, direction: Direction, ref_price: float, price: float, base_premium: float) -> float:
        move = price / ref_price - 1.0 if ref_price > 0 else 0.0
        signed = move if direction == Direction.CALL else -move
        lev = self.leverage_proxy
        if self.day_lev_scale and self._bars:
            ts = self._bars[-1].timestamp
            scale = self.day_lev_scale.get(str(ts)[:10])
            if scale is not None:
                lev = lev * scale
        return max(0.01, base_premium * (1.0 + signed * lev))

    def get_bars(self, symbol: str, timeframe: str, limit: int) -> List:
        return self._bars[-limit:]

    def get_option_premium(self, contract: str) -> Quote:
        if not self._bars:
            return Quote(premium=1.0)
        if self.position and self.position.contract == contract:
            entry_bar = next((b for b in self._bars if b.timestamp == self.position.entry_time), self._bars[0])
            return Quote(
                premium=self._simulate_premium(
                    self.position.direction,
                    entry_bar.close,
                    self._bars[-1].close,
                    self.position.entry_premium,
                )
            )
        return Quote(premium=1.0)

    def _contract_for(self, direction: Direction) -> str:
        prefix = "C" if direction == Direction.CALL else "P"
        return f"PAPER-{self.underlying}-{prefix}-{self._contract_counter}"

    def pick_contract(self, symbol: str, direction: Direction) -> str:
        self._contract_counter += 1
        return self._contract_for(direction)

    def buy_option(self, contract: str, qty: int, premium: float, direction=None) -> OrderResult:
        cost = premium * 100 * qty
        if cost > self.balance:
            return OrderResult(filled=False, qty=0, premium=premium, contract=contract)
        self.balance -= cost
        self.position = Position(
            direction=Direction.CALL if "-C-" in contract else Direction.PUT,
            entry_time=self._bars[-1].timestamp if self._bars else datetime.now(timezone.utc),
            entry_premium=premium,
            qty=qty,
            contract=contract,
        )
        return OrderResult(filled=True, qty=qty, premium=premium, contract=contract)

    def sell_option(self, contract: str, qty: int, partial: bool = False) -> OrderResult:
        if not self.position or self.position.contract != contract:
            return OrderResult(filled=False, qty=0, premium=0.0, contract=contract)
        if partial and qty >= self.position.qty:
            partial = False  # poori qty = full close
        quote = self.get_option_premium(contract)
        proceeds = quote.premium * 100 * qty
        self.balance += proceeds
        if partial:
            self.position.qty -= qty
        else:
            self.position = None
        return OrderResult(filled=True, qty=qty, premium=quote.premium, contract=contract)

    def open_position(self, expected_contract: Optional[str] = None) -> Optional[Position]:
        if expected_contract and self.position and self.position.contract != expected_contract:
            return None
        return self.position

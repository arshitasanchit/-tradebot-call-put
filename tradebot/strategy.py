from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional

from tradebot.indicators import Bar, detect_cross, ema, session_vwap


class Direction(str, Enum):
    CALL = "call"
    PUT = "put"


@dataclass
class Position:
    direction: Direction
    entry_time: object
    entry_premium: float
    qty: int
    contract: Optional[str] = None
    # BOOK scale-out (Trading in the Zone p135-136)
    scaled_out: bool = False
    stop_premium: float = 0.0  # 0 = koi breakeven-stop nahi


@dataclass
class StrategyConfig:
    ema_length: int = 9
    stop_loss_pct: float = 27.0
    exit_on_ema_breach: bool = True


class Strategy:
    def __init__(self, config: StrategyConfig):
        self.config = config

    def ema_series(self, bars: List[Bar]) -> List[Optional[float]]:
        closes = [b.close for b in bars]
        return ema(closes, self.config.ema_length)

    def vwap_series(self, bars: List[Bar]) -> List[Optional[float]]:
        return session_vwap(bars)

    def entry_signal(self, bars: List[Bar]) -> Optional[Direction]:
        if len(bars) < self.config.ema_length + 1:
            return None
        cross = detect_cross(self.ema_series(bars), self.vwap_series(bars))
        if cross == "cross_up":
            return Direction.CALL
        if cross == "cross_down":
            return Direction.PUT
        return None

    def ema_breach_only(self, position: Position, bars: List[Bar]) -> Optional[str]:
        ema_val = self.ema_series(bars)[-1] if bars else None
        if ema_val is None:
            return None
        close = bars[-1].close
        if position.direction == Direction.CALL and close < ema_val:
            return "ema_breach"
        if position.direction == Direction.PUT and close > ema_val:
            return "ema_breach"
        return None

    def should_exit(self, position: Position, bars: List[Bar], current_premium: float) -> Optional[str]:
        if current_premium <= position.entry_premium * (1 - self.config.stop_loss_pct / 100.0):
            return "stop_loss"
        if self.config.exit_on_ema_breach and bars:
            ema_val = self.ema_series(bars)[-1]
            if ema_val is not None:
                close = bars[-1].close
                if position.direction == Direction.CALL and close < ema_val:
                    return "ema_breach"
                if position.direction == Direction.PUT and close > ema_val:
                    return "ema_breach"
        return None

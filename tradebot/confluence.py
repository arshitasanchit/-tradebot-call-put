from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from tradebot.indicators import detect_cross
from tradebot.strategy import Direction, Strategy, StrategyConfig


@dataclass
class ConfluenceConfig(StrategyConfig):
    max_confirmation_bars: int = 3


class ConfluenceStrategy(Strategy):
    def __init__(self, config: ConfluenceConfig):
        super().__init__(config)
        self.pending: Optional[Direction] = None
        self._cross_index: Optional[int] = None
        self._rescanned = False

    def _recompute_pending(self, bars) -> None:
        ema_series = self.ema_series(bars)
        vwap_series = self.vwap_series(bars)
        last_cross = None
        last_index = None
        for n in range(self.config.ema_length + 1, len(bars) + 1):
            cross = detect_cross(ema_series[:n], vwap_series[:n])
            if cross:
                last_cross = cross
                last_index = n - 1
        if last_cross == "cross_up":
            self.pending = Direction.CALL
            self._cross_index = last_index
        elif last_cross == "cross_down":
            self.pending = Direction.PUT
            self._cross_index = last_index
        self._rescanned = True

    def entry_signal(self, bars) -> Optional[Direction]:
        min_bars = self.config.ema_length + 1
        if len(bars) < min_bars:
            return None
        if not self._rescanned:
            self._recompute_pending(bars)
        ema_series = self.ema_series(bars)
        vwap_series = self.vwap_series(bars)
        cross = detect_cross(ema_series, vwap_series)
        if cross == "cross_up":
            self.pending = Direction.CALL
            self._cross_index = len(bars) - 1
        elif cross == "cross_down":
            self.pending = Direction.PUT
            self._cross_index = len(bars) - 1

        if self.pending is None:
            return None
        bars_since_cross = (len(bars) - 1) - self._cross_index
        if bars_since_cross > self.config.max_confirmation_bars:
            self.pending = None
            return None
        ema_val = ema_series[-1]
        if ema_val is None:
            return None
        close = bars[-1].close
        direction = self.pending
        confirmed = (
            direction == Direction.CALL and close > ema_val
        ) or (
            direction == Direction.PUT and close < ema_val
        )
        if confirmed:
            self.pending = None
            return direction
        return None

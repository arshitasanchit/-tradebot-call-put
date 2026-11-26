from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.strategy import Position


@dataclass
class SmartExitConfig(ConfluenceConfig):
    tp_pct: float = 10.0
    trail_arm_pct: float = 0.0
    trail_give_pct: float = 0.0
    time_stop_bars: int = 12
    time_stop_min_gain_pct: float = 2.0


class SmartExitStrategy(ConfluenceStrategy):
    def __init__(self, config: SmartExitConfig):
        super().__init__(config)
        self._exit_state: Dict[str, Dict] = {}

    def should_exit(self, position: Position, bars: List, current_premium: float) -> Optional[str]:
        st = self._exit_state.setdefault(position.contract, {"peak": position.entry_premium, "bars": 0})
        st["bars"] += 1
        st["peak"] = max(st["peak"], current_premium)

        if current_premium <= position.entry_premium * (1 - self.config.stop_loss_pct / 100.0):
            return "stop_loss"
        if self.config.tp_pct and current_premium >= position.entry_premium * (1 + self.config.tp_pct / 100.0):
            return "take_profit"
        if self.config.trail_arm_pct and st["peak"] >= position.entry_premium * (1 + self.config.trail_arm_pct / 100.0):
            if current_premium <= st["peak"] * (1 - self.config.trail_give_pct / 100.0):
                return "trail_exit"
        if (
            self.config.time_stop_bars
            and st["bars"] >= self.config.time_stop_bars
            and current_premium < position.entry_premium * (1 + self.config.time_stop_min_gain_pct / 100.0)
        ):
            return "time_stop"
        return super().should_exit(position, bars, current_premium)

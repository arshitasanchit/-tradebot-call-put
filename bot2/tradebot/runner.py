from __future__ import annotations

import json
import logging
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from tradebot.broker.base import Broker
from tradebot.risk import RiskManager, RiskState
from tradebot.strategy import Direction, Position, Strategy, StrategyConfig

log = logging.getLogger("tradebot")


class Runner:
    def __init__(
        self,
        broker: Broker,
        strategy: Strategy,
        risk: RiskManager,
        symbol: str,
        expiry: str,
        poll_seconds: int = 20,
        state_path: Optional[str] = None,
        breadth_symbols: tuple = (),
        entry_filter: Optional[Callable] = None,
    ):
        self.broker = broker
        self.strategy = strategy
        self.risk = risk
        self.symbol = symbol
        self.expiry_raw = expiry
        self.expiry = self._resolve_expiry(expiry)
        self.poll_seconds = poll_seconds
        self.state_path = Path(state_path) if state_path else None
        self.breadth_symbols = tuple(breadth_symbols)
        self.entry_filter = entry_filter
        self.bars = []
        self.stopped = False
        self._position = None
        self.current_day = None
        self._market_type_regime = None  # BOOK3 EDIT-4 regime cache
        self._restore_state()

    def _restore_state(self) -> None:
        if not self.state_path or not self.state_path.exists():
            return
        try:
            data = json.loads(self.state_path.read_text())
            if data.get("position"):
                p = data["position"]
                self._position = Position(
                    direction=Direction(p["direction"]),
                    entry_time=datetime.fromisoformat(p["entry_time"]),
                    entry_premium=p["entry_premium"],
                    qty=p["qty"],
                    contract=p["contract"],
                )
            if data.get("risk_state"):
                self.risk.state = RiskState(**data["risk_state"])
            self.current_day = data.get("current_day")
            log.info("restored state from %s", self.state_path)
        except Exception:
            log.exception("failed to restore state, starting clean")

    def persist_state(self) -> None:
        if not self.state_path:
            return
        data = {
            "position": None,
            "risk_state": {
                "daily_pnl": self.risk.state.daily_pnl,
                "trades_today": self.risk.state.trades_today,
                "halted_reason": self.risk.state.halted_reason,
            },
            "current_day": self.current_day,
        }
        if self._position:
            data["position"] = {
                "direction": self._position.direction.value,
                "entry_time": self._position.entry_time.isoformat(),
                "entry_premium": self._position.entry_premium,
                "qty": self._position.qty,
                "contract": self._position.contract,
            }
        try:
            fd, tmp_name = tempfile.mkstemp(
                dir=str(self.state_path.parent), prefix=self.state_path.name, suffix=".tmp"
            )
            try:
                with os.fdopen(fd, "w") as fh:
                    fh.write(json.dumps(data))
                os.replace(tmp_name, self.state_path)
            except Exception:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                raise
        except Exception:
            log.exception("failed to persist state")

    def _sync_position(self) -> None:
        pos = self.broker.open_position()
        if pos and self._position is None:
            self._position = pos
        elif pos is None and self._position is not None and not hasattr(self.broker, "position"):
            self._position = None

    def _resolve_expiry(self, expiry: str) -> str:
        if expiry != "auto":
            return expiry
        try:
            from zoneinfo import ZoneInfo
            now_et = datetime.now(ZoneInfo("America/New_York"))
        except Exception:
            from datetime import timedelta as _td
            now_et = datetime.now(timezone(-_td(hours=5)))
        return now_et.strftime("%Y-%m-%d")

    def _roll_day(self) -> None:
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if self.current_day != today:
            log.info("new day %s, resetting daily risk", today)
            self.risk.reset_day()
            self.current_day = today
            if self.expiry_raw == "auto":
                resolved = self._resolve_expiry("auto")
                if resolved != self.expiry:
                    log.info("0DTE expiry rolled to %s", resolved)
                    self.expiry = resolved
            # BOOK3 EDIT-4: aaj ka Tharp market-type regime (precomputed JSON)
            regime_path = getattr(self.strategy, "market_type_regime_path", None)
            if regime_path:
                try:
                    from tradebot.market_type import load_regime
                    if getattr(self, "_market_type_regime", None) is None:
                        self._market_type_regime = load_regime(regime_path)
                    if hasattr(self.strategy, "market_type_today"):
                        self.strategy.market_type_today = self._market_type_regime.get(today, "")
                except Exception as exc:  # regime data missing -> gate open (no data)
                    log.warning("market_type regime load failed: %s", exc)
            self.persist_state()

    def _pick_contract(self, direction) -> str:
        picker = getattr(self.broker, "pick_atm_contract", None)
        if picker is not None:
            try:
                return picker(self.expiry, direction)
            except NotImplementedError:
                log.info("ATM picker unavailable on %s, using pick_contract", type(self.broker).__name__)
        return self.broker.pick_contract(self.symbol, direction)

    def _breadth_fracs(self) -> tuple:
        if not self.breadth_symbols:
            return (None, None)
        pos = 0
        neg = 0
        total = 0
        for sym in self.breadth_symbols:
            try:
                bars = self.broker.get_bars(sym, "3Min", 4)
                if not bars or len(bars) < 2:
                    continue
                ret = bars[-1].close / bars[0].close - 1.0
                total += 1
                if ret > 0.0003:
                    pos += 1
                elif ret < -0.0003:
                    neg += 1
            except Exception:
                log.warning("breadth fetch failed for %s, skipping", sym)
        if total == 0:
            return (None, None)
        return (pos / total, neg / total)

    def step(self) -> Optional[str]:
        self._roll_day()
        new_bars = self.broker.get_bars(self.symbol, "3Min", 500)
        if not new_bars:
            return None
        if (
            self.bars
            and new_bars[-1].timestamp == self.bars[-1].timestamp
            and len(new_bars) == len(self.bars)
        ):
            return None
        self.bars = new_bars

        expected = self._position.contract if self._position else None
        self._position = self.broker.open_position(expected_contract=expected)
        position = self._position
        if position:
            quote = self.broker.get_option_premium(position.contract)
            if quote.premium > 0:
                reason = self.strategy.should_exit(position, self.bars, quote.premium)
            else:
                log.warning("premium unavailable for %s, checking EMA-breach only", position.contract)
                reason = self.strategy.ema_breach_only(position, self.bars)
            if reason:
                result = self.broker.sell_option(position.contract, position.qty)
                if result.filled:
                    pnl = (result.premium - position.entry_premium) * self.risk.config.option_multiplier * position.qty
                    self.risk.record_trade_close(pnl)
                    log.info(
                        "EXIT %s %s reason=%s qty=%d entry=%.2f exit=%.2f pnl=%.2f daily_pnl=%.2f",
                        position.contract,
                        position.direction.value,
                        reason,
                        position.qty,
                        position.entry_premium,
                        result.premium,
                        pnl,
                        self.risk.state.daily_pnl,
                    )
                    self._position = None
                    self.persist_state()
            return None

        if not self._position and self.breadth_symbols:
            pos_frac, neg_frac = self._breadth_fracs()
            self.strategy.breadth_pos_frac = pos_frac
            self.strategy.breadth_neg_frac = neg_frac

        direction = self.strategy.entry_signal(self.bars)
        if direction is None:
            return None
        if not self.risk.can_enter():
            log.info("SKIPPED entry halted=%s", self.risk.state.halted_reason)
            return None
        if self.entry_filter is not None and not self.entry_filter(direction, self.bars):
            log.info("SKIPPED entry microstructure_filter")
            return None

        contract = self._pick_contract(direction)
        quote = self.broker.get_option_premium(contract)
        qty = self.risk.position_size(quote.premium, balance=getattr(self.broker, "balance", None))
        if qty == 0 or quote.premium <= 0:
            log.info("SKIPPED entry premium=%.2f qty=%d", quote.premium, qty)
            return None

        result = self.broker.buy_option(contract, qty, quote.premium, direction=direction)
        if result.filled:
            self._position = self.broker.open_position(expected_contract=contract)
            self.persist_state()
            log.info(
                "ENTRY BUY %s contract=%s qty=%d premium=%.2f",
                direction.value.upper(),
                contract,
                qty,
                quote.premium,
            )
        return None

    def run_forever(self) -> None:
        log.info(
            "24/7 loop started broker=%s symbol=%s poll=%ds",
            type(self.broker).__name__,
            self.symbol,
            self.poll_seconds,
        )
        while not self.stopped:
            try:
                if self.broker.is_market_open():
                    self.step()
                else:
                    log.info("market closed, idle %ds", self.poll_seconds)
            except Exception:
                log.exception("runner error, continuing")
            time.sleep(self.poll_seconds)

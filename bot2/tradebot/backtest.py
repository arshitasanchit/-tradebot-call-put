from __future__ import annotations

import csv
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, List, Optional

from tradebot.broker.paper import PaperBroker
from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.indicators import Bar
from tradebot.risk import RiskConfig, RiskManager


@dataclass
class BacktestResult:
    bars: int = 0
    trades: int = 0
    wins: int = 0
    losses: int = 0
    win_rate: float = 0.0
    total_pnl: float = 0.0
    final_balance: float = 0.0
    max_drawdown: float = 0.0
    max_consecutive_losses: int = 0
    halted_reason: Optional[str] = None
    equity_curve: List[float] = field(default_factory=list)
    trade_pnls: List[float] = field(default_factory=list)


def load_bars_csv(path: str) -> List[Bar]:
    bars: List[Bar] = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            ts = datetime.fromisoformat(row["timestamp"])
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            bars.append(
                Bar(
                    timestamp=ts,
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=float(row.get("volume", 1000) or 1000),
                )
            )
    return bars


def fetch_alpaca_bars(symbol: str, days: int, timeframe: str = "3Min", key_id: str = None, secret_key: str = None) -> List[Bar]:
    import requests

    key_id = key_id or os.environ.get("ALPACA_KEY_ID")
    secret_key = secret_key or os.environ.get("ALPACA_SECRET_KEY")
    if not key_id or not secret_key:
        raise SystemExit("Alpaca keys missing: set ALPACA_KEY_ID / ALPACA_SECRET_KEY")
    headers = {"APCA-API-KEY-ID": key_id, "APCA-API-SECRET-KEY": secret_key}
    # free plan = SIP feed par RECENT data (~15min) query nahi kar sakte ->
    # end ko 1 din peeche + Z-format me bhejo (warna 403 'recent SIP data')
    end = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0,
                                             microsecond=0) - timedelta(days=1)
    start = end - timedelta(days=days)
    end_s, start_s = end.strftime("%Y-%m-%dT%H:%M:%SZ"), start.strftime("%Y-%m-%dT%H:%M:%SZ")
    bars: List[Bar] = []
    params = {
        "timeframe": timeframe,
        "start": start_s,
        "end": end_s,
        "limit": 10000,
    }
    url = f"https://data.alpaca.markets/v2/stocks/{symbol}/bars"
    while True:
        # transient 403/429/5xx par retry-backoff (Alpaca rate-limit/warm-up)
        r = None
        for attempt in range(5):
            r = requests.get(url, headers=headers, params=params, timeout=30)
            if r.status_code == 200:
                break
            time.sleep(10 * (attempt + 1))
        r.raise_for_status()
        data = r.json()
        for b in data.get("bars", []):
            bars.append(
                Bar(
                    timestamp=datetime.fromisoformat(b["t"].replace("Z", "+00:00")),
                    open=b["o"],
                    high=b["h"],
                    low=b["l"],
                    close=b["c"],
                    volume=b["v"],
                )
            )
        token = data.get("next_page_token")
        if token:
            params["page_token"] = token
        else:
            break
    return bars


def run_backtest(
    bars: List[Bar],
    strategy=None,
    risk_config: Optional[RiskConfig] = None,
    balance: float = 10000.0,
    leverage_proxy: float = 8.0,
    risk: Optional[RiskManager] = None,
    entry_filter: Optional[Callable] = None,
) -> BacktestResult:
    strategy = strategy or ConfluenceStrategy(ConfluenceConfig())
    broker = PaperBroker(starting_balance=balance, leverage_proxy=leverage_proxy, underlying="BT")
    risk = risk or RiskManager(risk_config or RiskConfig(capital=balance))

    window: List[Bar] = []
    equity: List[float] = [balance]
    trade_pnls: List[float] = []
    current_day = None
    pos_accum = 0.0  # BOOK scale-out: partial profits accumulator

    for bar in bars:
        day = bar.timestamp.date()
        if current_day != day:
            current_day = day
            risk.reset_day()
        window.append(bar)
        broker.feed_bars(window)

        pos = broker.open_position()
        if pos:
            quote = broker.get_option_premium(pos.contract)
            # BOOK (Trading in the Zone p135-136): scale-out thirds + risk-free stop
            sc = getattr(strategy, "config", None)
            so = float(getattr(sc, "scaleout_gain_pct", 0.0) or 0.0)
            if (so > 0 and not pos.scaled_out and pos.qty >= 3
                    and quote.premium >= pos.entry_premium * (1 + so)):
                part = max(1, pos.qty // 3)
                res_p = broker.sell_option(pos.contract, part, partial=True)
                if res_p.filled:
                    pos_accum += (res_p.premium - pos.entry_premium) * 100 * part
                    pos.scaled_out = True
                    pos.stop_premium = pos.entry_premium  # risk-free opportunity
                    equity.append(broker.balance)
            reason = None
            if pos.scaled_out and pos.stop_premium and quote.premium <= pos.stop_premium:
                reason = "scaleout_breakeven"
            if not reason:
                reason = strategy.should_exit(pos, window, quote.premium)
            if reason:
                res = broker.sell_option(pos.contract, pos.qty)
                if res.filled:
                    pnl = pos_accum + (res.premium - pos.entry_premium) * 100 * res.qty
                    risk.record_trade_close(pnl)
                    trade_pnls.append(pnl)
                    equity.append(broker.balance)
                    pos_accum = 0.0
        else:
            direction = strategy.entry_signal(window)
            if direction and risk.can_enter() and (entry_filter is None or entry_filter(direction, window)):
                contract = broker.pick_contract("BT", direction)
                quote = broker.get_option_premium(contract)
                qty = risk.position_size(quote.premium)
                if broker.buy_option(contract, qty, quote.premium).filled:
                    pos_accum = 0.0

    wins = [t for t in trade_pnls if t > 0]
    losses = [t for t in trade_pnls if t <= 0]
    peak = equity[0]
    max_dd = 0.0
    for v in equity:
        peak = max(peak, v)
        max_dd = max(max_dd, peak - v)
    consec = worst = 0
    for t in trade_pnls:
        consec = consec + 1 if t <= 0 else 0
        worst = max(worst, consec)

    return BacktestResult(
        bars=len(bars),
        trades=len(trade_pnls),
        wins=len(wins),
        losses=len(losses),
        win_rate=(len(wins) / len(trade_pnls) * 100.0) if trade_pnls else 0.0,
        total_pnl=broker.balance - balance,
        final_balance=broker.balance,
        max_drawdown=max_dd,
        max_consecutive_losses=worst,
        halted_reason=risk.state.halted_reason,
        equity_curve=equity,
        trade_pnls=trade_pnls,
    )


def format_report(r: BacktestResult, symbol: str = "") -> str:
    lines = [
        "=" * 46,
        f" BACKTEST REPORT {symbol}",
        "=" * 46,
        f" Bars analysed      : {r.bars}",
        f" Total trades       : {r.trades}",
        f" Wins / Losses      : {r.wins} / {r.losses}",
        f" Win rate           : {r.win_rate:.1f}%",
        f" Total PnL          : {r.total_pnl:+.2f}",
        f" Final balance      : {r.final_balance:.2f}",
        f" Max drawdown       : -{r.max_drawdown:.2f}",
        f" Max losing streak  : {r.max_consecutive_losses}",
        f" Halted             : {r.halted_reason or 'no'}",
        "=" * 46,
    ]
    return "\n".join(lines)

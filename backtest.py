import argparse

from tradebot.backtest import (
    fetch_alpaca_bars,
    format_report,
    load_bars_csv,
    run_backtest,
)
from tradebot.risk import RiskConfig


def main():
    p = argparse.ArgumentParser(description="Tradebot backtester (EMA9 x VWAP confluence)")
    p.add_argument("--csv", help="path to CSV with timestamp,open,high,low,close,volume")
    p.add_argument("--symbol", default="SPY")
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--balance", type=float, default=10000.0)
    p.add_argument("--risk", type=float, default=1.0, help="risk per trade, %% of capital")
    p.add_argument("--leverage", type=float, default=8.0, help="paper premium leverage proxy")
    args = p.parse_args()

    if args.csv:
        bars = load_bars_csv(args.csv)
        print(f"Loaded {len(bars)} bars from {args.csv}")
    else:
        bars = fetch_alpaca_bars(args.symbol, args.days)
        print(f"Fetched {len(bars)} bars for {args.symbol} last {args.days}d")
    if len(bars) < 30:
        print("Not enough bars to test (need at least 30).")
        return

    result = run_backtest(
        bars,
        risk_config=RiskConfig(capital=args.balance, risk_per_trade_pct=args.risk),
        balance=args.balance,
        leverage_proxy=args.leverage,
    )
    print(format_report(result, args.symbol or args.csv))


if __name__ == "__main__":
    main()

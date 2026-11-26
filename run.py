import argparse
import logging

import yaml

from tradebot.broker.alpaca import AlpacaBroker
from tradebot.broker.paper import PaperBroker
from tradebot.risk import RiskConfig, RiskManager
from tradebot.runner import Runner
from tradebot.strategy import Strategy, StrategyConfig


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.example.yaml")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    cfg = load_config(args.config)

    strategy = Strategy(
        StrategyConfig(
            ema_length=cfg["strategy"]["ema_length"],
            stop_loss_pct=cfg["strategy"]["stop_loss_pct"],
            exit_on_ema_breach=cfg["strategy"]["exit_on_ema_breach"],
        )
    )
    risk = RiskManager(
        RiskConfig(
            capital=cfg["risk"]["capital"],
            risk_per_trade_pct=cfg["risk"]["risk_per_trade_pct"],
            daily_loss_cap_pct=cfg["risk"]["daily_loss_cap_pct"],
            max_trades_per_day=cfg["risk"]["max_trades_per_day"],
            min_premium=cfg["risk"]["min_premium"],
        )
    )

    market = cfg["market"]
    broker_name = market["broker"]
    if broker_name == "paper":
        broker = PaperBroker(
            starting_balance=cfg["paper"]["starting_balance"],
            leverage_proxy=cfg["paper"]["leverage_proxy"],
            underlying=market["symbol"],
        )
    elif broker_name == "alpaca":
        broker = AlpacaBroker(mode=cfg["alpaca"]["mode"], underlying=market["symbol"])
    elif broker_name == "kite":
        from tradebot.broker.kite import KiteBroker

        broker = KiteBroker(underlying=market["symbol"])
    else:
        raise ValueError(f"unknown broker: {broker_name}")

    runner = Runner(
        broker=broker,
        strategy=strategy,
        risk=risk,
        symbol=market["symbol"],
        expiry=str(market["expiry"]),
        poll_seconds=market["poll_seconds"],
        state_path=cfg.get("market", {}).get("state_file", "state.json"),
    )
    logging.getLogger("tradebot").info("starting broker=%s symbol=%s", broker_name, market["symbol"])
    runner.run_forever()


if __name__ == "__main__":
    main()

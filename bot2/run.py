import argparse
import logging
import os

import yaml

from tradebot.broker.alpaca import AlpacaBroker
from tradebot.broker.dual import DualBroker
from tradebot.broker.paper import PaperBroker
from tradebot.risk import AdaptiveRiskManager, RiskConfig, RiskManager
from tradebot.runner import Runner
from tradebot.confluence import ConfluenceConfig, ConfluenceStrategy
from tradebot.smart_exit import SmartExitConfig, SmartExitStrategy
from tradebot.strategy import Strategy, StrategyConfig


def load_config(path):
    with open(path) as f:
        return yaml.safe_load(f)


def validate_live_mode(cfg):
    mode = cfg.get("alpaca", {}).get("mode", "paper")
    if mode == "live" and os.environ.get("TRADEBOT_CONFIRM_LIVE") != "yes":
        raise RuntimeError(
            "Real-money mode is set (alpaca.mode=live) but TRADEBOT_CONFIRM_LIVE is not 'yes'. "
            "Real options trading can lose all invested capital. To enable, start with: TRADEBOT_CONFIRM_LIVE=yes"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.example.yaml")
    parser.add_argument("--api-port", type=int, default=0, help="serve monitor API on this port")
    parser.add_argument("--api-host", default="127.0.0.1", help="monitor API bind host (keep loopback unless protected)")
    parser.add_argument("--api-token", default="", help="optional auth token for the monitor API")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    cfg = load_config(args.config)
    validate_live_mode(cfg)

    strat_cfg = cfg["strategy"]
    common = dict(
        ema_length=strat_cfg["ema_length"],
        stop_loss_pct=strat_cfg["stop_loss_pct"],
        exit_on_ema_breach=strat_cfg["exit_on_ema_breach"],
    )
    if strat_cfg.get("confluence_mode"):
        if strat_cfg.get("smart_exit"):
            strategy = SmartExitStrategy(
                SmartExitConfig(
                    **common,
                    max_confirmation_bars=strat_cfg.get("max_confirmation_bars", 3),
                    tp_pct=strat_cfg.get("smart_tp_pct", 9.0),
                    trail_arm_pct=strat_cfg.get("smart_trail_arm_pct", 0.0),
                    trail_give_pct=strat_cfg.get("smart_trail_give_pct", 0.0),
                    time_stop_bars=strat_cfg.get("smart_time_stop_bars", 18),
                    time_stop_min_gain_pct=strat_cfg.get("smart_time_stop_min_gain_pct", 2.0),
                    trend_adx_min=strat_cfg.get("trend_adx_min", 0.0),
                    trend_require_macd=strat_cfg.get("trend_require_macd", False),
                    skip_first_bar=strat_cfg.get("skip_first_bar", False),
                    rsi_block_hi=strat_cfg.get("rsi_block_hi", 75.0),
                    rsi_block_lo=strat_cfg.get("rsi_block_lo", 25.0),
                    event_days=tuple(strat_cfg.get("event_days", [])),
                    block_sweep_fades=strat_cfg.get("block_sweep_fades", False),
                    dead_zone_vap=strat_cfg.get("dead_zone_vap", 0.0),
                    high_vol_range_pct=strat_cfg.get("high_vol_range_pct", 0.0),
                    round_dist_atr=strat_cfg.get("round_dist_atr", 0.0),
                    min_truth_score=strat_cfg.get("min_truth_score", 0),
                    gamma_expiry_weekdays=tuple(strat_cfg.get("gamma_expiry_weekdays", [])),
                    tpo_single_lookback=strat_cfg.get("tpo_single_lookback", 78),
                    tpo_single_max_time=strat_cfg.get("tpo_single_max_time", 2),
                    tight_cross_sep=strat_cfg.get("tight_cross_sep", 0.0),
                    crowd_rush_th=strat_cfg.get("crowd_rush_th", 0.0),
                    gap_dn_boost_th=strat_cfg.get("gap_dn_boost_th", 0.0),
                    gas_box_th=strat_cfg.get("gas_box_th", 0.0),
                    ignite_vol_th=strat_cfg.get("ignite_vol_th", 0.0),
                    flash_th=strat_cfg.get("flash_th", 0.0),
                    bullseye_th=strat_cfg.get("bullseye_th", 0.0),
                    poc_th=strat_cfg.get("poc_th", 0.0),
                    liq_th=strat_cfg.get("liq_th", 0.0),
                    pd_deep=strat_cfg.get("pd_deep", False),
                    htf_sweep=strat_cfg.get("htf_sweep", False),
                    lvn_stack=strat_cfg.get("lvn_stack", False),
                    stretch_th=strat_cfg.get("stretch_th", 0.0),
                    fvg15=strat_cfg.get("fvg15", False),
                    h4_align=strat_cfg.get("h4_align", False),
                    session_block=tuple(tuple(w) for w in strat_cfg.get("session_block", [])),
                    stoch_rsi_block=strat_cfg.get("stoch_rsi_block", False),
                    doji_body_frac=strat_cfg.get("doji_body_frac", 0.0),
                    csd_lookback=int(strat_cfg.get("csd_lookback", 0)),
                    monop_th=strat_cfg.get("monop_th", 0.0),
                    min_flags=strat_cfg.get("min_flags", 0),
                    market_type_allow=tuple(strat_cfg.get("market_type_allow", [])),
                    market_type_align=bool(strat_cfg.get("market_type_align", False)),
                )
            )
            # BOOK3 EDIT-4: precomputed Tharp market-type regime JSON (optional)
            if strat_cfg.get("market_type_regime_json"):
                strategy.market_type_regime_path = strat_cfg["market_type_regime_json"]
            logging.getLogger("tradebot").info(
                "confluence + smart exit: TP +%.0f%%, stop -%.0f%%, time-stop %d bars",
                strat_cfg.get("smart_tp_pct", 9.0),
                strat_cfg.get("stop_loss_pct", 27.0),
                strat_cfg.get("smart_time_stop_bars", 18),
            )
        else:
            strategy = ConfluenceStrategy(
                ConfluenceConfig(
                    **common,
                    max_confirmation_bars=strat_cfg.get("max_confirmation_bars", 3),
                )
            )
            logging.getLogger("tradebot").info(
                "confluence mode: trade only when EMA9/VWAP cross and EMA-close confirmation agree within %d bars",
                strat_cfg.get("max_confirmation_bars", 3),
            )
    else:
        strategy = Strategy(StrategyConfig(**common))
    risk_cfg_obj = RiskConfig(
            capital=cfg["risk"]["capital"],
            risk_per_trade_pct=cfg["risk"]["risk_per_trade_pct"],
            daily_loss_cap_pct=cfg["risk"]["daily_loss_cap_pct"],
            max_trades_per_day=cfg["risk"]["max_trades_per_day"],
            min_premium=cfg["risk"]["min_premium"],
            stop_loss_pct=cfg["strategy"]["stop_loss_pct"],
            option_multiplier=int(cfg.get("market", {}).get("option_multiplier", 100)),
            )
    if cfg["risk"].get("adaptive_sizing"):
        risk = AdaptiveRiskManager(
            risk_cfg_obj,
            strategy,
            adx_lo_th=cfg["risk"].get("adx_lo_th", 25.0),
            adx_hi_th=cfg["risk"].get("adx_hi_th", 30.0),
            lo_mult=cfg["risk"].get("adx_lo_mult", 0.5),
            hi_mult=cfg["risk"].get("adx_hi_mult", 2.0),
            after_loss_mult=cfg["risk"].get("after_loss_mult", 1.0),
            event_day_mult=cfg["risk"].get("event_day_mult", 1.0),
            vol_rising_mult=cfg["risk"].get("vol_rising_mult", 1.0),
            vol_dry_mult=cfg["risk"].get("vol_dry_mult", 1.0),
            or_break_mult=cfg["risk"].get("or_break_mult", 1.0),
            range_middle_mult=cfg["risk"].get("range_middle_mult", 1.0),
            chop_mult=cfg["risk"].get("chop_mult", 1.0),
            bos_mult=cfg["risk"].get("bos_mult", 1.0),
            breadth_strong_mult=cfg["risk"].get("breadth_strong_mult", 1.0),
            dead_zone_mult=cfg["risk"].get("dead_zone_mult", 1.0),
            high_vol_mult=cfg["risk"].get("high_vol_mult", 1.0),
            round_near_mult=cfg["risk"].get("round_near_mult", 1.0),
            consec_loss_mult=cfg["risk"].get("consec_loss_mult", 1.0),
            consec_loss_th=cfg["risk"].get("consec_loss_th", 2),
            crook_up_mult=cfg["risk"].get("crook_up_mult", 1.0),
            operator_mult=cfg["risk"].get("operator_mult", 1.0),
            gamma_expiry_mult=cfg["risk"].get("gamma_expiry_mult", 1.0),
            delta_fade_mult=cfg["risk"].get("delta_fade_mult", 1.0),
            va_breakout_mult=cfg["risk"].get("va_breakout_mult", 1.0),
            tpo_single_mult=cfg["risk"].get("tpo_single_mult", 1.0),
            tight_cross_mult=cfg["risk"].get("tight_cross_mult", 1.0),
            crowd_rush_mult=cfg["risk"].get("crowd_rush_mult", 1.0),
            gap_dn_mult=cfg["risk"].get("gap_dn_mult", 1.0),
            gas_ignite_mult=cfg["risk"].get("gas_ignite_mult", 1.0),
            flash_sale_mult=cfg["risk"].get("flash_sale_mult", 1.0),
            monopoly_mult=cfg["risk"].get("monopoly_mult", 1.0),
            secret_mult=cfg["risk"].get("secret_mult", 1.0),
            bullseye_mult=cfg["risk"].get("bullseye_mult", 1.0),
            poc_mult=cfg["risk"].get("poc_mult", 1.0),
            liq_mult=cfg["risk"].get("liq_mult", 1.0),
            pd_deep_mult=cfg["risk"].get("pd_deep_mult", 1.0),
            htf_sweep_mult=cfg["risk"].get("htf_sweep_mult", 1.0),
            lvn_stack_mult=cfg["risk"].get("lvn_stack_mult", 1.0),
            stretch_mult=cfg["risk"].get("stretch_mult", 1.0),
            fvg15_mult=cfg["risk"].get("fvg15_mult", 1.0),
            h4_align_mult=cfg["risk"].get("h4_align_mult", 1.0),
            doji_mult=cfg["risk"].get("doji_mult", 1.0),
            no_csd_mult=cfg["risk"].get("no_csd_mult", 1.0),
        )
        logging.getLogger("tradebot").info(
            "adaptive sizing: ADX<%.0f -> %.1fx, ADX>=%.0f -> %.1fx",
            cfg["risk"].get("adx_lo_th", 25.0),
            cfg["risk"].get("adx_lo_mult", 0.5),
            cfg["risk"].get("adx_hi_th", 30.0),
            cfg["risk"].get("adx_hi_mult", 2.0),
        )
    else:
        risk = RiskManager(risk_cfg_obj)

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
    elif broker_name == "dual":
        primary = AlpacaBroker(mode=cfg["alpaca"]["mode"], underlying=market["symbol"])
        mirrors = []
        if cfg.get("dual", {}).get("paper_mirror", True):
            mirrors.append(
                PaperBroker(
                    starting_balance=cfg["paper"]["starting_balance"],
                    leverage_proxy=cfg["paper"]["leverage_proxy"],
                    underlying=market["symbol"],
                )
            )
        broker = DualBroker(primary=primary, mirrors=mirrors)
        logging.getLogger("tradebot").info(
            "dual mode: primary=%s mode=%s paper_mirror=%s",
            type(primary).__name__,
            cfg["alpaca"]["mode"],
            bool(mirrors),
        )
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
        breadth_symbols=tuple(cfg.get("market", {}).get("breadth_symbols", [])),
    )
    logging.getLogger("tradebot").info("starting broker=%s symbol=%s", broker_name, market["symbol"])
    if args.api_port:
        from tradebot.api_server import ApiServer

        api = ApiServer(runner, port=args.api_port, host=args.api_host, token=args.api_token)
        api.start()
        logging.getLogger("tradebot").info("monitor API on port %d", args.api_port)
    runner.run_forever()


if __name__ == "__main__":
    main()

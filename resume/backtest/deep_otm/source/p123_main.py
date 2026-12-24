#!/usr/bin/env python3
"""
Options Backtesting System - Main Entry Point
Yuval Taylor Strategy Implementation
Supports both puts (for shorts) and calls (for longs)

Usage:
    python main.py [--input INPUT_CSV] [--portfolio-size SIZE] [--option-type P|C]
"""

import argparse
import sys
from datetime import datetime
from tqdm import tqdm

from src.config import (
    INPUT_CSV,
    DEFAULT_PORTFOLIO_SIZE,
    SIZING_MODE,
    TARGET_POSITIONS,
    PARQUET_CACHE_DIR,
)
from src.data.csv_parser import load_trades_csv, CSVParserError
from src.data.theta_client import ThetaDataClient, ThetaDataError
from src.data.parquet_cache import ParquetCache
from src.strategy.put_backtester import PutBacktester
from src.strategy.position_sizer import PositionSizer
from src.analysis.reporter import ReportGenerator


def validate_environment(theta_client: ThetaDataClient) -> bool:
    """
    Validate that required components are available

    Args:
        theta_client: ThetaData client to test

    Returns:
        True if environment is valid
    """
    print("Validating environment...")

    # Check Theta Terminal connection
    print("  Checking Theta Terminal connection...")
    if not theta_client.check_connection():
        print("  ✗ Cannot connect to Theta Terminal")
        print("    Make sure Theta Terminal is running on localhost:25503")
        return False

    print("  ✓ Theta Terminal connected")
    return True


def run_backtest(
    input_csv: str,
    portfolio_size: float,
    sizing_mode: str = SIZING_MODE,
    target_positions: int = TARGET_POSITIONS,
    option_type: str = "P",
    use_cache: bool = True,
    offline_mode: bool = False,
) -> None:
    """
    Run the complete backtest workflow

    Args:
        input_csv: Path to input CSV file
        portfolio_size: Portfolio size for position sizing
        sizing_mode: Position sizing mode ('p123_quantity' or 'capital_normalized')
        target_positions: Target number of positions for equal-weight allocation
        option_type: 'P' for puts or 'C' for calls
        use_cache: Whether to use Parquet cache for options data
        offline_mode: If True, run only from cache without API calls
    """
    option_name = "PUT" if option_type == "P" else "CALL"
    print("\n" + "=" * 70)
    print(f"{option_name} OPTIONS BACKTESTING SYSTEM")
    print("Yuval Taylor Strategy Implementation")
    if offline_mode:
        print("[OFFLINE MODE - Cache Only]")
    print("=" * 70)

    # Initialize components
    print("\nInitializing components...")
    theta_client = ThetaDataClient(use_parquet_cache=use_cache, offline_mode=offline_mode)
    if use_cache and not offline_mode:
        print("  ✓ Parquet cache enabled (data will accumulate)")
    elif offline_mode:
        print("  ✓ Running from cache only (no API calls)")
    position_sizer = PositionSizer(portfolio_size=portfolio_size)
    backtester = PutBacktester(
        theta_client,
        position_sizer,
        sizing_mode=sizing_mode,
        target_positions=target_positions,
        option_type=option_type,
    )
    reporter = ReportGenerator(portfolio_size=portfolio_size)

    # Validate environment (skip API check in offline mode)
    if not offline_mode:
        if not validate_environment(theta_client):
            sys.exit(1)
    else:
        print("\nSkipping Theta Terminal check (offline mode)")

    # Load input CSV
    print(f"\nLoading trades from {input_csv}...")
    try:
        trades_df = load_trades_csv(input_csv)
        print(f"  ✓ Loaded {len(trades_df)} positions")
        print(f"  Symbols: {', '.join(trades_df['symbol'].unique())}")
        print(
            f"  Date range: {trades_df['entry_date'].min().strftime('%Y-%m-%d')} to {trades_df['exit_date'].max().strftime('%Y-%m-%d')}"
        )
    except CSVParserError as e:
        print(f"  ✗ Error loading CSV: {e}")
        sys.exit(1)

    # Run backtest for each position
    print(f"\nRunning backtest...")
    print(f"  Portfolio size: ${portfolio_size:,.0f}")
    print(f"  Sizing mode: {sizing_mode}")
    if sizing_mode == "capital_normalized":
        per_position_alloc = portfolio_size / target_positions
        print(f"  Target positions: {target_positions}")
        print(f"  Per-position allocation: ${per_position_alloc:,.0f}")
    else:
        print(f"  Contract sizing: Based on P123 quantity")
    print()

    results = []

    # Use tqdm for progress bar
    for idx, row in tqdm(
        trades_df.iterrows(),
        total=len(trades_df),
        desc="  Processing positions",
        unit="pos",
    ):
        try:
            result = backtester.backtest_position(row)
            results.append(result.to_dict())

            # Show budget status periodically
            if (idx + 1) % 5 == 0:
                budget_status = position_sizer.get_budget_status()
                tqdm.write(
                    f"    Budget utilization: {budget_status['utilization_pct']:.1f}%"
                )

        except Exception as e:
            print(
                f"\n  ⚠ Warning: Error processing {row['symbol']} (position {row['position_id']}): {e}"
            )
            # Continue with other positions
            continue

    print(f"\n  ✓ Completed {len(results)} backtests")

    # Generate reports
    print("\nGenerating reports...")
    try:
        report_paths = reporter.generate_all_reports(results)
        print("  ✓ Reports generated:")
        for name, path in report_paths.items():
            if path:
                print(f"    - {path}")
    except Exception as e:
        print(f"  ⚠ Warning: Error generating reports: {e}")

    # Print summary to console
    reporter.print_console_summary(results)

    # Final budget status
    final_status = position_sizer.get_budget_status()
    print(f"\n📊 FINAL BUDGET STATUS")
    print(f"  Open positions: {final_status['open_positions_count']}")
    print(f"  Total premium deployed: ${final_status['total_open_premium']:,.2f}")
    print(f"  Utilization: {final_status['utilization_pct']:.1f}%")

    # Print cache stats if caching is enabled
    if use_cache:
        theta_client.print_cache_stats()

    print(f"\n✓ Backtest complete!")
    print("=" * 70 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Put Options Backtesting System - Yuval Taylor Strategy"
    )
    parser.add_argument(
        "--input",
        type=str,
        default=INPUT_CSV,
        help=f"Path to input CSV file (default: {INPUT_CSV})",
    )
    parser.add_argument(
        "--portfolio-size",
        type=float,
        default=DEFAULT_PORTFOLIO_SIZE,
        help=f"Portfolio size for position sizing (default: ${DEFAULT_PORTFOLIO_SIZE:,.0f})",
    )
    parser.add_argument(
        "--sizing-mode",
        type=str,
        choices=["p123_quantity", "capital_normalized"],
        default=SIZING_MODE,
        help=(
            "Position sizing mode: 'p123_quantity' uses P123 shares to determine "
            "contracts, 'capital_normalized' uses equal-weight allocation based on "
            f"portfolio size (default: {SIZING_MODE})"
        ),
    )
    parser.add_argument(
        "--target-positions",
        type=int,
        default=TARGET_POSITIONS,
        help=f"Target number of positions for capital_normalized mode (default: {TARGET_POSITIONS})",
    )
    parser.add_argument(
        "--option-type",
        type=str,
        choices=["P", "C"],
        default="P",
        help="Option type: 'P' for puts (shorts), 'C' for calls (longs) (default: P)",
    )

    # Cache control arguments
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable Parquet cache (fetch fresh data from API)",
    )
    parser.add_argument(
        "--cache-stats",
        action="store_true",
        help="Show cache statistics and exit",
    )
    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Clear all cached data and exit",
    )
    parser.add_argument(
        "--export-cache",
        type=str,
        metavar="PATH",
        help="Export cache to a zip file for sharing",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run in offline mode using only cached data (no API calls)",
    )

    args = parser.parse_args()

    # Handle cache-only commands
    if args.cache_stats:
        cache = ParquetCache(cache_dir=PARQUET_CACHE_DIR)
        cache.print_stats()
        sys.exit(0)

    if args.clear_cache:
        cache = ParquetCache(cache_dir=PARQUET_CACHE_DIR)
        cache.clear()
        print("Cache cleared successfully.")
        sys.exit(0)

    if args.export_cache:
        cache = ParquetCache(cache_dir=PARQUET_CACHE_DIR)
        cache.export(args.export_cache)
        sys.exit(0)

    try:
        run_backtest(
            input_csv=args.input,
            portfolio_size=args.portfolio_size,
            sizing_mode=args.sizing_mode,
            target_positions=args.target_positions,
            option_type=args.option_type,
            use_cache=not args.no_cache,
            offline_mode=args.offline,
        )
    except KeyboardInterrupt:
        print("\n\n⚠ Backtest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Fatal error: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

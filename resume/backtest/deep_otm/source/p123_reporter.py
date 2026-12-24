"""
Report Generator
Creates CSV reports and console output from backtest results
"""

import pandas as pd
import os
from typing import List, Dict
from datetime import datetime
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from src.config import (
    OUTPUT_DIR,
    REPORT_SUMMARY,
    REPORT_DETAILED,
    REPORT_AGGREGATE,
    REPORT_SKIPPED,
    REPORT_LIQUIDITY_FAILURES,
    REPORT_ROLLING_LOG,
    REPORT_PROFIT_TAKING_LOG,
    REPORT_RETURNS_TIMESERIES,
    REPORT_PRECISION,
)
from src.analysis.metrics import MetricsCalculator


class ReportGenerator:
    """
    Generate comprehensive reports from backtest results
    """

    def __init__(self, output_dir: str = OUTPUT_DIR, portfolio_size: float = 100000.0):
        self.output_dir = output_dir
        self.portfolio_size = portfolio_size
        self.metrics_calc = MetricsCalculator()

        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)

    def generate_all_reports(
        self,
        results: List[Dict],
        run_timestamp: str = None,
    ) -> Dict[str, str]:
        """
        Generate all report types

        Args:
            results: List of backtest result dictionaries
            run_timestamp: Optional timestamp for this run

        Returns:
            Dict mapping report names to file paths
        """
        if run_timestamp is None:
            run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        report_paths = {}

        # Summary CSV
        summary_path = self.generate_summary_csv(results)
        report_paths["summary"] = summary_path

        # Detailed CSV
        detailed_path = self.generate_detailed_csv(results)
        report_paths["detailed"] = detailed_path

        # Aggregate stats
        agg_path = self.generate_aggregate_stats(results)
        report_paths["aggregate"] = agg_path

        # Skipped positions
        skipped_path = self.generate_skipped_report(results)
        report_paths["skipped"] = skipped_path

        # Returns time series
        timeseries_path = self.generate_returns_timeseries(results)
        report_paths["timeseries"] = timeseries_path

        return report_paths

    def generate_summary_csv(self, results: List[Dict]) -> str:
        """
        Generate summary CSV with one row per position

        Args:
            results: List of backtest result dictionaries

        Returns:
            Path to generated file
        """
        if not results:
            return None

        df = pd.DataFrame(results)

        # Select key columns for summary
        summary_cols = [
            "position_id",
            "symbol",
            "entry_date",
            "exit_date",
            "stock_return_pct",
            "put_total_cost",
            "put_pnl",
            "combined_return_pct",
            "hedge_effectiveness",
            "num_rolls",
            "num_profit_takes",
            "skipped",
            "skip_reason",
        ]

        summary_df = df[[col for col in summary_cols if col in df.columns]]

        # Round numeric columns
        numeric_cols = summary_df.select_dtypes(include=["float64"]).columns
        summary_df[numeric_cols] = summary_df[numeric_cols].round(REPORT_PRECISION)

        filepath = os.path.join(self.output_dir, REPORT_SUMMARY)
        summary_df.to_csv(filepath, index=False)

        return filepath

    def generate_detailed_csv(self, results: List[Dict]) -> str:
        """
        Generate detailed CSV with all metrics

        Args:
            results: List of backtest result dictionaries

        Returns:
            Path to generated file
        """
        if not results:
            return None

        df = pd.DataFrame(results)

        # Round numeric columns
        numeric_cols = df.select_dtypes(include=["float64"]).columns
        df[numeric_cols] = df[numeric_cols].round(REPORT_PRECISION)

        filepath = os.path.join(self.output_dir, REPORT_DETAILED)
        df.to_csv(filepath, index=False)

        return filepath

    def generate_aggregate_stats(self, results: List[Dict]) -> str:
        """
        Generate aggregate statistics CSV

        Args:
            results: List of backtest result dictionaries

        Returns:
            Path to generated file
        """
        stats = self.metrics_calc.calculate_aggregate_stats(results)

        if not stats:
            return None

        # Flatten nested dict into rows
        rows = []

        # Basic stats
        rows.append(
            {
                "category": "overview",
                "metric": "total_positions",
                "value": stats["total_positions"],
            }
        )
        rows.append(
            {"category": "overview", "metric": "executed", "value": stats["executed"]}
        )
        rows.append(
            {"category": "overview", "metric": "skipped", "value": stats["skipped"]}
        )
        rows.append(
            {
                "category": "overview",
                "metric": "skip_rate_pct",
                "value": stats["skip_rate_pct"],
            }
        )

        # Stock-only stats
        for metric, value in stats.get("stock_only", {}).items():
            rows.append({"category": "stock_only", "metric": metric, "value": value})

        # Combined stats
        for metric, value in stats.get("combined", {}).items():
            rows.append({"category": "combined", "metric": metric, "value": value})

        # Put stats
        for metric, value in stats.get("puts", {}).items():
            rows.append({"category": "puts", "metric": metric, "value": value})

        # Hedge effectiveness
        for metric, value in stats.get("hedge_effectiveness", {}).items():
            rows.append(
                {"category": "hedge_effectiveness", "metric": metric, "value": value}
            )

        # Rolling stats
        for metric, value in stats.get("rolling", {}).items():
            rows.append({"category": "rolling", "metric": metric, "value": value})

        # Profit-taking stats
        for metric, value in stats.get("profit_taking", {}).items():
            rows.append({"category": "profit_taking", "metric": metric, "value": value})

        # Risk metrics
        for metric, value in stats.get("risk_metrics", {}).items():
            rows.append({"category": "risk_metrics", "metric": metric, "value": value})

        df = pd.DataFrame(rows)
        df["value"] = df["value"].round(REPORT_PRECISION)

        filepath = os.path.join(self.output_dir, REPORT_AGGREGATE)
        df.to_csv(filepath, index=False)

        return filepath

    def generate_skipped_report(self, results: List[Dict]) -> str:
        """
        Generate report of skipped positions

        Args:
            results: List of backtest result dictionaries

        Returns:
            Path to generated file
        """
        skipped = [r for r in results if r.get("skipped", False)]

        if not skipped:
            # Create empty file with headers
            df = pd.DataFrame(
                columns=["position_id", "symbol", "entry_date", "skip_reason"]
            )
        else:
            df = pd.DataFrame(skipped)
            df = df[["position_id", "symbol", "entry_date", "skip_reason"]]

        filepath = os.path.join(self.output_dir, REPORT_SKIPPED)
        df.to_csv(filepath, index=False)

        return filepath

    def generate_returns_timeseries(self, results: List[Dict]) -> str:
        """
        Generate daily P&L time series for equity curve analysis

        Args:
            results: List of backtest result dictionaries

        Returns:
            Path to generated file
        """
        # Build events list from executed positions
        events = []
        for r in results:
            if r.get("skipped", False):
                continue

            entry_date = r.get("entry_date")
            exit_date = r.get("exit_date")
            put_cost = r.get("put_total_cost", 0)
            put_pnl = r.get("put_pnl", 0)

            if not entry_date or not exit_date:
                continue

            # Entry event: premium deployed
            events.append(
                {
                    "date": entry_date,
                    "event_type": "entry",
                    "symbol": r.get("symbol", ""),
                    "pnl": 0,
                    "premium_change": put_cost,
                }
            )

            # Exit event: P&L realized, premium released
            events.append(
                {
                    "date": exit_date,
                    "event_type": "exit",
                    "symbol": r.get("symbol", ""),
                    "pnl": put_pnl,
                    "premium_change": -put_cost,
                }
            )

        if not events:
            # Create empty file with headers
            df = pd.DataFrame(
                columns=[
                    "date",
                    "daily_pnl",
                    "cumulative_pnl",
                    "open_positions",
                    "open_premium",
                ]
            )
            filepath = os.path.join(self.output_dir, REPORT_RETURNS_TIMESERIES)
            df.to_csv(filepath, index=False)
            return filepath

        # Sort events by date
        events.sort(key=lambda x: x["date"])

        # Build daily series
        daily_data = []
        cumulative_pnl = 0.0
        open_premium = 0.0
        open_positions = 0

        for event in events:
            if event["event_type"] == "entry":
                open_positions += 1
            elif event["event_type"] == "exit":
                cumulative_pnl += event["pnl"]
                open_positions -= 1

            open_premium += event["premium_change"]

            daily_data.append(
                {
                    "date": event["date"],
                    "event_type": event["event_type"],
                    "symbol": event["symbol"],
                    "daily_pnl": event["pnl"] if event["event_type"] == "exit" else 0,
                    "cumulative_pnl": round(cumulative_pnl, 2),
                    "open_positions": open_positions,
                    "open_premium": round(open_premium, 2),
                }
            )

        df = pd.DataFrame(daily_data)

        filepath = os.path.join(self.output_dir, REPORT_RETURNS_TIMESERIES)
        df.to_csv(filepath, index=False)

        return filepath

    def print_console_summary(self, results: List[Dict]) -> None:
        """
        Print summary to console (PUT-ONLY metrics with portfolio context)

        Args:
            results: List of backtest result dictionaries
        """
        stats = self.metrics_calc.calculate_aggregate_stats(results)
        portfolio_stats = self.metrics_calc.calculate_portfolio_stats(
            results, self.portfolio_size
        )

        if not stats:
            print("\nNo results to display")
            return

        print("\n" + "=" * 60)
        print("PUT-ONLY BACKTEST RESULTS")
        print("=" * 60)

        # Overview
        print(f"\n📊 OVERVIEW")
        print(f"  Total Positions:     {stats['total_positions']}")
        print(f"  Executed:            {stats['executed']}")
        print(
            f"  Skipped:             {stats['skipped']} ({stats['skip_rate_pct']:.1f}%)"
        )

        # Put-only performance (this is the ONLY performance that matters)
        puts = stats.get("puts", {})
        total_cost = puts.get("total_cost", 0)
        total_pnl = puts.get("total_pnl", 0)
        total_proceeds = total_cost + total_pnl
        roi_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0

        print(f"\n💰 PUT-ONLY PERFORMANCE")
        print(f"  Total Premium Paid:  ${total_cost:,.2f}")
        print(f"  Total Proceeds:      ${total_proceeds:,.2f}")
        print(f"  Net P&L:             ${total_pnl:+,.2f}")
        print(f"  ROI:                 {roi_pct:+.1f}%")
        print(f"  Win Rate:            {puts.get('win_rate', 0):.1f}%")
        print(f"  Avg Cost/Position:   ${puts.get('avg_cost_per_position', 0):,.2f}")

        # Traditional portfolio stats (capital-normalized)
        if portfolio_stats:
            period = portfolio_stats.get("period", {})
            returns = portfolio_stats.get("returns", {})
            risk = portfolio_stats.get("risk", {})
            trades = portfolio_stats.get("trades", {})

            print(f"\n📈 PORTFOLIO STATISTICS (${self.portfolio_size:,.0f} capital)")
            print(
                f"  Period:              {period.get('start_date')} to {period.get('end_date')} ({period.get('years', 0):.1f} years)"
            )
            print(f"  Total Return:        {returns.get('total_return_pct', 0):+.2f}%")
            print(f"  CAGR:                {returns.get('cagr_pct', 0):+.2f}%")
            print(
                f"  Max Drawdown:        {risk.get('max_drawdown_pct', 0):.2f}% (${risk.get('max_drawdown_dollars', 0):,.2f})"
            )
            print(f"  Volatility (ann):    {risk.get('volatility_ann_pct', 0):.2f}%")
            print(f"  Sharpe Ratio:        {risk.get('sharpe_ratio', 0):.2f}")
            print(f"  Profit Factor:       {trades.get('profit_factor', 0):.2f}")
            print(f"  Avg Win:             ${trades.get('avg_win', 0):,.2f}")
            print(f"  Avg Loss:            ${trades.get('avg_loss', 0):,.2f}")
            print(
                f"  Avg Holding Period:  {trades.get('avg_holding_days', 0):.0f} days"
            )

        # Rolling & profit-taking
        rolling = stats.get("rolling", {})
        pt = stats.get("profit_taking", {})
        if rolling.get("total_rolls", 0) > 0 or pt.get("total_profit_takes", 0) > 0:
            print(f"\n🔄 MANAGEMENT ACTIVITY")
            print(f"  Total Rolls:         {rolling.get('total_rolls', 0)}")
            print(
                f"  Avg Rolls/Position:  {rolling.get('avg_rolls_per_position', 0):.2f}"
            )
            print(f"  Profit Takes:        {pt.get('total_profit_takes', 0)}")
            print(f"  Profit Take Rate:    {pt.get('profit_take_rate', 0):.1f}%")

        print("\n" + "=" * 60)


if __name__ == "__main__":
    # Test report generator
    print("Testing Report Generator...")

    # Mock results
    mock_results = [
        {
            "position_id": "1",
            "symbol": "AAPL",
            "entry_date": "2024-01-15",
            "exit_date": "2024-03-15",
            "stock_return_pct": -7.1,
            "put_total_cost": 850,
            "put_pnl": 670,
            "combined_return_pct": -3.3,
            "hedge_effectiveness": 50.0,
            "num_rolls": 1,
            "num_profit_takes": 0,
            "skipped": False,
        },
        {
            "position_id": "2",
            "symbol": "TSLA",
            "entry_date": "2024-02-01",
            "exit_date": "2024-04-01",
            "stock_return_pct": 7.5,
            "put_total_cost": 600,
            "put_pnl": -480,
            "combined_return_pct": 5.2,
            "hedge_effectiveness": 0,
            "num_rolls": 0,
            "num_profit_takes": 0,
            "skipped": False,
        },
    ]

    reporter = ReportGenerator()

    print("\n✓ Generating reports...")
    paths = reporter.generate_all_reports(mock_results)

    for name, path in paths.items():
        if path:
            print(f"  {name}: {path}")

    print("\n✓ Printing console summary...")
    reporter.print_console_summary(mock_results)

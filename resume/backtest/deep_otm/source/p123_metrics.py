"""
Metrics Calculator
Calculates performance metrics and aggregate statistics
"""

import numpy as np
import pandas as pd
from typing import List, Dict
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))


class MetricsCalculator:
    """
    Calculate performance metrics for backtest results
    """

    @staticmethod
    def calculate_aggregate_stats(results: List[Dict]) -> Dict:
        """
        Calculate aggregate statistics across all positions

        Args:
            results: List of backtest result dictionaries

        Returns:
            Dictionary with aggregate metrics
        """
        if not results:
            return {}

        # Filter to successfully executed positions
        executed = [r for r in results if not r.get("skipped", False)]
        skipped = [r for r in results if r.get("skipped", False)]

        if not executed:
            return {
                "total_positions": len(results),
                "executed": 0,
                "skipped": len(skipped),
                "skip_rate_pct": 100.0,
            }

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(executed)

        # Basic counts
        stats = {
            "total_positions": len(results),
            "executed": len(executed),
            "skipped": len(skipped),
            "skip_rate_pct": len(skipped) / len(results) * 100,
        }

        # Stock-only performance
        stats["stock_only"] = {
            "total_pnl": df["stock_return_pct"].sum(),
            "avg_return": df["stock_return_pct"].mean(),
            "median_return": df["stock_return_pct"].median(),
            "win_rate": (df["stock_return_pct"] > 0).sum() / len(df) * 100,
            "avg_winner": df[df["stock_return_pct"] > 0]["stock_return_pct"].mean()
            if (df["stock_return_pct"] > 0).any()
            else 0,
            "avg_loser": df[df["stock_return_pct"] < 0]["stock_return_pct"].mean()
            if (df["stock_return_pct"] < 0).any()
            else 0,
            "best": df["stock_return_pct"].max(),
            "worst": df["stock_return_pct"].min(),
            "std_dev": df["stock_return_pct"].std(),
        }

        # Combined (stock + put) performance
        stats["combined"] = {
            "total_pnl": df["combined_return_pct"].sum(),
            "avg_return": df["combined_return_pct"].mean(),
            "median_return": df["combined_return_pct"].median(),
            "win_rate": (df["combined_return_pct"] > 0).sum() / len(df) * 100,
            "avg_winner": df[df["combined_return_pct"] > 0][
                "combined_return_pct"
            ].mean()
            if (df["combined_return_pct"] > 0).any()
            else 0,
            "avg_loser": df[df["combined_return_pct"] < 0]["combined_return_pct"].mean()
            if (df["combined_return_pct"] < 0).any()
            else 0,
            "best": df["combined_return_pct"].max(),
            "worst": df["combined_return_pct"].min(),
            "std_dev": df["combined_return_pct"].std(),
        }

        # Put-only performance
        stats["puts"] = {
            "total_cost": df["put_total_cost"].sum(),
            "total_proceeds": df["put_total_proceeds"].sum()
            if "put_total_proceeds" in df.columns
            else 0,
            "total_pnl": df["put_pnl"].sum(),
            "avg_pnl": df["put_pnl"].mean(),
            "win_rate": (df["put_pnl"] > 0).sum() / len(df) * 100,
            "avg_cost_per_position": df["put_total_cost"].mean(),
        }

        # Hedging effectiveness
        losers = df[df["stock_return_pct"] < 0]
        if len(losers) > 0:
            stats["hedge_effectiveness"] = {
                "avg_effectiveness": losers["hedge_effectiveness"].mean(),
                "positions_helped": (losers["put_pnl"] > 0).sum(),
                "positions_hurt": (losers["put_pnl"] < 0).sum(),
                "avg_offset_pct": losers["hedge_effectiveness"].mean(),
            }
        else:
            stats["hedge_effectiveness"] = {
                "avg_effectiveness": 0,
                "positions_helped": 0,
                "positions_hurt": 0,
                "avg_offset_pct": 0,
            }

        # Rolling stats
        stats["rolling"] = {
            "total_rolls": df["num_rolls"].sum(),
            "avg_rolls_per_position": df["num_rolls"].mean(),
            "positions_with_rolls": (df["num_rolls"] > 0).sum(),
        }

        # Profit-taking stats
        stats["profit_taking"] = {
            "total_profit_takes": df["num_profit_takes"].sum(),
            "positions_with_profit_takes": (df["num_profit_takes"] > 0).sum(),
            "profit_take_rate": (df["num_profit_takes"] > 0).sum() / len(df) * 100,
        }

        # Sharpe ratio (annualized, assuming 252 trading days)
        if len(df) > 1:
            returns = df["combined_return_pct"].values
            stats["risk_metrics"] = {
                "sharpe_ratio": MetricsCalculator._calculate_sharpe(returns),
                "sortino_ratio": MetricsCalculator._calculate_sortino(returns),
                "max_drawdown": MetricsCalculator._calculate_max_drawdown(
                    returns.cumsum()
                ),
            }

        return stats

    @staticmethod
    def calculate_portfolio_stats(
        results: List[Dict], portfolio_size: float = 100000.0
    ) -> Dict:
        """
        Calculate traditional portfolio statistics relative to capital.

        Args:
            results: List of backtest result dictionaries
            portfolio_size: Capital base for calculating returns

        Returns:
            Dictionary with portfolio-level metrics
        """
        if not results:
            return {}

        executed = [r for r in results if not r.get("skipped", False)]
        if not executed:
            return {}

        df = pd.DataFrame(executed)

        # Parse dates
        df["entry_date"] = pd.to_datetime(df["entry_date"])
        df["exit_date"] = pd.to_datetime(df["exit_date"])

        # Time period
        start_date = df["entry_date"].min()
        end_date = df["exit_date"].max()
        total_days = (end_date - start_date).days
        years = total_days / 365.25

        # Put-only P&L (this is what matters for PUT-ONLY strategy)
        total_pnl = df["put_pnl"].sum()
        total_premium = df["put_total_cost"].sum()

        # Returns relative to capital
        total_return_pct = (total_pnl / portfolio_size) * 100
        roi_on_premium = (total_pnl / total_premium) * 100 if total_premium > 0 else 0

        # CAGR
        ending_value = portfolio_size + total_pnl
        if years > 0 and ending_value > 0:
            cagr = ((ending_value / portfolio_size) ** (1 / years) - 1) * 100
        else:
            cagr = 0

        # Build daily P&L series for drawdown and volatility
        events = []
        for _, r in df.iterrows():
            events.append(
                {
                    "date": r["exit_date"],
                    "pnl": r["put_pnl"],
                    "cost": r["put_total_cost"],
                }
            )
        events_df = pd.DataFrame(events).sort_values("date")

        # Cumulative P&L
        events_df["cumulative_pnl"] = events_df["pnl"].cumsum()

        # Max drawdown on capital
        running_max = events_df["cumulative_pnl"].cummax()
        drawdown = events_df["cumulative_pnl"] - running_max
        max_dd_dollars = drawdown.min()
        max_dd_pct = (max_dd_dollars / portfolio_size) * 100

        # Volatility (annualized std dev of position returns)
        position_returns = df["put_pnl"] / portfolio_size * 100
        if len(position_returns) > 1:
            # Annualize based on average holding period
            avg_hold_days = (df["exit_date"] - df["entry_date"]).dt.days.mean()
            positions_per_year = 365.25 / avg_hold_days if avg_hold_days > 0 else 12
            volatility = position_returns.std() * np.sqrt(positions_per_year)
        else:
            volatility = 0

        # Sharpe on capital-normalized returns
        if volatility > 0:
            sharpe = (total_return_pct / years) / volatility if years > 0 else 0
        else:
            sharpe = 0

        # Win/loss stats
        winners = df[df["put_pnl"] > 0]
        losers = df[df["put_pnl"] < 0]

        avg_win = winners["put_pnl"].mean() if len(winners) > 0 else 0
        avg_loss = losers["put_pnl"].mean() if len(losers) > 0 else 0
        win_rate = len(winners) / len(df) * 100

        # Profit factor
        gross_profit = winners["put_pnl"].sum() if len(winners) > 0 else 0
        gross_loss = abs(losers["put_pnl"].sum()) if len(losers) > 0 else 1
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0

        return {
            "capital_base": portfolio_size,
            "period": {
                "start_date": start_date.strftime("%Y-%m-%d"),
                "end_date": end_date.strftime("%Y-%m-%d"),
                "total_days": total_days,
                "years": round(years, 2),
            },
            "returns": {
                "total_pnl": round(total_pnl, 2),
                "total_return_pct": round(total_return_pct, 2),
                "cagr_pct": round(cagr, 2),
                "roi_on_premium_pct": round(roi_on_premium, 2),
            },
            "risk": {
                "max_drawdown_dollars": round(max_dd_dollars, 2),
                "max_drawdown_pct": round(max_dd_pct, 2),
                "volatility_ann_pct": round(volatility, 2),
                "sharpe_ratio": round(sharpe, 2),
            },
            "trades": {
                "total_trades": len(df),
                "winners": len(winners),
                "losers": len(losers),
                "win_rate_pct": round(win_rate, 2),
                "avg_win": round(avg_win, 2),
                "avg_loss": round(avg_loss, 2),
                "profit_factor": round(profit_factor, 2),
                "avg_holding_days": round(
                    (df["exit_date"] - df["entry_date"]).dt.days.mean(), 1
                ),
            },
            "capital_usage": {
                "total_premium_deployed": round(total_premium, 2),
                "avg_premium_per_trade": round(total_premium / len(df), 2),
                "premium_as_pct_of_capital": round(
                    (total_premium / len(df)) / portfolio_size * 100, 2
                ),
            },
        }

    @staticmethod
    def compare_scenarios(results: List[Dict]) -> pd.DataFrame:
        """
        Create comparison table of stock-only vs hedged performance

        Args:
            results: List of backtest result dictionaries

        Returns:
            DataFrame with scenario comparison
        """
        executed = [r for r in results if not r.get("skipped", False)]

        if not executed:
            return pd.DataFrame()

        df = pd.DataFrame(executed)

        comparison = pd.DataFrame(
            {
                "Metric": [
                    "Total Positions",
                    "Average Return %",
                    "Median Return %",
                    "Win Rate %",
                    "Best Trade %",
                    "Worst Trade %",
                    "Std Dev %",
                    "Total Return %",
                ],
                "Stock Only": [
                    len(df),
                    df["stock_return_pct"].mean(),
                    df["stock_return_pct"].median(),
                    (df["stock_return_pct"] > 0).sum() / len(df) * 100,
                    df["stock_return_pct"].max(),
                    df["stock_return_pct"].min(),
                    df["stock_return_pct"].std(),
                    df["stock_return_pct"].sum(),
                ],
                "With Puts": [
                    len(df),
                    df["combined_return_pct"].mean(),
                    df["combined_return_pct"].median(),
                    (df["combined_return_pct"] > 0).sum() / len(df) * 100,
                    df["combined_return_pct"].max(),
                    df["combined_return_pct"].min(),
                    df["combined_return_pct"].std(),
                    df["combined_return_pct"].sum(),
                ],
            }
        )

        comparison["Difference"] = comparison["With Puts"] - comparison["Stock Only"]

        return comparison

    @staticmethod
    def _calculate_sharpe(returns: np.ndarray, risk_free_rate: float = 0.0) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) < 2:
            return 0.0

        excess_returns = returns - risk_free_rate
        if excess_returns.std() == 0:
            return 0.0

        return excess_returns.mean() / excess_returns.std() * np.sqrt(252)

    @staticmethod
    def _calculate_sortino(returns: np.ndarray, risk_free_rate: float = 0.0) -> float:
        """Calculate Sortino ratio (only downside deviation)"""
        if len(returns) < 2:
            return 0.0

        excess_returns = returns - risk_free_rate
        downside_returns = excess_returns[excess_returns < 0]

        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0.0

        return excess_returns.mean() / downside_returns.std() * np.sqrt(252)

    @staticmethod
    def _calculate_max_drawdown(cumulative_returns: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        if len(cumulative_returns) < 2:
            return 0.0

        running_max = np.maximum.accumulate(cumulative_returns)
        drawdown = (cumulative_returns - running_max) / (running_max + 1)

        return drawdown.min() * 100  # Return as percentage


if __name__ == "__main__":
    # Test with mock data
    print("Testing Metrics Calculator...")

    mock_results = [
        {
            "position_id": "1",
            "symbol": "AAPL",
            "stock_return_pct": -10.0,
            "put_pnl": 500,
            "put_total_cost": 850,
            "combined_return_pct": -5.0,
            "hedge_effectiveness": 50.0,
            "num_rolls": 1,
            "num_profit_takes": 0,
            "skipped": False,
        },
        {
            "position_id": "2",
            "symbol": "TSLA",
            "stock_return_pct": 15.0,
            "put_pnl": -200,
            "put_total_cost": 600,
            "combined_return_pct": 12.0,
            "hedge_effectiveness": 0,
            "num_rolls": 0,
            "num_profit_takes": 0,
            "skipped": False,
        },
        {
            "position_id": "3",
            "symbol": "NVDA",
            "stock_return_pct": -25.0,
            "put_pnl": 2000,
            "put_total_cost": 400,
            "combined_return_pct": -8.0,
            "hedge_effectiveness": 80.0,
            "num_rolls": 0,
            "num_profit_takes": 1,
            "skipped": False,
        },
        {
            "position_id": "4",
            "symbol": "XYZ",
            "skipped": True,
            "skip_reason": "No tradable options",
        },
    ]

    calc = MetricsCalculator()

    # Test aggregate stats
    stats = calc.calculate_aggregate_stats(mock_results)

    print("\n=== Aggregate Statistics ===")
    print(f"Total Positions: {stats['total_positions']}")
    print(f"Executed: {stats['executed']}")
    print(f"Skipped: {stats['skipped']} ({stats['skip_rate_pct']:.1f}%)")

    print("\n--- Stock Only ---")
    for key, value in stats["stock_only"].items():
        print(f"  {key}: {value:.2f}")

    print("\n--- Combined (Stock + Put) ---")
    for key, value in stats["combined"].items():
        print(f"  {key}: {value:.2f}")

    print("\n--- Hedging Effectiveness ---")
    for key, value in stats["hedge_effectiveness"].items():
        if isinstance(value, (int, float)):
            print(f"  {key}: {value:.2f}")
        else:
            print(f"  {key}: {value}")

    # Test comparison
    print("\n=== Scenario Comparison ===")
    comparison = calc.compare_scenarios(mock_results)
    print(comparison.to_string(index=False))

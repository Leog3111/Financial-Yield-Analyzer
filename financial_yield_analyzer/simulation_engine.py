"""
Simulation Engine
==================
Handles all investment simulation calculations for the Financial Yield Analyzer.

Features:
- Historical Backtest: Simulate investing over a past period using real prices
- Future Projection: Project growth using expected return rates
- DCA (Dollar Cost Averaging) support
- Year-by-year breakdown

This module is independent and can be tested standalone.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple
import sys
from pathlib import Path

# Add project root to path for imports
PROJECT_ROOT = Path(__file__).parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class SimulationResult:
    """Results from a simulation (backtest or projection)."""
    
    # Input parameters
    mode: str  # "backtest" or "projection"
    ticker: Optional[str]
    initial_investment: float
    recurring_amount: float
    frequency: str  # "monthly", "weekly", "yearly"
    
    # Time period
    start_date: datetime
    end_date: datetime
    years: float
    
    # Results
    total_invested: float
    final_value: float
    total_gain: float
    total_return_pct: float
    annualized_return_pct: float
    
    # For projections
    assumed_annual_return: Optional[float] = None
    
    # Detailed data
    timeline: pd.DataFrame = field(default_factory=pd.DataFrame)
    yearly_breakdown: pd.DataFrame = field(default_factory=pd.DataFrame)


@dataclass
class YearlyBreakdown:
    """Breakdown for a single year."""
    year: int
    start_value: float
    contributions: float
    growth: float
    end_value: float
    cumulative_invested: float
    cumulative_gain: float
    return_pct: float


# =============================================================================
# PROJECTION CALCULATIONS (No historical data needed)
# =============================================================================

def project_investment(
    initial_investment: float,
    recurring_amount: float,
    frequency: str,
    annual_return_pct: float,
    years: int,
    start_date: Optional[datetime] = None
) -> SimulationResult:
    """
    Project future investment growth using compound interest.
    
    This uses a simple compound growth model, not actual historical prices.
    Good for "what if" scenarios and retirement planning.
    
    Args:
        initial_investment: Starting amount ($)
        recurring_amount: Amount to add each period ($)
        frequency: "monthly", "weekly", or "yearly"
        annual_return_pct: Expected annual return (e.g., 10 for 10%)
        years: Number of years to project
        start_date: Starting date (defaults to today)
    
    Returns:
        SimulationResult with projected values
    """
    if start_date is None:
        start_date = datetime.now()
    
    end_date = start_date + timedelta(days=years * 365.25)
    
    # Convert annual return to period return
    annual_return = annual_return_pct / 100
    
    if frequency == "monthly":
        periods_per_year = 12
    elif frequency == "weekly":
        periods_per_year = 52
    elif frequency == "yearly":
        periods_per_year = 1
    else:
        periods_per_year = 12  # Default to monthly
    
    period_return = (1 + annual_return) ** (1 / periods_per_year) - 1
    total_periods = int(years * periods_per_year)
    
    # Build timeline
    timeline_data = []
    current_value = initial_investment
    total_contributions = initial_investment
    
    current_date = start_date
    period_days = 365.25 / periods_per_year
    
    # Initial entry
    timeline_data.append({
        "date": start_date,
        "contribution": initial_investment,
        "cumulative_invested": initial_investment,
        "portfolio_value": initial_investment,
        "gain": 0,
        "return_pct": 0
    })
    
    for period in range(1, total_periods + 1):
        # Apply growth
        growth = current_value * period_return
        current_value += growth
        
        # Add contribution
        current_value += recurring_amount
        total_contributions += recurring_amount
        
        # Calculate metrics
        gain = current_value - total_contributions
        return_pct = (gain / total_contributions * 100) if total_contributions > 0 else 0
        
        current_date = start_date + timedelta(days=period * period_days)
        
        timeline_data.append({
            "date": current_date,
            "contribution": recurring_amount,
            "cumulative_invested": total_contributions,
            "portfolio_value": current_value,
            "gain": gain,
            "return_pct": return_pct
        })
    
    timeline_df = pd.DataFrame(timeline_data)
    
    # Calculate yearly breakdown
    yearly_data = []
    prev_end_value = initial_investment
    cumulative_invested = initial_investment
    
    for year in range(1, years + 1):
        year_contributions = recurring_amount * periods_per_year
        cumulative_invested += year_contributions
        
        # End value for this year (compound growth)
        year_end_value = prev_end_value * (1 + annual_return) + year_contributions * ((1 + annual_return) - 1) / annual_return if annual_return > 0 else prev_end_value + year_contributions
        
        # Simplified: use timeline data if available
        year_end_idx = min(year * periods_per_year, len(timeline_df) - 1)
        year_end_value = timeline_df.iloc[year_end_idx]["portfolio_value"]
        
        growth = year_end_value - prev_end_value - year_contributions
        cumulative_gain = year_end_value - cumulative_invested
        
        yearly_data.append({
            "Year": year,
            "Start Value": prev_end_value,
            "Contributions": year_contributions,
            "Growth": growth,
            "End Value": year_end_value,
            "Total Invested": cumulative_invested,
            "Total Gain": cumulative_gain,
            "Return %": (cumulative_gain / cumulative_invested * 100) if cumulative_invested > 0 else 0
        })
        
        prev_end_value = year_end_value
    
    yearly_df = pd.DataFrame(yearly_data)
    
    # Final calculations
    final_value = timeline_df.iloc[-1]["portfolio_value"]
    total_gain = final_value - total_contributions
    total_return_pct = (total_gain / total_contributions * 100) if total_contributions > 0 else 0
    
    return SimulationResult(
        mode="projection",
        ticker=None,
        initial_investment=initial_investment,
        recurring_amount=recurring_amount,
        frequency=frequency,
        start_date=start_date,
        end_date=end_date,
        years=years,
        total_invested=total_contributions,
        final_value=final_value,
        total_gain=total_gain,
        total_return_pct=total_return_pct,
        annualized_return_pct=annual_return_pct,
        assumed_annual_return=annual_return_pct,
        timeline=timeline_df,
        yearly_breakdown=yearly_df
    )


# =============================================================================
# HISTORICAL BACKTEST (Uses real price data)
# =============================================================================

def backtest_investment(
    price_data: pd.DataFrame,
    ticker: str,
    initial_investment: float,
    recurring_amount: float,
    frequency: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> SimulationResult:
    """
    Backtest an investment strategy using historical price data.
    
    This simulates what would have happened if you invested according
    to the specified strategy over a historical period.
    
    Args:
        price_data: DataFrame with price data (supports multiple formats)
        ticker: Asset ticker symbol
        initial_investment: Starting amount ($)
        recurring_amount: Amount to add each period ($)
        frequency: "monthly", "weekly", or "yearly"
        start_date: When to start (defaults to first available date)
        end_date: When to end (defaults to last available date)
    
    Returns:
        SimulationResult with actual historical performance
    """
    # Make a copy to avoid modifying original
    price_data = price_data.copy()
    
    # Ensure we have the right data format
    # Handle DatetimeIndex (common from yfinance/fetcher)
    if "Date" not in price_data.columns:
        if isinstance(price_data.index, pd.DatetimeIndex):
            price_data = price_data.reset_index()
            # Rename index column to Date
            if "index" in price_data.columns:
                price_data.rename(columns={"index": "Date"}, inplace=True)
            elif price_data.columns[0] != "Date":
                price_data.rename(columns={price_data.columns[0]: "Date"}, inplace=True)
    
    # Get price column - check multiple possible names
    price_col = None
    for col_name in ["adj_close", "Adj Close", "Close", "close", "Price", "price"]:
        if col_name in price_data.columns:
            price_col = col_name
            break
    
    if price_col is None:
        # Last resort: use the second column (first is usually Date)
        if len(price_data.columns) >= 2:
            price_col = price_data.columns[1]
        else:
            raise ValueError(f"Could not find price column in data. Available columns: {list(price_data.columns)}")
    
    # Convert dates
    price_data["Date"] = pd.to_datetime(price_data["Date"])
    price_data = price_data.sort_values("Date").reset_index(drop=True)
    
    # Set date range
    if start_date is None:
        start_date = price_data["Date"].min()
    else:
        start_date = pd.to_datetime(start_date)
    
    if end_date is None:
        end_date = price_data["Date"].max()
    else:
        end_date = pd.to_datetime(end_date)
    
    # Filter data to date range
    mask = (price_data["Date"] >= start_date) & (price_data["Date"] <= end_date)
    price_data = price_data[mask].reset_index(drop=True)
    
    if len(price_data) < 2:
        raise ValueError(f"Insufficient price data for the selected date range")
    
    # Determine contribution dates based on frequency
    if frequency == "monthly":
        # Get first trading day of each month
        price_data["YearMonth"] = price_data["Date"].dt.to_period("M")
        contribution_dates = price_data.groupby("YearMonth")["Date"].first().values
    elif frequency == "weekly":
        # Get first trading day of each week
        price_data["YearWeek"] = price_data["Date"].dt.to_period("W")
        contribution_dates = price_data.groupby("YearWeek")["Date"].first().values
    elif frequency == "yearly":
        # Get first trading day of each year
        price_data["Year"] = price_data["Date"].dt.year
        contribution_dates = price_data.groupby("Year")["Date"].first().values
    else:
        # Default to monthly
        price_data["YearMonth"] = price_data["Date"].dt.to_period("M")
        contribution_dates = price_data.groupby("YearMonth")["Date"].first().values
    
    contribution_dates = pd.to_datetime(contribution_dates)
    
    # Run simulation
    shares_owned = 0
    total_contributions = 0
    timeline_data = []
    
    for i, date in enumerate(contribution_dates):
        # Get price on this date
        price_row = price_data[price_data["Date"] == date]
        if len(price_row) == 0:
            # Find nearest date
            idx = price_data["Date"].searchsorted(date)
            if idx >= len(price_data):
                idx = len(price_data) - 1
            price_row = price_data.iloc[[idx]]
        
        price = price_row[price_col].values[0]
        
        # Determine contribution amount
        if i == 0:
            contribution = initial_investment
        else:
            contribution = recurring_amount
        
        # Buy shares
        new_shares = contribution / price
        shares_owned += new_shares
        total_contributions += contribution
        
        # Calculate current portfolio value
        portfolio_value = shares_owned * price
        gain = portfolio_value - total_contributions
        return_pct = (gain / total_contributions * 100) if total_contributions > 0 else 0
        
        timeline_data.append({
            "date": pd.to_datetime(date),
            "price": price,
            "contribution": contribution,
            "shares_bought": new_shares,
            "total_shares": shares_owned,
            "cumulative_invested": total_contributions,
            "portfolio_value": portfolio_value,
            "gain": gain,
            "return_pct": return_pct
        })
    
    # Add final value at end date (even if no contribution)
    final_price_row = price_data[price_data["Date"] == price_data["Date"].max()]
    final_price = final_price_row[price_col].values[0]
    final_value = shares_owned * final_price
    final_gain = final_value - total_contributions
    final_return_pct = (final_gain / total_contributions * 100) if total_contributions > 0 else 0
    
    # Update last entry or add new one
    if len(timeline_data) > 0:
        last_date = timeline_data[-1]["date"]
        if last_date != price_data["Date"].max():
            timeline_data.append({
                "date": price_data["Date"].max(),
                "price": final_price,
                "contribution": 0,
                "shares_bought": 0,
                "total_shares": shares_owned,
                "cumulative_invested": total_contributions,
                "portfolio_value": final_value,
                "gain": final_gain,
                "return_pct": final_return_pct
            })
    
    timeline_df = pd.DataFrame(timeline_data)
    
    # Calculate yearly breakdown
    yearly_data = []
    timeline_df["Year"] = pd.to_datetime(timeline_df["date"]).dt.year
    
    years_in_data = sorted(timeline_df["Year"].unique())
    
    for i, year in enumerate(years_in_data):
        year_df = timeline_df[timeline_df["Year"] == year]
        
        if i == 0:
            start_value = 0
        else:
            prev_year_df = timeline_df[timeline_df["Year"] == years_in_data[i-1]]
            start_value = prev_year_df.iloc[-1]["portfolio_value"]
        
        year_contributions = year_df["contribution"].sum()
        end_value = year_df.iloc[-1]["portfolio_value"]
        cumulative_invested = year_df.iloc[-1]["cumulative_invested"]
        
        growth = end_value - start_value - year_contributions
        cumulative_gain = end_value - cumulative_invested
        
        yearly_data.append({
            "Year": year,
            "Start Value": start_value,
            "Contributions": year_contributions,
            "Growth": growth,
            "End Value": end_value,
            "Total Invested": cumulative_invested,
            "Total Gain": cumulative_gain,
            "Return %": (cumulative_gain / cumulative_invested * 100) if cumulative_invested > 0 else 0
        })
    
    yearly_df = pd.DataFrame(yearly_data)
    
    # Calculate final metrics
    actual_start = pd.to_datetime(timeline_df.iloc[0]["date"])
    actual_end = pd.to_datetime(timeline_df.iloc[-1]["date"])
    years = (actual_end - actual_start).days / 365.25
    
    # Calculate annualized return (approximate)
    if years > 0 and total_contributions > 0:
        # Use a simplified CAGR-like calculation
        annualized_return = ((final_value / total_contributions) ** (1 / years) - 1) * 100
    else:
        annualized_return = 0
    
    return SimulationResult(
        mode="backtest",
        ticker=ticker,
        initial_investment=initial_investment,
        recurring_amount=recurring_amount,
        frequency=frequency,
        start_date=actual_start.to_pydatetime(),
        end_date=actual_end.to_pydatetime(),
        years=years,
        total_invested=total_contributions,
        final_value=final_value,
        total_gain=final_gain,
        total_return_pct=final_return_pct,
        annualized_return_pct=annualized_return,
        assumed_annual_return=None,
        timeline=timeline_df,
        yearly_breakdown=yearly_df
    )


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def calculate_future_value_table(
    initial_investment: float,
    recurring_amount: float,
    frequency: str,
    annual_return_pct: float,
    milestones: List[int] = [5, 10, 15, 20, 25, 30]
) -> pd.DataFrame:
    """
    Calculate portfolio value at different time milestones.
    
    Useful for showing "Your portfolio at 5, 10, 20, 30 years" summary.
    
    Args:
        initial_investment: Starting amount
        recurring_amount: Periodic contribution
        frequency: Contribution frequency
        annual_return_pct: Expected annual return
        milestones: Years to calculate
    
    Returns:
        DataFrame with milestone projections
    """
    results = []
    
    for years in milestones:
        projection = project_investment(
            initial_investment=initial_investment,
            recurring_amount=recurring_amount,
            frequency=frequency,
            annual_return_pct=annual_return_pct,
            years=years
        )
        
        results.append({
            "Years": years,
            "Total Invested": projection.total_invested,
            "Portfolio Value": projection.final_value,
            "Total Gain": projection.total_gain,
            "Return %": projection.total_return_pct
        })
    
    return pd.DataFrame(results)


def compare_return_scenarios(
    initial_investment: float,
    recurring_amount: float,
    frequency: str,
    years: int,
    return_rates: List[float] = [6, 8, 10, 12]
) -> pd.DataFrame:
    """
    Compare outcomes at different return rate assumptions.
    
    Useful for showing optimistic vs pessimistic scenarios.
    
    Args:
        initial_investment: Starting amount
        recurring_amount: Periodic contribution
        frequency: Contribution frequency
        years: Investment horizon
        return_rates: List of annual return percentages to compare
    
    Returns:
        DataFrame comparing scenarios
    """
    results = []
    
    for rate in return_rates:
        projection = project_investment(
            initial_investment=initial_investment,
            recurring_amount=recurring_amount,
            frequency=frequency,
            annual_return_pct=rate,
            years=years
        )
        
        results.append({
            "Annual Return": f"{rate}%",
            "Total Invested": projection.total_invested,
            "Portfolio Value": projection.final_value,
            "Total Gain": projection.total_gain,
            "Gain Multiple": projection.final_value / projection.total_invested if projection.total_invested > 0 else 0
        })
    
    return pd.DataFrame(results)


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("SIMULATION ENGINE TEST")
    print("=" * 60)
    
    # Test 1: Future Projection
    print("\n📈 Test 1: Future Projection")
    print("-" * 40)
    
    result = project_investment(
        initial_investment=10000,
        recurring_amount=500,
        frequency="monthly",
        annual_return_pct=10,
        years=20
    )
    
    print(f"Initial: ${result.initial_investment:,.0f}")
    print(f"Monthly: ${result.recurring_amount:,.0f}")
    print(f"Years: {result.years}")
    print(f"Assumed Return: {result.assumed_annual_return}%")
    print(f"Total Invested: ${result.total_invested:,.0f}")
    print(f"Final Value: ${result.final_value:,.0f}")
    print(f"Total Gain: ${result.total_gain:,.0f}")
    print(f"Total Return: {result.total_return_pct:.1f}%")
    
    print("\nYearly Breakdown (first 5 years):")
    print(result.yearly_breakdown.head().to_string(index=False))
    
    # Test 2: Milestone Table
    print("\n📊 Test 2: Milestone Projections")
    print("-" * 40)
    
    milestones = calculate_future_value_table(
        initial_investment=10000,
        recurring_amount=500,
        frequency="monthly",
        annual_return_pct=10
    )
    print(milestones.to_string(index=False))
    
    # Test 3: Scenario Comparison
    print("\n🔄 Test 3: Return Rate Scenarios (20 years)")
    print("-" * 40)
    
    scenarios = compare_return_scenarios(
        initial_investment=10000,
        recurring_amount=500,
        frequency="monthly",
        years=20
    )
    print(scenarios.to_string(index=False))
    
    # Test 4: Backtest (if data available)
    print("\n📜 Test 4: Historical Backtest")
    print("-" * 40)
    
    try:
        from step1_data_fetcher import fetch_asset_data
        
        print("Fetching VOO data...")
        data = fetch_asset_data(["VOO"])
        
        if "VOO" in data and data["VOO"] is not None:
            # Get price data - fetcher returns 'prices' not 'history'
            asset_data = data["VOO"]
            if "prices" in asset_data:
                price_df = asset_data["prices"]
            elif "history" in asset_data:
                price_df = asset_data["history"]
            else:
                price_df = None
            
            if price_df is not None:
                result = backtest_investment(
                    price_data=price_df,
                    ticker="VOO",
                    initial_investment=10000,
                    recurring_amount=500,
                    frequency="monthly"
                )
                
                print(f"Ticker: {result.ticker}")
                print(f"Period: {result.start_date.strftime('%Y-%m-%d')} to {result.end_date.strftime('%Y-%m-%d')}")
                print(f"Years: {result.years:.1f}")
                print(f"Total Invested: ${result.total_invested:,.0f}")
                print(f"Final Value: ${result.final_value:,.0f}")
                print(f"Total Gain: ${result.total_gain:,.0f}")
                print(f"Total Return: {result.total_return_pct:.1f}%")
                print(f"Annualized: {result.annualized_return_pct:.1f}%")
            else:
                print("Could not find price data in fetched data")
        else:
            print("Could not fetch VOO data")
    
    except ImportError:
        print("(Skipping backtest - data fetcher not available)")
    except Exception as e:
        print(f"(Backtest error: {e})")
    
    print("\n" + "=" * 60)
    print("All tests complete!")
    print("=" * 60)
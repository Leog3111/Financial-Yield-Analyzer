"""
Financial Yield Analyzer - Step 2: Calculation Engine
======================================================
This module performs deep analysis on historical price data:
- Total Return CAGR (since inception)
- Rolling Window Analysis (5-year and 10-year)
- Best & Worst Period Identification
- Reliability Score (volatility-adjusted)

Usage:
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_asset, analyze_all_assets
    
    data = fetch_asset_data(['SCHD', 'O', 'VTI'])
    results = analyze_all_assets(data)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass


# =============================================================================
# DATA CLASSES FOR CLEAN RESULTS
# =============================================================================

@dataclass
class RollingWindowResult:
    """Results from a single rolling window analysis."""
    window_years: int
    total_windows: int
    avg_annualized_return: float
    median_annualized_return: float
    std_dev: float
    positive_periods_pct: float
    best_period_start: datetime
    best_period_end: datetime
    best_period_return: float
    worst_period_start: datetime
    worst_period_end: datetime
    worst_period_return: float


@dataclass
class AssetAnalysis:
    """Complete analysis results for a single asset."""
    ticker: str
    name: str
    inception_date: datetime
    latest_date: datetime
    years_analyzed: float
    
    # Core metrics
    total_return_pct: float          # Total % return since inception
    cagr_pct: float                  # Compound Annual Growth Rate
    
    # Volatility metrics
    annual_volatility_pct: float     # Annualized standard deviation
    max_drawdown_pct: float          # Maximum peak-to-trough decline
    max_drawdown_start: datetime
    max_drawdown_end: datetime
    
    # Rolling analysis
    rolling_5yr: Optional[RollingWindowResult]
    rolling_10yr: Optional[RollingWindowResult]
    
    # Reliability Score (higher = more consistent)
    reliability_score: float
    reliability_grade: str           # A, B, C, D, F


# =============================================================================
# CORE CALCULATION FUNCTIONS
# =============================================================================

def calculate_cagr(start_value: float, end_value: float, years: float) -> float:
    """
    Calculate Compound Annual Growth Rate.
    
    Formula: CAGR = (End/Start)^(1/years) - 1
    """
    if start_value <= 0 or years <= 0:
        return 0.0
    return (end_value / start_value) ** (1 / years) - 1


def calculate_total_return(start_value: float, end_value: float) -> float:
    """Calculate simple total return percentage."""
    if start_value <= 0:
        return 0.0
    return (end_value / start_value - 1) * 100


def calculate_annual_volatility(prices: pd.Series) -> float:
    """
    Calculate annualized volatility (standard deviation of returns).
    
    Uses daily returns, then annualizes by multiplying by sqrt(252).
    252 = typical trading days per year.
    """
    daily_returns = prices.pct_change().dropna()
    if len(daily_returns) < 2:
        return 0.0
    return daily_returns.std() * np.sqrt(252) * 100  # As percentage


def calculate_max_drawdown(prices: pd.Series) -> tuple:
    """
    Calculate maximum drawdown (largest peak-to-trough decline).
    
    Returns:
        (max_drawdown_pct, peak_date, trough_date)
    """
    # Calculate running maximum
    running_max = prices.cummax()
    
    # Calculate drawdown at each point
    drawdown = (prices - running_max) / running_max
    
    # Find the maximum drawdown
    max_dd = drawdown.min()
    max_dd_end_idx = drawdown.idxmin()
    
    # Find when the peak occurred (before the trough)
    peak_prices = prices[:max_dd_end_idx]
    max_dd_start_idx = peak_prices.idxmax()
    
    return (max_dd * 100, max_dd_start_idx, max_dd_end_idx)


def calculate_rolling_returns(prices: pd.Series, window_years: int) -> Optional[RollingWindowResult]:
    """
    Calculate rolling window returns and identify best/worst periods.
    
    Args:
        prices: Series of adjusted close prices with datetime index
        window_years: Number of years for each rolling window (e.g., 5 or 10)
    
    Returns:
        RollingWindowResult with comprehensive statistics, or None if insufficient data
    """
    trading_days_per_year = 252
    window_days = window_years * trading_days_per_year
    
    # Check if we have enough data
    if len(prices) < window_days:
        return None
    
    # Calculate rolling returns
    rolling_returns = []
    dates = prices.index
    
    for i in range(len(prices) - window_days):
        start_date = dates[i]
        end_date = dates[i + window_days]
        start_price = prices.iloc[i]
        end_price = prices.iloc[i + window_days]
        
        # Calculate annualized return for this window
        total_return = end_price / start_price
        annualized = (total_return ** (1 / window_years) - 1) * 100
        
        rolling_returns.append({
            'start_date': start_date,
            'end_date': end_date,
            'annualized_return': annualized
        })
    
    if not rolling_returns:
        return None
    
    df = pd.DataFrame(rolling_returns)
    
    # Find best and worst periods
    best_idx = df['annualized_return'].idxmax()
    worst_idx = df['annualized_return'].idxmin()
    
    best_row = df.loc[best_idx]
    worst_row = df.loc[worst_idx]
    
    # Calculate statistics
    returns = df['annualized_return']
    positive_count = (returns > 0).sum()
    
    return RollingWindowResult(
        window_years=window_years,
        total_windows=len(df),
        avg_annualized_return=round(returns.mean(), 2),
        median_annualized_return=round(returns.median(), 2),
        std_dev=round(returns.std(), 2),
        positive_periods_pct=round((positive_count / len(df)) * 100, 1),
        best_period_start=best_row['start_date'],
        best_period_end=best_row['end_date'],
        best_period_return=round(best_row['annualized_return'], 2),
        worst_period_start=worst_row['start_date'],
        worst_period_end=worst_row['end_date'],
        worst_period_return=round(worst_row['annualized_return'], 2)
    )


def calculate_reliability_score(cagr: float, volatility: float, max_drawdown: float,
                                 positive_5yr_pct: Optional[float] = None) -> tuple:
    """
    Calculate a Reliability Score (0-100) based on risk-adjusted metrics.
    
    Components:
        1. Sharpe-like ratio: CAGR / Volatility (40% weight)
        2. Drawdown penalty: Smaller drawdowns = higher score (30% weight)
        3. Consistency: % of positive rolling periods (30% weight)
    
    Returns:
        (score, grade)
    """
    # Component 1: Risk-adjusted return (Sharpe-like)
    # Scale: 0.5 ratio = 25 points, 1.0 ratio = 50 points, 1.5+ = 75 points
    if volatility > 0:
        sharpe_like = cagr / volatility
        sharpe_score = min(75, max(0, sharpe_like * 50))
    else:
        sharpe_score = 0
    
    # Component 2: Drawdown penalty
    # -10% drawdown = 90 points, -30% = 70 points, -50% = 50 points
    drawdown_score = max(0, 100 + max_drawdown)  # max_drawdown is negative
    drawdown_score = min(100, drawdown_score)
    
    # Component 3: Consistency (if available)
    if positive_5yr_pct is not None:
        consistency_score = positive_5yr_pct
    else:
        consistency_score = 50  # Default neutral
    
    # Weighted combination
    final_score = (sharpe_score * 0.40) + (drawdown_score * 0.30) + (consistency_score * 0.30)
    final_score = round(min(100, max(0, final_score)), 1)
    
    # Assign grade
    if final_score >= 80:
        grade = 'A'
    elif final_score >= 65:
        grade = 'B'
    elif final_score >= 50:
        grade = 'C'
    elif final_score >= 35:
        grade = 'D'
    else:
        grade = 'F'
    
    return (final_score, grade)


# =============================================================================
# MAIN ANALYSIS FUNCTION
# =============================================================================

def analyze_asset(asset_data: dict) -> AssetAnalysis:
    """
    Perform complete analysis on a single asset.
    
    Args:
        asset_data: Dictionary from fetch_single_asset() containing:
            - 'prices': DataFrame with 'adj_close' column
            - 'ticker', 'name', 'inception_date', 'latest_date', etc.
    
    Returns:
        AssetAnalysis dataclass with all computed metrics
    """
    ticker = asset_data['ticker']
    name = asset_data['name']
    prices = asset_data['prices']['adj_close']
    inception = asset_data['inception_date']
    latest = asset_data['latest_date']
    years = asset_data['years_of_data']
    
    # Core metrics
    start_price = prices.iloc[0]
    end_price = prices.iloc[-1]
    
    total_return = calculate_total_return(start_price, end_price)
    cagr = calculate_cagr(start_price, end_price, years) * 100
    
    # Volatility metrics
    volatility = calculate_annual_volatility(prices)
    max_dd, dd_start, dd_end = calculate_max_drawdown(prices)
    
    # Rolling analysis
    rolling_5yr = calculate_rolling_returns(prices, 5)
    rolling_10yr = calculate_rolling_returns(prices, 10)
    
    # Reliability score
    positive_5yr = rolling_5yr.positive_periods_pct if rolling_5yr else None
    reliability, grade = calculate_reliability_score(cagr, volatility, max_dd, positive_5yr)
    
    return AssetAnalysis(
        ticker=ticker,
        name=name,
        inception_date=inception,
        latest_date=latest,
        years_analyzed=round(years, 2),
        total_return_pct=round(total_return, 2),
        cagr_pct=round(cagr, 2),
        annual_volatility_pct=round(volatility, 2),
        max_drawdown_pct=round(max_dd, 2),
        max_drawdown_start=dd_start,
        max_drawdown_end=dd_end,
        rolling_5yr=rolling_5yr,
        rolling_10yr=rolling_10yr,
        reliability_score=reliability,
        reliability_grade=grade
    )


def analyze_all_assets(data: dict) -> dict:
    """
    Analyze all assets in the data dictionary.
    
    Args:
        data: Dictionary from fetch_asset_data()
    
    Returns:
        Dictionary with ticker symbols as keys and AssetAnalysis objects as values
    """
    print("\n" + "=" * 70)
    print("CALCULATION ENGINE - Analyzing Assets")
    print("=" * 70)
    
    results = {}
    
    for ticker, asset_data in data.items():
        print(f"  Analyzing {ticker}...", end=" ")
        try:
            analysis = analyze_asset(asset_data)
            results[ticker] = analysis
            print(f"✅ CAGR: {analysis.cagr_pct:+.2f}% | "
                  f"Reliability: {analysis.reliability_score} ({analysis.reliability_grade})")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
    
    print("=" * 70)
    return results


# =============================================================================
# REPORT GENERATION
# =============================================================================

def print_detailed_report(results: dict):
    """Print a comprehensive report for all analyzed assets."""
    
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " FINANCIAL YIELD ANALYZER - DETAILED REPORT ".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    for ticker, analysis in results.items():
        print(f"\n{'─' * 80}")
        print(f"  {ticker} - {analysis.name[:50]}")
        print(f"{'─' * 80}")
        
        # Basic info
        print(f"\n  📅 PERIOD ANALYZED")
        print(f"     From: {analysis.inception_date.strftime('%Y-%m-%d')} "
              f"To: {analysis.latest_date.strftime('%Y-%m-%d')} "
              f"({analysis.years_analyzed} years)")
        
        # Core returns
        print(f"\n  📈 RETURNS")
        print(f"     Total Return:    {analysis.total_return_pct:>+10.2f}%")
        print(f"     CAGR:            {analysis.cagr_pct:>+10.2f}%")
        
        # Risk metrics
        print(f"\n  ⚠️  RISK METRICS")
        print(f"     Annual Volatility: {analysis.annual_volatility_pct:>8.2f}%")
        print(f"     Maximum Drawdown:  {analysis.max_drawdown_pct:>8.2f}%")
        print(f"     Drawdown Period:   {analysis.max_drawdown_start.strftime('%Y-%m-%d')} "
              f"→ {analysis.max_drawdown_end.strftime('%Y-%m-%d')}")
        
        # Rolling 5-year analysis
        if analysis.rolling_5yr:
            r5 = analysis.rolling_5yr
            print(f"\n  🔄 ROLLING 5-YEAR ANALYSIS ({r5.total_windows:,} windows)")
            print(f"     Average Return:    {r5.avg_annualized_return:>+8.2f}%/yr")
            print(f"     Median Return:     {r5.median_annualized_return:>+8.2f}%/yr")
            print(f"     Std Deviation:     {r5.std_dev:>8.2f}%")
            print(f"     Positive Periods:  {r5.positive_periods_pct:>8.1f}%")
            print(f"     ✅ BEST:  {r5.best_period_return:>+6.2f}%/yr "
                  f"({r5.best_period_start.strftime('%Y-%m-%d')} → "
                  f"{r5.best_period_end.strftime('%Y-%m-%d')})")
            print(f"     ❌ WORST: {r5.worst_period_return:>+6.2f}%/yr "
                  f"({r5.worst_period_start.strftime('%Y-%m-%d')} → "
                  f"{r5.worst_period_end.strftime('%Y-%m-%d')})")
        else:
            print(f"\n  🔄 ROLLING 5-YEAR ANALYSIS")
            print(f"     ⚠️  Insufficient data (need 5+ years)")
        
        # Rolling 10-year analysis
        if analysis.rolling_10yr:
            r10 = analysis.rolling_10yr
            print(f"\n  🔄 ROLLING 10-YEAR ANALYSIS ({r10.total_windows:,} windows)")
            print(f"     Average Return:    {r10.avg_annualized_return:>+8.2f}%/yr")
            print(f"     Median Return:     {r10.median_annualized_return:>+8.2f}%/yr")
            print(f"     Std Deviation:     {r10.std_dev:>8.2f}%")
            print(f"     Positive Periods:  {r10.positive_periods_pct:>8.1f}%")
            print(f"     ✅ BEST:  {r10.best_period_return:>+6.2f}%/yr "
                  f"({r10.best_period_start.strftime('%Y-%m-%d')} → "
                  f"{r10.best_period_end.strftime('%Y-%m-%d')})")
            print(f"     ❌ WORST: {r10.worst_period_return:>+6.2f}%/yr "
                  f"({r10.worst_period_start.strftime('%Y-%m-%d')} → "
                  f"{r10.worst_period_end.strftime('%Y-%m-%d')})")
        else:
            print(f"\n  🔄 ROLLING 10-YEAR ANALYSIS")
            print(f"     ⚠️  Insufficient data (need 10+ years)")
        
        # Reliability score
        grade_emoji = {'A': '🏆', 'B': '✅', 'C': '⚡', 'D': '⚠️', 'F': '❌'}
        print(f"\n  📊 RELIABILITY SCORE")
        print(f"     Score: {analysis.reliability_score}/100  "
              f"Grade: {grade_emoji.get(analysis.reliability_grade, '')} {analysis.reliability_grade}")
    
    # Summary comparison table
    print(f"\n\n{'=' * 80}")
    print(" COMPARISON SUMMARY - Ranked by Reliability Score")
    print("=" * 80)
    
    # Sort by reliability score
    sorted_results = sorted(results.values(), key=lambda x: x.reliability_score, reverse=True)
    
    print(f"\n{'Rank':<5} {'Ticker':<8} {'CAGR':>8} {'Volatility':>11} {'Max DD':>9} "
          f"{'Score':>7} {'Grade':>6}")
    print("-" * 60)
    
    for rank, analysis in enumerate(sorted_results, 1):
        print(f"{rank:<5} {analysis.ticker:<8} {analysis.cagr_pct:>+7.2f}% "
              f"{analysis.annual_volatility_pct:>10.2f}% {analysis.max_drawdown_pct:>+8.2f}% "
              f"{analysis.reliability_score:>7.1f} {analysis.reliability_grade:>6}")
    
    print("=" * 80)


def get_summary_dataframe(results: dict) -> pd.DataFrame:
    """Convert results to a pandas DataFrame for further analysis or export."""
    
    rows = []
    for ticker, a in results.items():
        row = {
            'Ticker': ticker,
            'Name': a.name[:40],
            'Years': a.years_analyzed,
            'Total Return %': a.total_return_pct,
            'CAGR %': a.cagr_pct,
            'Volatility %': a.annual_volatility_pct,
            'Max Drawdown %': a.max_drawdown_pct,
            'Reliability Score': a.reliability_score,
            'Grade': a.reliability_grade,
        }
        
        # Add rolling metrics if available
        if a.rolling_5yr:
            row['5yr Avg Return %'] = a.rolling_5yr.avg_annualized_return
            row['5yr Best %'] = a.rolling_5yr.best_period_return
            row['5yr Worst %'] = a.rolling_5yr.worst_period_return
            row['5yr Positive %'] = a.rolling_5yr.positive_periods_pct
        
        if a.rolling_10yr:
            row['10yr Avg Return %'] = a.rolling_10yr.avg_annualized_return
            row['10yr Best %'] = a.rolling_10yr.best_period_return
            row['10yr Worst %'] = a.rolling_10yr.worst_period_return
            row['10yr Positive %'] = a.rolling_10yr.positive_periods_pct
        
        rows.append(row)
    
    df = pd.DataFrame(rows)
    df = df.sort_values('Reliability Score', ascending=False).reset_index(drop=True)
    df.index = df.index + 1  # Start rank at 1
    df.index.name = 'Rank'
    
    return df


# =============================================================================
# TEST BLOCK - Run this file directly to test
# =============================================================================
if __name__ == "__main__":
    # Import the data fetcher
    from step1_data_fetcher import fetch_asset_data
    
    # Test tickers - mix of dividend ETFs, REITs, and growth
    test_tickers = [
        'SCHD',  # Dividend ETF
        'O',     # REIT
        'VTI',   # Total market
        'JEPI',  # Premium income (newer)
        'SMH',   # Semiconductors (volatile)
        'QQQ',   # Nasdaq 100
    ]
    
    # Step 1: Fetch data
    print("\n" + "=" * 70)
    print("STEP 1: FETCHING DATA")
    print("=" * 70)
    data = fetch_asset_data(test_tickers)
    
    # Step 2: Analyze
    results = analyze_all_assets(data)
    
    # Print detailed report
    print_detailed_report(results)
    
    # Show DataFrame summary
    print("\n\nDATAFRAME EXPORT (for CSV/Excel):")
    print("-" * 80)
    summary_df = get_summary_dataframe(results)
    print(summary_df.to_string())
    
    # Optional: Save to CSV
    # summary_df.to_csv('yield_analysis_results.csv')
    # print("\n✅ Results saved to yield_analysis_results.csv")
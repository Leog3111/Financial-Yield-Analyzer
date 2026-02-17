"""
Financial Yield Analyzer - Step 1: Data Fetcher
================================================
This module downloads and cleans historical price and dividend data
for yield-bearing assets (ETFs, REITs) using yfinance.

Usage:
    from step1_data_fetcher import fetch_asset_data
    data = fetch_asset_data(['SCHD', 'O', 'VTI'])
"""

import yfinance as yf
import pandas as pd
from datetime import datetime
from typing import Optional


def fetch_single_asset(ticker: str) -> Optional[dict]:
    """
    Fetch complete historical data for a single ticker.
    
    Returns a dictionary containing:
        - 'prices': DataFrame with Date index and Adj Close
        - 'dividends': Series of dividend payments
        - 'info': Basic asset information
        - 'inception_date': First available trading date
        - 'latest_date': Most recent trading date
        - 'total_days': Number of trading days available
    
    Returns None if the ticker is invalid or data unavailable.
    """
    print(f"  Fetching {ticker}...", end=" ")
    
    try:
        # Create ticker object
        asset = yf.Ticker(ticker)
        
        # Download full price history with adjusted prices
        # 'Adj Close' accounts for dividends AND splits automatically
        hist = asset.history(period="max", auto_adjust=False)
        
        if hist.empty:
            print(f"❌ No data found")
            return None
        
        # Extract and clean price data
        prices = hist[['Adj Close']].copy()
        prices.columns = ['adj_close']
        prices.index = prices.index.tz_localize(None)  # Remove timezone for simplicity
        prices = prices.dropna()
        
        # Extract dividend history
        dividends = asset.dividends
        if not dividends.empty:
            dividends.index = dividends.index.tz_localize(None)
        
        # Get basic info (name, type, etc.)
        try:
            info = asset.info
            asset_name = info.get('longName', info.get('shortName', ticker))
            asset_type = info.get('quoteType', 'Unknown')
        except Exception:
            asset_name = ticker
            asset_type = 'Unknown'
            info = {}
        
        # Calculate key dates
        inception_date = prices.index.min()
        latest_date = prices.index.max()
        total_days = len(prices)
        years_of_data = (latest_date - inception_date).days / 365.25
        
        print(f"✅ {total_days:,} days ({years_of_data:.1f} years) from {inception_date.strftime('%Y-%m-%d')}")
        
        return {
            'ticker': ticker,
            'name': asset_name,
            'type': asset_type,
            'prices': prices,
            'dividends': dividends,
            'info': info,
            'inception_date': inception_date,
            'latest_date': latest_date,
            'total_trading_days': total_days,
            'years_of_data': round(years_of_data, 2)
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return None


def fetch_asset_data(tickers: list) -> dict:
    """
    Fetch historical data for multiple tickers.
    
    Args:
        tickers: List of ticker symbols (e.g., ['SCHD', 'O', 'VTI'])
    
    Returns:
        Dictionary with ticker symbols as keys and data dicts as values.
        Failed tickers are excluded from the result.
    """
    print("=" * 60)
    print("FINANCIAL YIELD ANALYZER - Data Fetcher")
    print("=" * 60)
    print(f"Fetching data for {len(tickers)} assets...")
    print("-" * 60)
    
    results = {}
    failed = []
    
    for ticker in tickers:
        ticker = ticker.upper().strip()
        data = fetch_single_asset(ticker)
        
        if data is not None:
            results[ticker] = data
        else:
            failed.append(ticker)
    
    # Summary report
    print("-" * 60)
    print(f"SUMMARY: {len(results)} successful, {len(failed)} failed")
    
    if failed:
        print(f"Failed tickers: {', '.join(failed)}")
    
    if results:
        print("\nData Overview:")
        print("-" * 60)
        for ticker, data in results.items():
            print(f"  {ticker:6} | {data['name'][:30]:30} | "
                  f"{data['years_of_data']:5.1f} yrs | "
                  f"Type: {data['type']}")
    
    print("=" * 60)
    
    return results


def validate_data_quality(data: dict) -> pd.DataFrame:
    """
    Generate a data quality report for all fetched assets.
    
    Checks for:
        - Minimum data length (need at least 1 year for meaningful analysis)
        - Missing values
        - Dividend history availability
    """
    if not data:
        print("No data to validate.")
        return pd.DataFrame()
    
    quality_report = []
    
    for ticker, asset_data in data.items():
        prices = asset_data['prices']
        dividends = asset_data['dividends']
        
        # Calculate quality metrics
        missing_pct = (prices['adj_close'].isna().sum() / len(prices)) * 100
        has_dividends = len(dividends) > 0
        dividend_count = len(dividends) if has_dividends else 0
        min_years_ok = asset_data['years_of_data'] >= 1.0
        
        quality_report.append({
            'Ticker': ticker,
            'Years of Data': asset_data['years_of_data'],
            'Trading Days': asset_data['total_trading_days'],
            'Missing Data %': round(missing_pct, 2),
            'Has Dividends': '✅' if has_dividends else '❌',
            'Dividend Payments': dividend_count,
            'Min 1 Year': '✅' if min_years_ok else '⚠️',
            'Status': 'Ready' if min_years_ok else 'Insufficient Data'
        })
    
    df = pd.DataFrame(quality_report)
    
    print("\nDATA QUALITY REPORT")
    print("=" * 80)
    print(df.to_string(index=False))
    print("=" * 80)
    
    return df


# =============================================================================
# TEST BLOCK - Run this file directly to test the data fetcher
# =============================================================================
if __name__ == "__main__":
    # Test with a diverse set of yield-bearing assets
    test_tickers = [
        'SCHD',  # Schwab US Dividend Equity ETF
        'O',     # Realty Income REIT
        'VTI',   # Vanguard Total Stock Market ETF
        'JEPI',  # JPMorgan Equity Premium Income ETF (newer)
        'SMH',   # VanEck Semiconductor ETF
        'QQQ',   # Invesco QQQ Trust (Nasdaq 100)
        'FAKE123'  # Invalid ticker to test error handling
    ]
    
    # Fetch all data
    asset_data = fetch_asset_data(test_tickers)
    
    # Validate data quality
    quality_df = validate_data_quality(asset_data)
    
    # Show sample price data for first valid ticker
    if asset_data:
        first_ticker = list(asset_data.keys())[0]
        print(f"\nSample price data for {first_ticker}:")
        print(asset_data[first_ticker]['prices'].head(10))
        print("...")
        print(asset_data[first_ticker]['prices'].tail(5))
        
        # Show dividend info if available
        divs = asset_data[first_ticker]['dividends']
        if len(divs) > 0:
            print(f"\nRecent dividends for {first_ticker}:")
            print(divs.tail(10))
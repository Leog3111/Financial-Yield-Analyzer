"""
Financial Yield Analyzer - Main Script
=======================================
Run this script to analyze your custom list of yield-bearing assets.

Usage:
    1. Edit the TICKERS list below with your desired assets
    2. Adjust filter settings if needed
    3. Run: python main.py

Output:
    - Console report with rankings and recommendations
    - CSV file: yield_analysis_[date].csv
    - Excel file: yield_analysis_[date].xlsx  
    - Chart: yield_comparison_[date].png
"""

from datetime import datetime

# =============================================================================
# 🎯 CONFIGURATION - EDIT THIS SECTION
# =============================================================================

# Your custom ticker list - add or remove as needed
TICKERS = [
    # Dividend ETFs
    'SCHD',   # Schwab US Dividend Equity ETF
    'VYM',    # Vanguard High Dividend Yield ETF
    'DVY',    # iShares Select Dividend ETF
    'HDV',    # iShares Core High Dividend ETF
    'DGRO',   # iShares Core Dividend Growth ETF
    
    # Income-focused ETFs
    'JEPI',   # JPMorgan Equity Premium Income
    'JEPQ',   # JPMorgan Nasdaq Equity Premium Income
    'DIVO',   # Amplify CWP Enhanced Dividend Income
    
    # REITs
    'O',      # Realty Income Corporation
    'MAIN',   # Main Street Capital
    'STAG',   # STAG Industrial
    'NNN',    # NNN REIT (National Retail Properties)
    
    # Broad Market (for comparison)
    'VTI',    # Vanguard Total Stock Market
    'SPY',    # S&P 500 ETF
    'QQQ',    # Nasdaq 100
]

# Filter settings
FILTERS = {
    'min_reliability_score': None,  # Set to 50.0 to filter low-score assets
    'min_grade': None,              # Set to 'B' to keep only A and B grades
    'min_cagr': None,               # Set to 8.0 to filter low-growth assets
    'max_drawdown': None,           # Set to -50.0 to exclude severe drawdowns
}

# Output settings
OUTPUT_PREFIX = 'yield_analysis'    # Base name for output files
SHOW_CHARTS = True                  # Set to False to skip chart display
SAVE_FILES = True                   # Set to False to skip file exports


# =============================================================================
# 🚀 MAIN EXECUTION - NO NEED TO EDIT BELOW
# =============================================================================

def main():
    """Run the complete analysis pipeline."""
    
    # Imports
    from step1_data_fetcher import fetch_asset_data, validate_data_quality
    from step2_calculation_engine import (
        analyze_all_assets, 
        print_detailed_report,
        get_summary_dataframe
    )
    from step3_filter_export import (
        apply_filters,
        export_to_csv,
        export_to_excel,
        create_charts,
        print_investment_recommendations
    )
    
    # Timestamp for file names
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    print("\n")
    print("╔" + "═" * 70 + "╗")
    print("║" + " FINANCIAL YIELD ANALYZER ".center(70) + "║")
    print("║" + f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ".center(70) + "║")
    print("╚" + "═" * 70 + "╝")
    print(f"\n📋 Analyzing {len(TICKERS)} assets: {', '.join(TICKERS[:5])}{'...' if len(TICKERS) > 5 else ''}")
    
    # Step 1: Fetch Data
    print("\n" + "=" * 70)
    print("STEP 1: FETCHING DATA")
    print("=" * 70)
    data = fetch_asset_data(TICKERS)
    
    if not data:
        print("❌ No valid data fetched. Check your ticker symbols.")
        return
    
    # Validate data quality
    validate_data_quality(data)
    
    # Step 2: Analyze
    print("\n" + "=" * 70)
    print("STEP 2: CALCULATING METRICS")
    print("=" * 70)
    results = analyze_all_assets(data)
    
    # Print detailed report
    print_detailed_report(results)
    
    # Step 3: Filter (if any filters are set)
    active_filters = {k: v for k, v in FILTERS.items() if v is not None}
    
    if active_filters:
        filtered_results = apply_filters(
            results,
            min_score=FILTERS['min_reliability_score'],
            min_grade=FILTERS['min_grade'],
            min_cagr=FILTERS['min_cagr'],
            max_drawdown=FILTERS['max_drawdown']
        )
    else:
        filtered_results = results
        print("\n📌 No filters applied - showing all results")
    
    # Print recommendations
    print_investment_recommendations(results)
    
    # Export files
    if SAVE_FILES:
        print("\n" + "=" * 70)
        print("STEP 3: EXPORTING FILES")
        print("=" * 70)
        
        csv_file = f"{OUTPUT_PREFIX}_{timestamp}.csv"
        xlsx_file = f"{OUTPUT_PREFIX}_{timestamp}.xlsx"
        chart_file = f"{OUTPUT_PREFIX}_{timestamp}.png"
        
        export_to_csv(results, csv_file)
        export_to_excel(results, xlsx_file)
        
        # Create charts
        try:
            create_charts(results, save_path=chart_file, show=SHOW_CHARTS)
        except Exception as e:
            print(f"⚠️  Chart creation failed: {e}")
    
    # Final summary
    print("\n")
    print("╔" + "═" * 70 + "╗")
    print("║" + " ANALYSIS COMPLETE ".center(70) + "║")
    print("╚" + "═" * 70 + "╝")
    
    # Quick stats
    grades = [r.reliability_grade for r in results.values()]
    a_count = grades.count('A')
    b_count = grades.count('B')
    c_count = grades.count('C')
    d_count = grades.count('D')
    f_count = grades.count('F')
    
    print(f"\n📊 QUICK STATS:")
    print(f"   Total assets analyzed: {len(results)}")
    print(f"   Grade distribution: A:{a_count} | B:{b_count} | C:{c_count} | D:{d_count} | F:{f_count}")
    
    # Top performer
    best = max(results.values(), key=lambda x: x.reliability_score)
    print(f"\n🏆 TOP PERFORMER: {best.ticker}")
    print(f"   Reliability: {best.reliability_score}/100 ({best.reliability_grade})")
    print(f"   CAGR: {best.cagr_pct:+.2f}%")
    print(f"   Max Drawdown: {best.max_drawdown_pct:.2f}%")
    
    print("\n" + "=" * 70)
    
    return results


# =============================================================================
# QUICK ANALYSIS FUNCTIONS
# =============================================================================

def quick_analyze(tickers: list, show_report: bool = True):
    """
    Quick analysis function for interactive use.
    
    Usage:
        from main import quick_analyze
        results = quick_analyze(['SCHD', 'O', 'VTI'])
    """
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets, print_detailed_report
    from step3_filter_export import print_investment_recommendations
    
    data = fetch_asset_data(tickers)
    results = analyze_all_assets(data)
    
    if show_report:
        print_detailed_report(results)
        print_investment_recommendations(results)
    
    return results


def compare_two(ticker1: str, ticker2: str):
    """
    Quick head-to-head comparison of two assets.
    
    Usage:
        from main import compare_two
        compare_two('SCHD', 'VYM')
    """
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets
    
    data = fetch_asset_data([ticker1, ticker2])
    results = analyze_all_assets(data)
    
    if len(results) < 2:
        print("❌ Could not fetch data for both tickers")
        return
    
    a1 = results[ticker1]
    a2 = results[ticker2]
    
    print("\n" + "=" * 60)
    print(f" HEAD-TO-HEAD: {ticker1} vs {ticker2} ".center(60))
    print("=" * 60)
    
    metrics = [
        ('CAGR', f"{a1.cagr_pct:+.2f}%", f"{a2.cagr_pct:+.2f}%"),
        ('Volatility', f"{a1.annual_volatility_pct:.2f}%", f"{a2.annual_volatility_pct:.2f}%"),
        ('Max Drawdown', f"{a1.max_drawdown_pct:.2f}%", f"{a2.max_drawdown_pct:.2f}%"),
        ('Reliability', f"{a1.reliability_score:.1f} ({a1.reliability_grade})", 
                        f"{a2.reliability_score:.1f} ({a2.reliability_grade})"),
        ('Years of Data', f"{a1.years_analyzed:.1f}", f"{a2.years_analyzed:.1f}"),
    ]
    
    if a1.rolling_5yr and a2.rolling_5yr:
        metrics.append(('5yr Positive %', 
                        f"{a1.rolling_5yr.positive_periods_pct:.1f}%",
                        f"{a2.rolling_5yr.positive_periods_pct:.1f}%"))
    
    print(f"\n{'Metric':<20} {ticker1:>15} {ticker2:>15}")
    print("-" * 52)
    for metric, v1, v2 in metrics:
        print(f"{metric:<20} {v1:>15} {v2:>15}")
    
    # Winner
    print("-" * 52)
    if a1.reliability_score > a2.reliability_score:
        winner = ticker1
    elif a2.reliability_score > a1.reliability_score:
        winner = ticker2
    else:
        winner = "TIE"
    
    print(f"{'WINNER':<20} {winner:>15}")
    print("=" * 60)
    
    return results


def screen_for_dividends(min_years: float = 5.0, min_score: float = 50.0):
    """
    Screen a preset list of popular dividend assets.
    
    Usage:
        from main import screen_for_dividends
        results = screen_for_dividends(min_years=10, min_score=60)
    """
    dividend_tickers = [
        # Dividend ETFs
        'SCHD', 'VYM', 'DVY', 'HDV', 'DGRO', 'VIG', 'SDY', 'SPYD',
        # Income ETFs  
        'JEPI', 'JEPQ', 'DIVO', 'QYLD', 'XYLD',
        # REITs
        'O', 'MAIN', 'STAG', 'NNN', 'WPC', 'VICI',
        # Dividend Aristocrats (individual)
        'JNJ', 'PG', 'KO', 'PEP', 'MMM', 'ABT',
    ]
    
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets
    from step3_filter_export import apply_filters, print_investment_recommendations
    
    print(f"\n🔍 Screening {len(dividend_tickers)} dividend assets...")
    print(f"   Filters: min_years={min_years}, min_score={min_score}")
    
    data = fetch_asset_data(dividend_tickers)
    results = analyze_all_assets(data)
    
    # Filter by years and score
    filtered = {
        ticker: analysis 
        for ticker, analysis in results.items()
        if analysis.years_analyzed >= min_years and analysis.reliability_score >= min_score
    }
    
    print(f"\n✅ {len(filtered)} assets passed the screen:")
    print_investment_recommendations(filtered)
    
    return filtered


# =============================================================================
# RUN
# =============================================================================

if __name__ == "__main__":
    results = main()
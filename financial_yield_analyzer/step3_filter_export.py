"""
Financial Yield Analyzer - Step 3: Filter, Export & Visualization
===================================================================
This module provides:
- Filtering by reliability score or grade
- CSV/Excel export
- Visual charts for comparison
- Summary report generation

Usage:
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets
    from step3_filter_export import filter_by_grade, export_to_excel, create_charts
    
    data = fetch_asset_data(['SCHD', 'O', 'VTI'])
    results = analyze_all_assets(data)
    
    # Filter only A and B grade assets
    filtered = filter_by_grade(results, min_grade='B')
    
    # Export to Excel
    export_to_excel(results, 'my_analysis.xlsx')
    
    # Create comparison charts
    create_charts(results)
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional, List
import os

# Try to import visualization libraries (optional)
try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️  matplotlib not installed. Charts will be disabled.")
    print("   Install with: pip install matplotlib")


# =============================================================================
# FILTERING FUNCTIONS
# =============================================================================

def filter_by_score(results: dict, min_score: float = 50.0) -> dict:
    """
    Filter assets by minimum reliability score.
    
    Args:
        results: Dictionary of AssetAnalysis objects from analyze_all_assets()
        min_score: Minimum reliability score (0-100)
    
    Returns:
        Filtered dictionary containing only assets meeting the threshold
    """
    filtered = {
        ticker: analysis 
        for ticker, analysis in results.items() 
        if analysis.reliability_score >= min_score
    }
    
    removed = len(results) - len(filtered)
    print(f"✅ Filter applied: min_score >= {min_score}")
    print(f"   Kept: {len(filtered)} | Removed: {removed}")
    
    return filtered


def filter_by_grade(results: dict, min_grade: str = 'C') -> dict:
    """
    Filter assets by minimum grade (A, B, C, D, F).
    
    Args:
        results: Dictionary of AssetAnalysis objects
        min_grade: Minimum grade to include ('A' is highest, 'F' is lowest)
    
    Returns:
        Filtered dictionary
    """
    grade_order = {'A': 5, 'B': 4, 'C': 3, 'D': 2, 'F': 1}
    min_grade_value = grade_order.get(min_grade.upper(), 3)
    
    filtered = {
        ticker: analysis 
        for ticker, analysis in results.items() 
        if grade_order.get(analysis.reliability_grade, 0) >= min_grade_value
    }
    
    removed = len(results) - len(filtered)
    print(f"✅ Filter applied: grade >= {min_grade}")
    print(f"   Kept: {len(filtered)} | Removed: {removed}")
    
    return filtered


def filter_by_cagr(results: dict, min_cagr: float = 5.0) -> dict:
    """Filter assets by minimum CAGR percentage."""
    filtered = {
        ticker: analysis 
        for ticker, analysis in results.items() 
        if analysis.cagr_pct >= min_cagr
    }
    
    removed = len(results) - len(filtered)
    print(f"✅ Filter applied: CAGR >= {min_cagr}%")
    print(f"   Kept: {len(filtered)} | Removed: {removed}")
    
    return filtered


def filter_by_max_drawdown(results: dict, max_drawdown: float = -50.0) -> dict:
    """
    Filter assets by maximum acceptable drawdown.
    
    Args:
        max_drawdown: Maximum drawdown to accept (e.g., -30.0 for -30%)
                      More negative values are worse drawdowns.
    """
    filtered = {
        ticker: analysis 
        for ticker, analysis in results.items() 
        if analysis.max_drawdown_pct >= max_drawdown
    }
    
    removed = len(results) - len(filtered)
    print(f"✅ Filter applied: max_drawdown >= {max_drawdown}%")
    print(f"   Kept: {len(filtered)} | Removed: {removed}")
    
    return filtered


def apply_filters(results: dict, 
                  min_score: Optional[float] = None,
                  min_grade: Optional[str] = None,
                  min_cagr: Optional[float] = None,
                  max_drawdown: Optional[float] = None) -> dict:
    """
    Apply multiple filters at once.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        min_score: Minimum reliability score (0-100)
        min_grade: Minimum grade ('A', 'B', 'C', 'D', 'F')
        min_cagr: Minimum CAGR percentage
        max_drawdown: Maximum acceptable drawdown (e.g., -30.0)
    
    Returns:
        Filtered dictionary
    """
    print("\n" + "=" * 60)
    print("APPLYING FILTERS")
    print("=" * 60)
    
    filtered = results.copy()
    
    if min_score is not None:
        filtered = filter_by_score(filtered, min_score)
    
    if min_grade is not None:
        filtered = filter_by_grade(filtered, min_grade)
    
    if min_cagr is not None:
        filtered = filter_by_cagr(filtered, min_cagr)
    
    if max_drawdown is not None:
        filtered = filter_by_max_drawdown(filtered, max_drawdown)
    
    print("-" * 60)
    print(f"FINAL RESULT: {len(filtered)} of {len(results)} assets passed all filters")
    print("=" * 60)
    
    return filtered


# =============================================================================
# EXPORT FUNCTIONS
# =============================================================================

def get_full_dataframe(results: dict) -> pd.DataFrame:
    """
    Create a comprehensive DataFrame with all metrics.
    """
    rows = []
    
    for ticker, a in results.items():
        row = {
            'Ticker': ticker,
            'Name': a.name[:50],
            'Inception': a.inception_date.strftime('%Y-%m-%d'),
            'Years Analyzed': a.years_analyzed,
            'Total Return %': a.total_return_pct,
            'CAGR %': a.cagr_pct,
            'Annual Volatility %': a.annual_volatility_pct,
            'Max Drawdown %': a.max_drawdown_pct,
            'Drawdown Start': a.max_drawdown_start.strftime('%Y-%m-%d'),
            'Drawdown End': a.max_drawdown_end.strftime('%Y-%m-%d'),
            'Reliability Score': a.reliability_score,
            'Grade': a.reliability_grade,
        }
        
        # 5-year rolling metrics
        if a.rolling_5yr:
            row['5yr Avg Return %'] = a.rolling_5yr.avg_annualized_return
            row['5yr Median Return %'] = a.rolling_5yr.median_annualized_return
            row['5yr Std Dev %'] = a.rolling_5yr.std_dev
            row['5yr Positive Windows %'] = a.rolling_5yr.positive_periods_pct
            row['5yr Best Return %'] = a.rolling_5yr.best_period_return
            row['5yr Best Start'] = a.rolling_5yr.best_period_start.strftime('%Y-%m-%d')
            row['5yr Best End'] = a.rolling_5yr.best_period_end.strftime('%Y-%m-%d')
            row['5yr Worst Return %'] = a.rolling_5yr.worst_period_return
            row['5yr Worst Start'] = a.rolling_5yr.worst_period_start.strftime('%Y-%m-%d')
            row['5yr Worst End'] = a.rolling_5yr.worst_period_end.strftime('%Y-%m-%d')
        
        # 10-year rolling metrics
        if a.rolling_10yr:
            row['10yr Avg Return %'] = a.rolling_10yr.avg_annualized_return
            row['10yr Median Return %'] = a.rolling_10yr.median_annualized_return
            row['10yr Std Dev %'] = a.rolling_10yr.std_dev
            row['10yr Positive Windows %'] = a.rolling_10yr.positive_periods_pct
            row['10yr Best Return %'] = a.rolling_10yr.best_period_return
            row['10yr Best Start'] = a.rolling_10yr.best_period_start.strftime('%Y-%m-%d')
            row['10yr Best End'] = a.rolling_10yr.best_period_end.strftime('%Y-%m-%d')
            row['10yr Worst Return %'] = a.rolling_10yr.worst_period_return
            row['10yr Worst Start'] = a.rolling_10yr.worst_period_start.strftime('%Y-%m-%d')
            row['10yr Worst End'] = a.rolling_10yr.worst_period_end.strftime('%Y-%m-%d')
        
        rows.append(row)
    
    df = pd.DataFrame(rows)
    df = df.sort_values('Reliability Score', ascending=False).reset_index(drop=True)
    df.index = df.index + 1
    df.index.name = 'Rank'
    
    return df


def export_to_csv(results: dict, filename: str = 'yield_analysis.csv') -> str:
    """
    Export results to CSV file.
    
    Returns:
        Full path to the created file
    """
    df = get_full_dataframe(results)
    df.to_csv(filename)
    
    full_path = os.path.abspath(filename)
    print(f"✅ Exported to CSV: {full_path}")
    return full_path


def export_to_excel(results: dict, filename: str = 'yield_analysis.xlsx') -> str:
    """
    Export results to Excel file with formatted sheets.
    
    Creates multiple sheets:
        - Summary: Quick comparison view
        - Full Data: All metrics
        - Filtered A-B: Only top-rated assets
    
    Returns:
        Full path to the created file
    """
    try:
        import openpyxl
    except ImportError:
        print("⚠️  openpyxl not installed. Installing...")
        os.system('pip install openpyxl')
        import openpyxl
    
    df_full = get_full_dataframe(results)
    
    # Create summary view
    summary_cols = ['Ticker', 'Name', 'Years Analyzed', 'CAGR %', 
                    'Annual Volatility %', 'Max Drawdown %', 
                    'Reliability Score', 'Grade']
    df_summary = df_full[[c for c in summary_cols if c in df_full.columns]].copy()
    
    # Create A-B filtered view
    df_filtered = df_full[df_full['Grade'].isin(['A', 'B'])].copy()
    
    # Write to Excel with multiple sheets
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df_summary.to_excel(writer, sheet_name='Summary')
        df_full.to_excel(writer, sheet_name='Full Data')
        if len(df_filtered) > 0:
            df_filtered.to_excel(writer, sheet_name='Grade A-B Only')
    
    full_path = os.path.abspath(filename)
    print(f"✅ Exported to Excel: {full_path}")
    print(f"   Sheets created: Summary, Full Data, Grade A-B Only")
    return full_path


# =============================================================================
# VISUALIZATION FUNCTIONS
# =============================================================================

def create_charts(results: dict, save_path: Optional[str] = None, show: bool = True):
    """
    Create comparison charts for all analyzed assets.
    
    Creates:
        1. CAGR vs Volatility scatter plot (risk-return profile)
        2. Reliability score bar chart
        3. Max drawdown comparison
        4. Rolling returns comparison
    
    Args:
        results: Dictionary of AssetAnalysis objects
        save_path: Optional path to save the chart image
        show: Whether to display the chart (set False for automated runs)
    """
    if not MATPLOTLIB_AVAILABLE:
        print("❌ Cannot create charts: matplotlib not installed")
        return
    
    # Extract data for plotting
    tickers = list(results.keys())
    cagrs = [results[t].cagr_pct for t in tickers]
    volatilities = [results[t].annual_volatility_pct for t in tickers]
    scores = [results[t].reliability_score for t in tickers]
    drawdowns = [results[t].max_drawdown_pct for t in tickers]
    grades = [results[t].reliability_grade for t in tickers]
    
    # Color mapping by grade
    grade_colors = {'A': '#2ecc71', 'B': '#3498db', 'C': '#f39c12', 'D': '#e67e22', 'F': '#e74c3c'}
    colors = [grade_colors.get(g, '#95a5a6') for g in grades]
    
    # Create figure with 2x2 subplots
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Financial Yield Analyzer - Asset Comparison', fontsize=14, fontweight='bold')
    
    # Chart 1: CAGR vs Volatility (Risk-Return Profile)
    ax1 = axes[0, 0]
    scatter = ax1.scatter(volatilities, cagrs, c=colors, s=150, alpha=0.7, edgecolors='black')
    for i, ticker in enumerate(tickers):
        ax1.annotate(ticker, (volatilities[i], cagrs[i]), 
                     xytext=(5, 5), textcoords='offset points', fontsize=9, fontweight='bold')
    ax1.set_xlabel('Annual Volatility (%)', fontsize=10)
    ax1.set_ylabel('CAGR (%)', fontsize=10)
    ax1.set_title('Risk-Return Profile', fontsize=11, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
    
    # Chart 2: Reliability Score Bar Chart
    ax2 = axes[0, 1]
    sorted_indices = np.argsort(scores)[::-1]
    sorted_tickers = [tickers[i] for i in sorted_indices]
    sorted_scores = [scores[i] for i in sorted_indices]
    sorted_colors = [colors[i] for i in sorted_indices]
    bars = ax2.barh(sorted_tickers, sorted_scores, color=sorted_colors, edgecolor='black')
    ax2.set_xlabel('Reliability Score', fontsize=10)
    ax2.set_title('Reliability Ranking', fontsize=11, fontweight='bold')
    ax2.set_xlim(0, 100)
    ax2.axvline(x=50, color='orange', linestyle='--', alpha=0.7, label='Pass threshold')
    ax2.axvline(x=65, color='green', linestyle='--', alpha=0.7, label='Good threshold')
    for i, (score, ticker) in enumerate(zip(sorted_scores, sorted_tickers)):
        ax2.text(score + 2, i, f'{score:.1f}', va='center', fontsize=9)
    ax2.legend(loc='lower right', fontsize=8)
    
    # Chart 3: Max Drawdown Comparison
    ax3 = axes[1, 0]
    sorted_dd_indices = np.argsort(drawdowns)[::-1]  # Less negative first
    dd_tickers = [tickers[i] for i in sorted_dd_indices]
    dd_values = [drawdowns[i] for i in sorted_dd_indices]
    dd_colors = [colors[i] for i in sorted_dd_indices]
    bars = ax3.barh(dd_tickers, dd_values, color=dd_colors, edgecolor='black')
    ax3.set_xlabel('Max Drawdown (%)', fontsize=10)
    ax3.set_title('Worst Drawdowns (Less Negative = Better)', fontsize=11, fontweight='bold')
    ax3.axvline(x=-30, color='orange', linestyle='--', alpha=0.7, label='-30% threshold')
    ax3.axvline(x=-50, color='red', linestyle='--', alpha=0.7, label='-50% threshold')
    for i, (dd, ticker) in enumerate(zip(dd_values, dd_tickers)):
        ax3.text(dd - 3, i, f'{dd:.1f}%', va='center', ha='right', fontsize=9)
    ax3.legend(loc='lower left', fontsize=8)
    
    # Chart 4: 5-Year Rolling Return Ranges
    ax4 = axes[1, 1]
    rolling_data = []
    for ticker in tickers:
        r5 = results[ticker].rolling_5yr
        if r5:
            rolling_data.append({
                'ticker': ticker,
                'best': r5.best_period_return,
                'worst': r5.worst_period_return,
                'avg': r5.avg_annualized_return,
                'color': grade_colors.get(results[ticker].reliability_grade, '#95a5a6')
            })
    
    if rolling_data:
        rolling_tickers = [d['ticker'] for d in rolling_data]
        x_pos = np.arange(len(rolling_tickers))
        
        # Plot range bars
        for i, d in enumerate(rolling_data):
            ax4.plot([i, i], [d['worst'], d['best']], color=d['color'], linewidth=3, alpha=0.7)
            ax4.scatter([i], [d['best']], color='green', s=80, zorder=5, marker='^')
            ax4.scatter([i], [d['worst']], color='red', s=80, zorder=5, marker='v')
            ax4.scatter([i], [d['avg']], color='blue', s=100, zorder=6, marker='o')
        
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(rolling_tickers, fontsize=10, fontweight='bold')
        ax4.set_ylabel('Annualized Return (%)', fontsize=10)
        ax4.set_title('5-Year Rolling Return Ranges', fontsize=11, fontweight='bold')
        ax4.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax4.grid(True, alpha=0.3, axis='y')
        
        # Legend
        legend_elements = [
            plt.scatter([], [], c='green', marker='^', s=80, label='Best Period'),
            plt.scatter([], [], c='blue', marker='o', s=100, label='Average'),
            plt.scatter([], [], c='red', marker='v', s=80, label='Worst Period')
        ]
        ax4.legend(handles=legend_elements, loc='lower right', fontsize=8)
    
    # Add grade legend to the figure
    grade_patches = [mpatches.Patch(color=c, label=f'Grade {g}') for g, c in grade_colors.items()]
    fig.legend(handles=grade_patches, loc='lower center', ncol=5, fontsize=9, 
               bbox_to_anchor=(0.5, 0.02))
    
    plt.tight_layout(rect=[0, 0.05, 1, 0.95])
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ Chart saved to: {os.path.abspath(save_path)}")
    
    if show:
        plt.show()
    
    return fig


def create_single_asset_chart(results: dict, ticker: str, 
                               save_path: Optional[str] = None, show: bool = True):
    """
    Create a detailed chart for a single asset.
    """
    if not MATPLOTLIB_AVAILABLE:
        print("❌ Cannot create charts: matplotlib not installed")
        return
    
    if ticker not in results:
        print(f"❌ Ticker {ticker} not found in results")
        return
    
    a = results[ticker]
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle(f'{ticker} - {a.name[:40]}', fontsize=14, fontweight='bold')
    
    # Chart 1: Key metrics summary
    ax1 = axes[0]
    metrics = ['CAGR %', 'Volatility %', 'Max DD %', 'Reliability']
    values = [a.cagr_pct, a.annual_volatility_pct, a.max_drawdown_pct, a.reliability_score]
    colors_list = ['#2ecc71', '#f39c12', '#e74c3c', '#3498db']
    
    bars = ax1.barh(metrics, [abs(v) for v in values], color=colors_list)
    ax1.set_xlabel('Value', fontsize=10)
    ax1.set_title('Key Metrics', fontsize=11, fontweight='bold')
    
    for i, (metric, value) in enumerate(zip(metrics, values)):
        label = f'{value:.1f}%' if '%' in metric else f'{value:.1f}'
        ax1.text(abs(value) + 1, i, label, va='center', fontsize=10, fontweight='bold')
    
    # Chart 2: Rolling window analysis
    ax2 = axes[1]
    
    if a.rolling_5yr and a.rolling_10yr:
        categories = ['5-Year\nBest', '5-Year\nAvg', '5-Year\nWorst', 
                      '10-Year\nBest', '10-Year\nAvg', '10-Year\nWorst']
        values = [a.rolling_5yr.best_period_return, a.rolling_5yr.avg_annualized_return, 
                  a.rolling_5yr.worst_period_return,
                  a.rolling_10yr.best_period_return, a.rolling_10yr.avg_annualized_return,
                  a.rolling_10yr.worst_period_return]
        colors_list = ['#2ecc71', '#3498db', '#e74c3c', '#2ecc71', '#3498db', '#e74c3c']
    elif a.rolling_5yr:
        categories = ['5-Year\nBest', '5-Year\nAvg', '5-Year\nWorst']
        values = [a.rolling_5yr.best_period_return, a.rolling_5yr.avg_annualized_return, 
                  a.rolling_5yr.worst_period_return]
        colors_list = ['#2ecc71', '#3498db', '#e74c3c']
    else:
        categories = []
        values = []
        colors_list = []
    
    if categories:
        bars = ax2.bar(categories, values, color=colors_list, edgecolor='black')
        ax2.set_ylabel('Annualized Return (%)', fontsize=10)
        ax2.set_title('Rolling Window Performance', fontsize=11, fontweight='bold')
        ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax2.grid(True, alpha=0.3, axis='y')
        
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                     f'{value:.1f}%', ha='center', va='bottom' if height >= 0 else 'top',
                     fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"✅ Chart saved to: {os.path.abspath(save_path)}")
    
    if show:
        plt.show()
    
    return fig


# =============================================================================
# SUMMARY REPORT FUNCTION
# =============================================================================

def print_investment_recommendations(results: dict):
    """
    Print actionable investment recommendations based on analysis.
    """
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " INVESTMENT RECOMMENDATIONS ".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    
    # Sort by reliability
    sorted_results = sorted(results.items(), key=lambda x: x[1].reliability_score, reverse=True)
    
    # Top picks (A and B grades)
    top_picks = [(t, a) for t, a in sorted_results if a.reliability_grade in ['A', 'B']]
    
    # Caution picks (C grade)
    caution_picks = [(t, a) for t, a in sorted_results if a.reliability_grade == 'C']
    
    # Avoid picks (D and F grades)
    avoid_picks = [(t, a) for t, a in sorted_results if a.reliability_grade in ['D', 'F']]
    
    # Print recommendations
    print("\n🏆 TOP PICKS (Grade A-B) - Reliable for long-term holding:")
    print("-" * 70)
    if top_picks:
        for ticker, a in top_picks:
            print(f"   ✅ {ticker:6} | Score: {a.reliability_score:5.1f} | "
                  f"CAGR: {a.cagr_pct:+6.2f}% | Max DD: {a.max_drawdown_pct:+6.2f}%")
            if a.rolling_5yr:
                print(f"              └─ 5yr positive periods: {a.rolling_5yr.positive_periods_pct}%")
    else:
        print("   None in this analysis.")
    
    print("\n⚡ MODERATE (Grade C) - Higher volatility, needs monitoring:")
    print("-" * 70)
    if caution_picks:
        for ticker, a in caution_picks:
            print(f"   ⚠️  {ticker:6} | Score: {a.reliability_score:5.1f} | "
                  f"CAGR: {a.cagr_pct:+6.2f}% | Max DD: {a.max_drawdown_pct:+6.2f}%")
    else:
        print("   None in this analysis.")
    
    print("\n❌ CAUTION (Grade D-F) - High volatility, significant risk:")
    print("-" * 70)
    if avoid_picks:
        for ticker, a in avoid_picks:
            print(f"   ⛔ {ticker:6} | Score: {a.reliability_score:5.1f} | "
                  f"CAGR: {a.cagr_pct:+6.2f}% | Max DD: {a.max_drawdown_pct:+6.2f}%")
            if a.rolling_5yr:
                print(f"              └─ Only {a.rolling_5yr.positive_periods_pct}% of 5yr windows were positive")
    else:
        print("   None in this analysis.")
    
    print("\n" + "=" * 78)
    print("⚠️  DISCLAIMER: This analysis is for educational purposes only.")
    print("   Past performance does not guarantee future results.")
    print("   Always consult a financial advisor before making investment decisions.")
    print("=" * 78)


# =============================================================================
# TEST BLOCK
# =============================================================================
if __name__ == "__main__":
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets, print_detailed_report
    
    # Test tickers
    test_tickers = ['SCHD', 'O', 'VTI', 'JEPI', 'SMH', 'QQQ']
    
    print("\n" + "=" * 70)
    print("FINANCIAL YIELD ANALYZER - Full Pipeline Test")
    print("=" * 70)
    
    # Step 1: Fetch
    data = fetch_asset_data(test_tickers)
    
    # Step 2: Analyze
    results = analyze_all_assets(data)
    
    # Step 3: Filter, Export, Visualize
    print("\n" + "=" * 70)
    print("STEP 3: FILTER, EXPORT & VISUALIZE")
    print("=" * 70)
    
    # Apply filters - only keep reliable assets
    filtered = apply_filters(
        results,
        min_score=50.0,       # Minimum reliability score of 50
        max_drawdown=-60.0    # Maximum acceptable drawdown of -60%
    )
    
    # Print recommendations
    print_investment_recommendations(results)
    
    # Export to files
    print("\n📁 EXPORTING FILES...")
    export_to_csv(results, 'yield_analysis_full.csv')
    export_to_excel(results, 'yield_analysis_full.xlsx')
    
    # Create charts (if matplotlib is available)
    if MATPLOTLIB_AVAILABLE:
        print("\n📊 CREATING CHARTS...")
        create_charts(results, save_path='yield_comparison_charts.png', show=True)
    
    print("\n✅ All steps completed successfully!")
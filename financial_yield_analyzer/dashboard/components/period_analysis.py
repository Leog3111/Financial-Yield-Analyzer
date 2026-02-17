"""
Period Analysis Component
=========================
Enhanced display of best/worst performance periods for the Financial Yield Analyzer.

Features:
- Visual cards for best/worst 5-year and 10-year periods
- Full historical performance summary
- Color-coded period indicators
- Inception-to-date performance timeline

This component enhances the detailed asset view with rich period analysis.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import Optional
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def format_date_range(start: datetime, end: datetime) -> str:
    """Format a date range as a readable string."""
    return f"{start.strftime('%b %Y')} → {end.strftime('%b %Y')}"


def get_return_color(return_pct: float) -> str:
    """Get color based on return percentage."""
    if return_pct >= 15:
        return "#2ecc71"  # Bright green
    elif return_pct >= 10:
        return "#27ae60"  # Green
    elif return_pct >= 5:
        return "#3498db"  # Blue
    elif return_pct >= 0:
        return "#f39c12"  # Orange
    elif return_pct >= -5:
        return "#e67e22"  # Dark orange
    else:
        return "#e74c3c"  # Red


def get_period_quality(return_pct: float) -> tuple:
    """Get quality label and emoji based on return."""
    if return_pct >= 15:
        return "Exceptional", "🌟"
    elif return_pct >= 10:
        return "Excellent", "⭐"
    elif return_pct >= 7:
        return "Good", "✅"
    elif return_pct >= 4:
        return "Moderate", "📊"
    elif return_pct >= 0:
        return "Low", "⚠️"
    else:
        return "Negative", "❌"


# =============================================================================
# PERIOD CARD COMPONENTS
# =============================================================================

def render_period_card(
    title: str,
    return_pct: float,
    start_date: datetime,
    end_date: datetime,
    is_best: bool = True,
    show_quality: bool = True
):
    """
    Render a styled card for a performance period.
    
    Args:
        title: Card title (e.g., "Best 5-Year Period")
        return_pct: Annualized return percentage
        start_date: Period start date
        end_date: Period end date
        is_best: True for best periods (green), False for worst (red)
        show_quality: Whether to show quality label
    """
    # Determine colors and styling
    if is_best:
        border_color = "#2ecc71"
        bg_color = "#e8f8f0"
        icon = "🏆"
    else:
        border_color = "#e74c3c"
        bg_color = "#fdf2f2"
        icon = "📉"
    
    return_color = get_return_color(return_pct)
    quality_label, quality_emoji = get_period_quality(return_pct)
    
    # Format the return display
    return_sign = "+" if return_pct >= 0 else ""
    
    # Render the card
    st.markdown(f"""
    <div style="
        border: 2px solid {border_color};
        border-radius: 12px;
        padding: 16px;
        background-color: {bg_color};
        margin-bottom: 12px;
    ">
        <div style="font-weight: bold; font-size: 14px; color: #555; margin-bottom: 8px;">
            {icon} {title}
        </div>
        <div style="font-size: 28px; font-weight: bold; color: {return_color}; margin-bottom: 4px;">
            {return_sign}{return_pct:.2f}%
            <span style="font-size: 14px; font-weight: normal; color: #777;">/year</span>
        </div>
        <div style="font-size: 13px; color: #666; margin-bottom: 4px;">
            📅 {format_date_range(start_date, end_date)}
        </div>
        {"<div style='font-size: 12px; color: #888;'>" + quality_emoji + " " + quality_label + " Returns</div>" if show_quality else ""}
    </div>
    """, unsafe_allow_html=True)


def render_period_comparison_row(
    period_name: str,
    best_return: float,
    best_start: datetime,
    best_end: datetime,
    worst_return: float,
    worst_start: datetime,
    worst_end: datetime
):
    """
    Render a row comparing best and worst periods side by side.
    """
    col1, col2 = st.columns(2)
    
    with col1:
        render_period_card(
            title=f"Best {period_name}",
            return_pct=best_return,
            start_date=best_start,
            end_date=best_end,
            is_best=True
        )
    
    with col2:
        render_period_card(
            title=f"Worst {period_name}",
            return_pct=worst_return,
            start_date=worst_start,
            end_date=worst_end,
            is_best=False
        )


# =============================================================================
# HISTORICAL PERFORMANCE SUMMARY
# =============================================================================

def render_historical_summary(analysis):
    """
    Render a comprehensive historical performance summary.
    
    Args:
        analysis: AssetAnalysis object
    """
    st.markdown("### 📜 Full Historical Performance")
    
    # Calculate additional metrics
    years = analysis.years_analyzed
    total_return = analysis.total_return_pct
    cagr = analysis.cagr_pct
    
    # Determine if this is a good long-term investment
    if cagr >= 10 and analysis.reliability_score >= 60:
        verdict = ("Strong Long-Term Performer", "🌟", "#2ecc71")
    elif cagr >= 7 and analysis.reliability_score >= 50:
        verdict = ("Solid Investment", "✅", "#3498db")
    elif cagr >= 4:
        verdict = ("Moderate Performer", "📊", "#f39c12")
    elif cagr >= 0:
        verdict = ("Below Average", "⚠️", "#e67e22")
    else:
        verdict = ("Poor Performer", "❌", "#e74c3c")
    
    # Main summary card
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 24px;
        color: white;
        margin-bottom: 20px;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
            <div>
                <div style="font-size: 14px; opacity: 0.9; margin-bottom: 4px;">
                    {analysis.inception_date.strftime('%b %d, %Y')} → {analysis.latest_date.strftime('%b %d, %Y')}
                </div>
                <div style="font-size: 32px; font-weight: bold;">
                    {total_return:,.1f}% Total Return
                </div>
                <div style="font-size: 16px; opacity: 0.9;">
                    {cagr:+.2f}% CAGR over {years:.1f} years
                </div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 48px;">{verdict[1]}</div>
                <div style="font-size: 14px; background: rgba(255,255,255,0.2); padding: 4px 12px; border-radius: 20px;">
                    {verdict[0]}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Key milestones
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "📅 Track Record",
            f"{years:.1f} years",
            help="Length of available historical data"
        )
    
    with col2:
        # Calculate what $10,000 would have grown to
        growth_multiple = (1 + total_return / 100)
        final_value = 10000 * growth_multiple
        st.metric(
            "💰 $10K Invested",
            f"${final_value:,.0f}",
            help="What $10,000 invested at inception would be worth today"
        )
    
    with col3:
        st.metric(
            "📊 Volatility",
            f"{analysis.annual_volatility_pct:.1f}%",
            help="Annual price volatility (standard deviation)"
        )
    
    with col4:
        st.metric(
            "📉 Max Drawdown",
            f"{analysis.max_drawdown_pct:.1f}%",
            help=f"Worst decline: {analysis.max_drawdown_start.strftime('%b %Y')} - {analysis.max_drawdown_end.strftime('%b %Y')}"
        )


# =============================================================================
# ROLLING PERIOD ANALYSIS
# =============================================================================

def render_rolling_analysis(analysis):
    """
    Render the rolling period analysis with best/worst periods.
    
    Args:
        analysis: AssetAnalysis object
    """
    st.markdown("### 🔄 Rolling Period Analysis")
    
    st.markdown("""
    <div style="background-color: #f0f2f6; padding: 12px; border-radius: 8px; margin-bottom: 16px; font-size: 14px;">
        💡 <strong>What is rolling analysis?</strong> We calculate returns for every possible 5-year and 10-year 
        window in the asset's history. This shows how the investment performed regardless of when you bought in.
    </div>
    """, unsafe_allow_html=True)
    
    # 5-Year Analysis
    if analysis.rolling_5yr:
        r5 = analysis.rolling_5yr
        
        st.markdown("#### 📊 5-Year Holding Periods")
        
        # Summary stats
        stat_cols = st.columns(4)
        with stat_cols[0]:
            st.metric("Windows Analyzed", f"{r5.total_windows:,}")
        with stat_cols[1]:
            st.metric("Average Return", f"{r5.avg_annualized_return:+.2f}%/yr")
        with stat_cols[2]:
            # Color code the positive percentage
            pos_color = "#2ecc71" if r5.positive_periods_pct >= 90 else "#f39c12" if r5.positive_periods_pct >= 70 else "#e74c3c"
            st.metric("Positive Periods", f"{r5.positive_periods_pct:.1f}%")
        with stat_cols[3]:
            st.metric("Std Deviation", f"{r5.std_dev:.2f}%")
        
        # Best/Worst comparison
        render_period_comparison_row(
            period_name="5-Year Period",
            best_return=r5.best_period_return,
            best_start=r5.best_period_start,
            best_end=r5.best_period_end,
            worst_return=r5.worst_period_return,
            worst_start=r5.worst_period_start,
            worst_end=r5.worst_period_end
        )
        
        # Insight box
        if r5.positive_periods_pct == 100:
            st.success("✅ **100% Success Rate:** Every 5-year period in this asset's history was profitable!")
        elif r5.positive_periods_pct >= 90:
            st.info(f"📊 **Strong Track Record:** {r5.positive_periods_pct:.0f}% of 5-year periods were profitable.")
        elif r5.positive_periods_pct < 80:
            st.warning(f"⚠️ **Mixed Results:** Only {r5.positive_periods_pct:.0f}% of 5-year periods were profitable.")
    else:
        st.info("⏳ **5-Year Analysis Unavailable:** This asset needs at least 5 years of history.")
    
    st.markdown("---")
    
    # 10-Year Analysis
    if analysis.rolling_10yr:
        r10 = analysis.rolling_10yr
        
        st.markdown("#### 📊 10-Year Holding Periods")
        
        # Summary stats
        stat_cols = st.columns(4)
        with stat_cols[0]:
            st.metric("Windows Analyzed", f"{r10.total_windows:,}")
        with stat_cols[1]:
            st.metric("Average Return", f"{r10.avg_annualized_return:+.2f}%/yr")
        with stat_cols[2]:
            st.metric("Positive Periods", f"{r10.positive_periods_pct:.1f}%")
        with stat_cols[3]:
            st.metric("Std Deviation", f"{r10.std_dev:.2f}%")
        
        # Best/Worst comparison
        render_period_comparison_row(
            period_name="10-Year Period",
            best_return=r10.best_period_return,
            best_start=r10.best_period_start,
            best_end=r10.best_period_end,
            worst_return=r10.worst_period_return,
            worst_start=r10.worst_period_start,
            worst_end=r10.worst_period_end
        )
        
        # Insight box
        if r10.positive_periods_pct == 100:
            st.success("✅ **Perfect 10-Year Record:** Every 10-year holding period was profitable!")
        elif r10.positive_periods_pct >= 95:
            st.info(f"📊 **Excellent Long-Term:** {r10.positive_periods_pct:.0f}% of 10-year periods were profitable.")
    else:
        st.info("⏳ **10-Year Analysis Unavailable:** This asset needs at least 10 years of history.")


# =============================================================================
# MAIN RENDER FUNCTION
# =============================================================================

def render_enhanced_asset_detail(analysis, show_historical: bool = True, show_rolling: bool = True):
    """
    Render the complete enhanced asset detail view.
    
    Args:
        analysis: AssetAnalysis object
        show_historical: Whether to show historical summary
        show_rolling: Whether to show rolling analysis
    """
    if show_historical:
        render_historical_summary(analysis)
    
    if show_rolling:
        render_rolling_analysis(analysis)


def render_period_summary_table(results: dict):
    """
    Render a summary table of best/worst periods for all assets.
    
    Args:
        results: Dictionary of AssetAnalysis objects
    """
    st.subheader("📊 Period Performance Summary")
    
    # Build table data
    table_data = []
    
    for ticker, analysis in results.items():
        row = {
            "Ticker": ticker,
            "Years": round(analysis.years_analyzed, 1),
            "CAGR %": round(analysis.cagr_pct, 2),
        }
        
        if analysis.rolling_5yr:
            row["5yr Best %"] = round(analysis.rolling_5yr.best_period_return, 2)
            row["5yr Worst %"] = round(analysis.rolling_5yr.worst_period_return, 2)
            row["5yr Positive"] = f"{analysis.rolling_5yr.positive_periods_pct:.0f}%"
        else:
            row["5yr Best %"] = "N/A"
            row["5yr Worst %"] = "N/A"
            row["5yr Positive"] = "N/A"
        
        if analysis.rolling_10yr:
            row["10yr Best %"] = round(analysis.rolling_10yr.best_period_return, 2)
            row["10yr Worst %"] = round(analysis.rolling_10yr.worst_period_return, 2)
            row["10yr Positive"] = f"{analysis.rolling_10yr.positive_periods_pct:.0f}%"
        else:
            row["10yr Best %"] = "N/A"
            row["10yr Worst %"] = "N/A"
            row["10yr Positive"] = "N/A"
        
        table_data.append(row)
    
    df = pd.DataFrame(table_data)
    df = df.sort_values("CAGR %", ascending=False).reset_index(drop=True)
    
    st.dataframe(df, use_container_width=True, hide_index=True)


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Period Analysis Test", page_icon="📊", layout="wide")
    
    st.title("📊 Period Analysis Component Test")
    
    # Try to load real data for testing
    try:
        from step1_data_fetcher import fetch_asset_data
        from step2_calculation_engine import analyze_all_assets
        
        if st.button("Load Sample Data"):
            with st.spinner("Loading..."):
                data = fetch_asset_data(["SCHD", "VTI", "SPY"])
                results = analyze_all_assets(data)
                st.session_state.test_results = results
        
        if "test_results" in st.session_state:
            for ticker, analysis in st.session_state.test_results.items():
                st.markdown(f"## {ticker}")
                render_enhanced_asset_detail(analysis)
                st.markdown("---")
    
    except ImportError as e:
        st.error(f"Import error: {e}")
        st.info("Run this test from the project root directory.")
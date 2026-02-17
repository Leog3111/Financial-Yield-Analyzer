"""
Results Table Component
=======================
Displays analysis results in a beautifully formatted, color-coded table.

Features:
- Color-coded grades and metrics
- Sortable by any column
- Expandable detail sections
- Responsive design

This component is INDEPENDENT - you can test it by running:
    streamlit run results_table.py
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path
from typing import Optional

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import config
try:
    from dashboard.config import GRADE_COLORS, RELIABILITY_THRESHOLDS, CAGR_THRESHOLDS, DRAWDOWN_THRESHOLDS
except ImportError:
    try:
        from config import GRADE_COLORS, RELIABILITY_THRESHOLDS, CAGR_THRESHOLDS, DRAWDOWN_THRESHOLDS
    except ImportError:
        # Fallback defaults
        GRADE_COLORS = {"A": "#2ecc71", "B": "#3498db", "C": "#f39c12", "D": "#e67e22", "F": "#e74c3c"}
        RELIABILITY_THRESHOLDS = {"excellent": 75, "good": 60, "moderate": 45, "poor": 0}
        CAGR_THRESHOLDS = {"excellent": 12, "good": 8, "moderate": 5, "poor": 0}
        DRAWDOWN_THRESHOLDS = {"excellent": -20, "good": -35, "moderate": -50, "poor": -100}

# Import help tooltips
try:
    from dashboard.components.help_section import get_metric_tooltip, METRIC_DEFINITIONS
    HELP_AVAILABLE = True
except ImportError:
    try:
        from help_section import get_metric_tooltip, METRIC_DEFINITIONS
        HELP_AVAILABLE = True
    except ImportError:
        HELP_AVAILABLE = False
        METRIC_DEFINITIONS = {}

# Import period analysis component
try:
    from dashboard.components.period_analysis import render_enhanced_asset_detail
    PERIOD_ANALYSIS_AVAILABLE = True
except ImportError:
    try:
        from period_analysis import render_enhanced_asset_detail
        PERIOD_ANALYSIS_AVAILABLE = True
    except ImportError:
        PERIOD_ANALYSIS_AVAILABLE = False


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_grade_color(grade: str) -> str:
    """Get the color for a given grade."""
    return GRADE_COLORS.get(grade, "#95a5a6")


def get_grade_emoji(grade: str) -> str:
    """Get emoji for grade."""
    emojis = {"A": "🏆", "B": "✅", "C": "⚡", "D": "⚠️", "F": "❌"}
    return emojis.get(grade, "")


# =============================================================================
# MAIN RESULTS TABLE FUNCTION
# =============================================================================

def render_results_table(results: dict, sort_by: str = "Reliability Score", ascending: bool = False):
    """
    Render the main results table with color coding using Streamlit native components.
    
    Args:
        results: Dictionary of AssetAnalysis objects from step2_calculation_engine
        sort_by: Column to sort by
        ascending: Sort direction
    """
    if not results:
        st.warning("No results to display. Run an analysis first.")
        return
    
    st.subheader("📊 Analysis Results")
    
    # Build the data for the table
    table_data = []
    
    for ticker, analysis in results.items():
        # Get 5yr positive if available
        pos_5yr = analysis.rolling_5yr.positive_periods_pct if analysis.rolling_5yr else None
        
        row = {
            "Rank": 0,  # Will be set after sorting
            "Ticker": ticker,
            "Name": analysis.name[:30] + "..." if len(analysis.name) > 30 else analysis.name,
            "CAGR %": analysis.cagr_pct,
            "Volatility %": analysis.annual_volatility_pct,
            "Max DD %": analysis.max_drawdown_pct,
            "Reliability": analysis.reliability_score,
            "Grade": analysis.reliability_grade,
            "5yr Pos %": pos_5yr,
        }
        table_data.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(table_data)
    
    # Sort options
    col1, col2 = st.columns([3, 1])
    
    with col1:
        sort_options = ["Reliability", "CAGR %", "Volatility %", "Max DD %", "Ticker"]
        sort_by = st.selectbox("Sort by", sort_options, index=0, key="sort_select")
    
    with col2:
        sort_direction = st.selectbox("Order", ["Descending", "Ascending"], key="order_select")
        ascending = sort_direction == "Ascending"
    
    # Apply sorting
    if sort_by in df.columns:
        df = df.sort_values(sort_by, ascending=ascending).reset_index(drop=True)
    
    # Update ranks after sorting
    df["Rank"] = range(1, len(df) + 1)
    
    # Display using Streamlit columns for a custom styled table
    render_styled_table(df, results)


def render_styled_table(df: pd.DataFrame, results: dict):
    """
    Render a styled table using Streamlit native components.
    """
    # Column tooltips - use help_section if available, otherwise fallback
    if HELP_AVAILABLE and METRIC_DEFINITIONS:
        COLUMN_TOOLTIPS = {
            "CAGR": f"{METRIC_DEFINITIONS.get('CAGR', {}).get('short', 'Compound Annual Growth Rate')}\n\n{METRIC_DEFINITIONS.get('CAGR', {}).get('good_value', 'Higher is better')}",
            "Volatility": f"{METRIC_DEFINITIONS.get('Volatility', {}).get('short', 'Annual Volatility')}\n\n{METRIC_DEFINITIONS.get('Volatility', {}).get('good_value', 'Lower is better')}",
            "Max DD": f"{METRIC_DEFINITIONS.get('Max Drawdown', {}).get('short', 'Maximum Drawdown')}\n\n{METRIC_DEFINITIONS.get('Max Drawdown', {}).get('good_value', 'Less negative is better')}",
            "Score": f"{METRIC_DEFINITIONS.get('Reliability Score', {}).get('short', 'Reliability Score')}\n\n{METRIC_DEFINITIONS.get('Reliability Score', {}).get('good_value', 'Higher is better')}",
            "Grade": f"{METRIC_DEFINITIONS.get('Grade', {}).get('short', 'Letter Grade')}\n\n{METRIC_DEFINITIONS.get('Grade', {}).get('good_value', 'A or B recommended')}",
            "5yr+": f"{METRIC_DEFINITIONS.get('5yr Positive %', {}).get('short', '5-Year Positive %')}\n\n{METRIC_DEFINITIONS.get('5yr Positive %', {}).get('good_value', 'Higher is better')}",
        }
    else:
        COLUMN_TOOLTIPS = {
            "CAGR": "Compound Annual Growth Rate - Average yearly return. Higher is better, stock market average is ~7-10%.",
            "Volatility": "Price swing intensity - Lower is more stable. <15% is low, 15-25% is moderate, >25% is high.",
            "Max DD": "Maximum Drawdown - Worst peak-to-trough decline. Less negative is better. -20% is excellent, -50%+ is severe.",
            "Score": "Reliability Score (0-100) - Combined measure of risk-adjusted return, drawdown protection, and consistency.",
            "Grade": "Letter grade based on reliability. A: ≥80 | B: ≥65 | C: ≥50 | D: ≥35 | F: <35",
            "5yr+": "% of 5-year periods that were profitable. 100% means every 5-year window made money.",
        }
    
    # Header row with tooltips
    cols = st.columns([0.5, 1, 2.5, 1.2, 1.2, 1.2, 1, 0.8, 1])
    headers = ["#", "Ticker", "Name", "CAGR", "Volatility", "Max DD", "Score", "Grade", "5yr+"]
    
    for col, header in zip(cols, headers):
        if header in COLUMN_TOOLTIPS:
            # Add help icon with tooltip
            col.markdown(f"**{header}** ℹ️", help=COLUMN_TOOLTIPS[header])
        else:
            col.markdown(f"**{header}**")
    
    st.markdown("---")
    
    # Data rows
    for _, row in df.iterrows():
        cols = st.columns([0.5, 1, 2.5, 1.2, 1.2, 1.2, 1, 0.8, 1])
        
        # Rank
        cols[0].write(f"{int(row['Rank'])}")
        
        # Ticker (bold)
        cols[1].markdown(f"**{row['Ticker']}**")
        
        # Name
        cols[2].caption(row['Name'])
        
        # CAGR with color
        cagr = row['CAGR %']
        cagr_color = get_cagr_color(cagr)
        cols[3].markdown(f"<span style='color:{cagr_color}; font-weight:bold;'>{cagr:+.2f}%</span>", unsafe_allow_html=True)
        
        # Volatility with color
        vol = row['Volatility %']
        vol_color = get_volatility_color(vol)
        cols[4].markdown(f"<span style='color:{vol_color}; font-weight:bold;'>{vol:.2f}%</span>", unsafe_allow_html=True)
        
        # Max Drawdown with color
        dd = row['Max DD %']
        dd_color = get_drawdown_color(dd)
        cols[5].markdown(f"<span style='color:{dd_color}; font-weight:bold;'>{dd:.2f}%</span>", unsafe_allow_html=True)
        
        # Reliability Score with color
        score = row['Reliability']
        score_color = get_reliability_color(score)
        cols[6].markdown(f"<span style='color:{score_color}; font-weight:bold;'>{score:.1f}</span>", unsafe_allow_html=True)
        
        # Grade badge
        grade = row['Grade']
        grade_color = get_grade_color(grade)
        cols[7].markdown(
            f"<span style='background-color:{grade_color}; color:white; padding:2px 8px; "
            f"border-radius:10px; font-weight:bold;'>{grade}</span>",
            unsafe_allow_html=True
        )
        
        # 5yr Positive
        pos_5yr = row['5yr Pos %']
        if pos_5yr is not None:
            pos_color = "#2ecc71" if pos_5yr >= 95 else ("#3498db" if pos_5yr >= 85 else "#f39c12")
            cols[8].markdown(f"<span style='color:{pos_color};'>{pos_5yr:.0f}%</span>", unsafe_allow_html=True)
        else:
            cols[8].caption("N/A")


def get_cagr_color(cagr: float) -> str:
    """Get color based on CAGR percentage."""
    if cagr >= 12:
        return "#2ecc71"  # Green
    elif cagr >= 8:
        return "#3498db"  # Blue
    elif cagr >= 5:
        return "#f39c12"  # Orange
    else:
        return "#e74c3c"  # Red


def get_volatility_color(volatility: float) -> str:
    """Get color for volatility (lower is better)."""
    if volatility <= 15:
        return "#2ecc71"  # Green
    elif volatility <= 20:
        return "#3498db"  # Blue
    elif volatility <= 30:
        return "#f39c12"  # Orange
    else:
        return "#e74c3c"  # Red


def get_drawdown_color(drawdown: float) -> str:
    """Get color for drawdown (less negative is better)."""
    if drawdown >= -25:
        return "#2ecc71"  # Green
    elif drawdown >= -40:
        return "#3498db"  # Blue
    elif drawdown >= -55:
        return "#f39c12"  # Orange
    else:
        return "#e74c3c"  # Red


def get_reliability_color(score: float) -> str:
    """Get color based on reliability score."""
    if score >= 75:
        return "#2ecc71"  # Green
    elif score >= 60:
        return "#3498db"  # Blue
    elif score >= 45:
        return "#f39c12"  # Orange
    else:
        return "#e74c3c"  # Red


# =============================================================================
# DETAILED ASSET VIEW
# =============================================================================

def render_asset_details(results: dict, enhanced: bool = True):
    """
    Render expandable detail cards for each asset.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        enhanced: Use enhanced period analysis view (Phase 2)
    """
    st.subheader("📋 Detailed Asset Analysis")
    
    # Add view mode toggle
    if PERIOD_ANALYSIS_AVAILABLE:
        view_mode = st.radio(
            "View Mode",
            ["📊 Enhanced View", "📝 Compact View"],
            horizontal=True,
            key="detail_view_mode",
            help="Enhanced view shows detailed period analysis with visual cards"
        )
        use_enhanced = view_mode == "📊 Enhanced View"
    else:
        use_enhanced = False
    
    # Sort by reliability score
    sorted_results = sorted(results.items(), key=lambda x: x[1].reliability_score, reverse=True)
    
    for ticker, analysis in sorted_results:
        grade_color = get_grade_color(analysis.reliability_grade)
        grade_emoji = get_grade_emoji(analysis.reliability_grade)
        
        with st.expander(f"{grade_emoji} **{ticker}** — {analysis.name[:40]} | Grade: {analysis.reliability_grade}", expanded=False):
            
            if use_enhanced and PERIOD_ANALYSIS_AVAILABLE:
                # Enhanced view with period analysis
                render_enhanced_asset_detail(analysis)
            else:
                # Compact/fallback view
                render_compact_asset_detail(analysis, grade_color)


def render_compact_asset_detail(analysis, grade_color: str):
    """
    Render the compact (original) asset detail view.
    
    Args:
        analysis: AssetAnalysis object
        grade_color: Hex color for the grade badge
    """
    # Create three columns for metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**📈 Returns**")
        st.metric("Total Return", f"{analysis.total_return_pct:,.1f}%")
        st.metric("CAGR", f"{analysis.cagr_pct:+.2f}%")
        st.metric("Years Analyzed", f"{analysis.years_analyzed:.1f}")
    
    with col2:
        st.markdown("**⚠️ Risk Metrics**")
        st.metric("Volatility", f"{analysis.annual_volatility_pct:.2f}%")
        st.metric("Max Drawdown", f"{analysis.max_drawdown_pct:.2f}%")
        st.caption(f"📅 {analysis.max_drawdown_start.strftime('%Y-%m-%d')} → {analysis.max_drawdown_end.strftime('%Y-%m-%d')}")
    
    with col3:
        st.markdown("**📊 Reliability**")
        st.metric("Score", f"{analysis.reliability_score:.1f}/100")
        st.markdown(
            f"**Grade:** <span style='background-color:{grade_color}; color:white; "
            f"padding:3px 12px; border-radius:12px; font-weight:bold;'>{analysis.reliability_grade}</span>",
            unsafe_allow_html=True
        )
    
    # Rolling analysis section
    st.markdown("---")
    
    r5_col, r10_col = st.columns(2)
    
    with r5_col:
        st.markdown("**🔄 5-Year Rolling Analysis**")
        if analysis.rolling_5yr:
            r5 = analysis.rolling_5yr
            st.write(f"• Average Return: **{r5.avg_annualized_return:+.2f}%**/yr")
            st.write(f"• Positive Periods: **{r5.positive_periods_pct:.1f}%**")
            st.write(f"• Best: **{r5.best_period_return:+.2f}%**/yr")
            st.caption(f"  ({r5.best_period_start.strftime('%Y-%m-%d')} → {r5.best_period_end.strftime('%Y-%m-%d')})")
            st.write(f"• Worst: **{r5.worst_period_return:+.2f}%**/yr")
            st.caption(f"  ({r5.worst_period_start.strftime('%Y-%m-%d')} → {r5.worst_period_end.strftime('%Y-%m-%d')})")
        else:
            st.info("⚠️ Insufficient data (need 5+ years)")
    
    with r10_col:
        st.markdown("**🔄 10-Year Rolling Analysis**")
        if analysis.rolling_10yr:
            r10 = analysis.rolling_10yr
            st.write(f"• Average Return: **{r10.avg_annualized_return:+.2f}%**/yr")
            st.write(f"• Positive Periods: **{r10.positive_periods_pct:.1f}%**")
            st.write(f"• Best: **{r10.best_period_return:+.2f}%**/yr")
            st.caption(f"  ({r10.best_period_start.strftime('%Y-%m-%d')} → {r10.best_period_end.strftime('%Y-%m-%d')})")
            st.write(f"• Worst: **{r10.worst_period_return:+.2f}%**/yr")
            st.caption(f"  ({r10.worst_period_start.strftime('%Y-%m-%d')} → {r10.worst_period_end.strftime('%Y-%m-%d')})")
        else:
            st.info("⚠️ Insufficient data (need 10+ years)")


# =============================================================================
# SUMMARY METRICS BAR
# =============================================================================

def render_summary_metrics(results: dict):
    """
    Render a summary bar with key statistics across all analyzed assets.
    
    Args:
        results: Dictionary of AssetAnalysis objects
    """
    if not results:
        return
    
    # Calculate summary statistics
    grades = [a.reliability_grade for a in results.values()]
    cagrs = [a.cagr_pct for a in results.values()]
    scores = [a.reliability_score for a in results.values()]
    
    a_count = grades.count('A')
    b_count = grades.count('B')
    c_count = grades.count('C')
    d_count = grades.count('D')
    f_count = grades.count('F')
    
    avg_cagr = sum(cagrs) / len(cagrs)
    avg_score = sum(scores) / len(scores)
    
    best_ticker = max(results.items(), key=lambda x: x[1].reliability_score)[0]
    best_cagr_ticker = max(results.items(), key=lambda x: x[1].cagr_pct)[0]
    
    # Display summary cards with tooltips
    st.subheader("📈 Analysis Summary")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Assets Analyzed", 
            len(results),
            help="Total number of tickers successfully analyzed"
        )
    
    with col2:
        st.metric(
            "Avg CAGR", 
            f"{avg_cagr:.2f}%",
            help="Average Compound Annual Growth Rate across all analyzed assets. Stock market historical average is ~7-10%."
        )
    
    with col3:
        st.metric(
            "Avg Reliability", 
            f"{avg_score:.1f}",
            help="Average reliability score (0-100) across all assets. Higher is better. 75+ is excellent, 60-74 is good, below 50 is below average."
        )
    
    with col4:
        st.metric(
            "Top Reliability", 
            best_ticker,
            help="Asset with the highest reliability score - best overall combination of returns, stability, and consistency."
        )
    
    with col5:
        st.metric(
            "Top CAGR", 
            best_cagr_ticker,
            help="Asset with the highest Compound Annual Growth Rate - best historical returns (but check risk metrics too!)."
        )
    
    # Grade distribution with colored boxes
    st.markdown("**Grade Distribution:**")
    
    grade_cols = st.columns(5)
    grade_info = [
        ("A", a_count, "#2ecc71"),
        ("B", b_count, "#3498db"),
        ("C", c_count, "#f39c12"),
        ("D", d_count, "#e67e22"),
        ("F", f_count, "#e74c3c")
    ]
    
    for i, (grade, count, color) in enumerate(grade_info):
        with grade_cols[i]:
            st.markdown(
                f"""<div style='text-align:center; padding:12px; background-color:{color}; 
                    color:white; border-radius:10px; font-weight:bold; font-size:16px;'>
                    {grade}: {count}
                </div>""",
                unsafe_allow_html=True
            )


# =============================================================================
# STANDALONE TEST MODE
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Results Table Test", page_icon="🧪", layout="wide")
    
    st.title("🧪 Results Table Component Test")
    
    # Try to load sample data
    try:
        from step1_data_fetcher import fetch_asset_data
        from step2_calculation_engine import analyze_all_assets
        
        st.markdown("---")
        
        if st.button("Load Sample Data"):
            with st.spinner("Fetching and analyzing sample data..."):
                data = fetch_asset_data(["SCHD", "VYM", "O", "JEPI", "VTI"])
                results = analyze_all_assets(data)
                st.session_state.test_results = results
        
        if "test_results" in st.session_state:
            results = st.session_state.test_results
            
            render_summary_metrics(results)
            st.markdown("---")
            render_results_table(results)
            st.markdown("---")
            render_asset_details(results)
    
    except ImportError as e:
        st.error(f"Import error: {e}")
        st.info("Run this test from the project root directory")
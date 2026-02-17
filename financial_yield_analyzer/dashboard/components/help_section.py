"""
Help Section Component
======================
Educational content, tooltips, and legends for the Financial Yield Analyzer.

Features:
- Metric explanations with examples
- Tooltips for column headers
- Chart legends
- "How It Works" documentation
- Beginner-friendly language

This component provides all help/education content used throughout the dashboard.
"""

import streamlit as st
from typing import Dict, Optional


# =============================================================================
# METRIC DEFINITIONS
# =============================================================================

METRIC_DEFINITIONS = {
    "CAGR": {
        "short": "Compound Annual Growth Rate",
        "definition": "The average yearly growth rate of an investment over a period longer than one year, accounting for compounding.",
        "formula": "CAGR = (Ending Value / Starting Value)^(1/Years) - 1",
        "example": "If you invested $10,000 and it grew to $16,000 over 5 years, your CAGR would be 9.86% per year.",
        "good_value": "Higher is better. Stock market average is ~7-10%.",
        "icon": "📈"
    },
    "Volatility": {
        "short": "Annual Volatility",
        "definition": "A measure of how much an investment's price swings up and down. Higher volatility means more unpredictable price movements.",
        "formula": "Annualized standard deviation of daily returns × √252",
        "example": "A volatility of 20% means the investment typically moves within ±20% of its average return in a year.",
        "good_value": "Lower is better for stability. <15% is low, 15-25% is moderate, >25% is high.",
        "icon": "📊"
    },
    "Max Drawdown": {
        "short": "Maximum Drawdown (Max DD)",
        "definition": "The largest percentage drop from a peak to a trough before a new peak is reached. Shows the worst-case loss you could have experienced.",
        "formula": "(Trough Value - Peak Value) / Peak Value × 100",
        "example": "A -50% max drawdown means at some point, your investment lost half its value from its highest point.",
        "good_value": "Less negative is better. -20% is excellent, -35% is moderate, -50%+ is severe.",
        "icon": "📉"
    },
    "Reliability Score": {
        "short": "Reliability Score (0-100)",
        "definition": "A composite score combining multiple factors to rate how 'reliable' an investment has been historically.",
        "formula": "Score = (Sharpe-like ratio × 40%) + (Drawdown score × 30%) + (Consistency × 30%)",
        "example": "A score of 70 means the investment has good risk-adjusted returns, manageable drawdowns, and consistent positive periods.",
        "good_value": "Higher is better. 75+ is excellent, 60-74 is good, 45-59 is moderate, <45 is poor.",
        "icon": "⭐"
    },
    "Grade": {
        "short": "Letter Grade (A-F)",
        "definition": "A simple letter grade based on the Reliability Score, making it easy to quickly assess investment quality.",
        "formula": "A: ≥80 | B: ≥65 | C: ≥50 | D: ≥35 | F: <35",
        "example": "Grade B means the investment has proven reliable with good risk-adjusted returns.",
        "good_value": "A or B grades are recommended for most investors.",
        "icon": "🎓"
    },
    "5yr Positive %": {
        "short": "5-Year Positive Percentage",
        "definition": "The percentage of all possible 5-year holding periods that resulted in positive returns.",
        "formula": "(Number of positive 5-year windows / Total 5-year windows) × 100",
        "example": "100% means every possible 5-year period in the asset's history made money.",
        "good_value": "Higher is better. 90%+ is excellent, 80%+ is good.",
        "icon": "✅"
    },
    "Total Return": {
        "short": "Total Return Percentage",
        "definition": "The overall percentage gain or loss from the investment's inception to today, including dividends.",
        "formula": "(Current Price - Original Price) / Original Price × 100",
        "example": "A 500% total return means your investment grew to 6× its original value.",
        "good_value": "Higher is better, but consider the time period.",
        "icon": "💰"
    },
    "Years Analyzed": {
        "short": "Years of Data",
        "definition": "How many years of historical data are available for this investment.",
        "formula": "Days of data / 365",
        "example": "15.5 years analyzed means we have data from roughly 15.5 years ago to today.",
        "good_value": "More is better for reliability. 10+ years preferred for rolling analysis.",
        "icon": "📅"
    },
}

GRADE_THRESHOLDS = {
    "A": {"min": 80, "max": 100, "color": "#2ecc71", "description": "Excellent - Top tier reliability and risk-adjusted returns"},
    "B": {"min": 65, "max": 79, "color": "#3498db", "description": "Good - Solid performance with manageable risk"},
    "C": {"min": 50, "max": 64, "color": "#f39c12", "description": "Average - Moderate reliability, higher risk"},
    "D": {"min": 35, "max": 49, "color": "#e67e22", "description": "Below Average - Significant risk factors"},
    "F": {"min": 0, "max": 34, "color": "#e74c3c", "description": "Poor - High risk, low reliability"},
}


# =============================================================================
# TOOLTIP FUNCTIONS
# =============================================================================

def get_metric_tooltip(metric_name: str) -> str:
    """
    Get a short tooltip text for a metric.
    
    Args:
        metric_name: Name of the metric (CAGR, Volatility, etc.)
        
    Returns:
        Short tooltip text
    """
    if metric_name in METRIC_DEFINITIONS:
        defn = METRIC_DEFINITIONS[metric_name]
        return f"{defn['short']}: {defn['definition']}"
    return ""


def get_metric_help_icon(metric_name: str) -> str:
    """
    Get the help icon for a metric.
    
    Args:
        metric_name: Name of the metric
        
    Returns:
        Emoji icon
    """
    if metric_name in METRIC_DEFINITIONS:
        return METRIC_DEFINITIONS[metric_name].get("icon", "ℹ️")
    return "ℹ️"


# =============================================================================
# RENDER FUNCTIONS
# =============================================================================

def render_metric_explanation(metric_name: str, expanded: bool = False):
    """
    Render a detailed explanation box for a single metric.
    
    Args:
        metric_name: Name of the metric to explain
        expanded: Whether to show expanded by default
    """
    if metric_name not in METRIC_DEFINITIONS:
        st.warning(f"Unknown metric: {metric_name}")
        return
    
    defn = METRIC_DEFINITIONS[metric_name]
    
    with st.expander(f"{defn['icon']} What is {metric_name}?", expanded=expanded):
        st.markdown(f"**{defn['short']}**")
        st.markdown(defn['definition'])
        
        st.markdown("**Formula:**")
        st.code(defn['formula'], language=None)
        
        st.markdown("**Example:**")
        st.info(defn['example'])
        
        st.markdown("**What's a good value?**")
        st.success(defn['good_value'])


def render_all_metric_explanations():
    """Render explanations for all metrics."""
    st.subheader("📚 Metric Definitions")
    
    for metric_name in METRIC_DEFINITIONS:
        render_metric_explanation(metric_name)


def render_grade_legend():
    """Render the grade scale legend."""
    st.subheader("🎓 Grade Scale")
    
    st.markdown("Grades are based on the **Reliability Score** and provide a quick way to assess investment quality:")
    
    for grade, info in GRADE_THRESHOLDS.items():
        col1, col2, col3 = st.columns([1, 2, 4])
        
        with col1:
            st.markdown(
                f"<span style='background-color:{info['color']}; color:white; "
                f"padding:5px 15px; border-radius:10px; font-weight:bold; font-size:18px;'>{grade}</span>",
                unsafe_allow_html=True
            )
        
        with col2:
            st.markdown(f"**Score: {info['min']}-{info['max']}**")
        
        with col3:
            st.markdown(info['description'])
        
        st.markdown("")  # Spacing


def render_chart_legend(chart_type: str):
    """
    Render a legend for a specific chart type.
    
    Args:
        chart_type: Type of chart (risk_return, cagr, drawdown, reliability)
    """
    legends = {
        "risk_return": """
        **📈 Risk-Return Chart Legend:**
        - **X-axis (Volatility):** Higher = more price swings (riskier)
        - **Y-axis (CAGR):** Higher = better annual returns
        - **Bubble size:** Larger = higher reliability score
        - **Bubble color:** Grade (Green=A, Blue=B, Orange=C, etc.)
        - **Best quadrant:** Upper-left (high return, low risk)
        - **Worst quadrant:** Lower-right (low return, high risk)
        - **Dashed lines:** Median values for the dataset
        """,
        
        "cagr": """
        **📊 CAGR Comparison Legend:**
        - **Bar length:** Annual growth rate percentage
        - **Bar color:** Grade (Green=A/B, Orange=C, Red=D/F)
        - **Positive values:** Investment grew on average
        - **Negative values:** Investment lost money on average
        """,
        
        "drawdown": """
        **📉 Drawdown Chart Legend:**
        - **Bar length:** Worst peak-to-trough decline (%)
        - **Bar color:** Severity (Green < -25%, Blue < -40%, Orange < -55%, Red > -55%)
        - **Less negative = better:** A -20% drawdown is better than -50%
        - **Dashed lines:** Quality thresholds (-25% good, -50% caution)
        """,
        
        "reliability": """
        **🏆 Reliability Chart Legend:**
        - **Bar length:** Reliability score (0-100)
        - **Bar color:** Grade (based on score thresholds)
        - **Dashed lines:** Grade cutoffs (65 for B, 50 for C)
        - **Higher = more reliable:** Based on risk-adjusted returns
        """,
        
        "radar": """
        **🎯 Radar Chart Legend:**
        - **CAGR Score:** Normalized annual return (higher = better)
        - **Stability Score:** Inverse of volatility (higher = less volatile)
        - **Drawdown Score:** How small the worst drop was (higher = better)
        - **Reliability Score:** Overall quality rating
        - **Consistency Score:** Percentage of positive 5-year periods
        - **Larger area = better overall:** Balanced across all metrics
        """
    }
    
    if chart_type in legends:
        with st.expander("ℹ️ Chart Legend - What am I looking at?", expanded=False):
            st.markdown(legends[chart_type])


def render_quick_help_sidebar():
    """Render a compact help section for the sidebar."""
    with st.expander("❓ Quick Reference"):
        st.markdown("""
        **Key Metrics:**
        - **CAGR:** Average annual growth rate
        - **Volatility:** Price swing intensity
        - **Max DD:** Worst historical drop
        - **Reliability:** Overall quality score (0-100)
        
        **Grades:**
        - 🟢 **A** (80+): Excellent
        - 🔵 **B** (65-79): Good
        - 🟠 **C** (50-64): Average
        - 🟠 **D** (35-49): Below Average
        - 🔴 **F** (<35): Poor
        
        **Color Guide:**
        - Green = Good/Low Risk
        - Blue = Above Average
        - Orange = Moderate/Caution
        - Red = Poor/High Risk
        """)


def render_how_it_works():
    """Render the complete 'How It Works' documentation."""
    st.header("📖 How It Works")
    
    st.markdown("""
    This guide explains how the Financial Yield Analyzer calculates metrics, assigns grades, 
    and helps you evaluate yield-bearing investments like ETFs and REITs.
    """)
    
    # Section 1: Data Sources
    st.subheader("1️⃣ Data Sources")
    st.markdown("""
    **Where does the data come from?**
    
    - **Price data:** Yahoo Finance via the `yfinance` library
    - **Adjusted prices:** Already account for stock splits and dividends
    - **Historical depth:** As far back as the asset's inception
    - **Update frequency:** Real-time when you click "Analyze"
    
    **Limitations:**
    - Data may have minor gaps on non-trading days
    - Very new assets (<1 year) have limited analysis
    - Dividend data depends on Yahoo Finance accuracy
    """)
    
    # Section 2: CAGR Calculation
    st.subheader("2️⃣ CAGR Calculation")
    st.markdown("""
    **Compound Annual Growth Rate (CAGR)** shows how much an investment grew per year on average.
    """)
    
    st.latex(r"CAGR = \left(\frac{Ending\ Value}{Starting\ Value}\right)^{\frac{1}{Years}} - 1")
    
    st.markdown("**Example:**")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Starting Value", "$10,000")
    with col2:
        st.metric("Ending Value", "$25,000")
    with col3:
        st.metric("Time Period", "10 years")
    
    st.markdown("""
    ```
    CAGR = ($25,000 / $10,000)^(1/10) - 1
    CAGR = 2.5^0.1 - 1
    CAGR = 1.096 - 1
    CAGR = 9.6% per year
    ```
    
    This means the investment grew at an average rate of **9.6% per year** over 10 years.
    """)
    
    # Section 3: Volatility
    st.subheader("3️⃣ Volatility Calculation")
    st.markdown("""
    **Volatility** measures how much the price bounces around. We calculate it as:
    
    1. Calculate daily percentage returns
    2. Find the standard deviation of those returns
    3. Multiply by √252 (trading days in a year) to annualize
    
    **What it means:**
    - **10% volatility:** Price typically stays within ±10% of expected return
    - **25% volatility:** Much larger swings, harder to predict
    - **Low volatility** is generally preferred for steady growth
    """)
    
    # Section 4: Max Drawdown
    st.subheader("4️⃣ Maximum Drawdown")
    st.markdown("""
    **Maximum Drawdown** shows the worst drop from a peak to a trough.
    
    **Example:**
    - Asset peaks at $100
    - Falls to $60 (40% drop)
    - Recovers to $90
    - Falls to $70 (22% drop from $90)
    
    **Max Drawdown = -40%** (the largest drop)
    
    This tells you: *"At its worst, you could have seen a 40% loss from your highest point."*
    """)
    
    # Section 5: Rolling Returns
    st.subheader("5️⃣ Rolling Period Analysis")
    st.markdown("""
    **Rolling returns** calculate returns over every possible window of a given length.
    
    **5-Year Rolling Example:**
    - If an asset has 15 years of data
    - We calculate returns for: Year 1-6, Year 2-7, Year 3-8, ... Year 10-15
    - That's 10 different 5-year periods
    
    **What we report:**
    - **Average:** Mean return across all periods
    - **Best:** Highest returning period (with dates)
    - **Worst:** Lowest returning period (with dates)
    - **Positive %:** How many periods made money
    
    **Why it matters:** If 100% of 5-year periods were positive, you would have made money 
    no matter when you invested, as long as you held for 5 years.
    """)
    
    # Section 6: Reliability Score
    st.subheader("6️⃣ Reliability Score Formula")
    st.markdown("""
    The **Reliability Score** (0-100) combines multiple factors:
    """)
    
    st.latex(r"Score = (Sharpe_{like} \times 0.4) + (DD_{score} \times 0.3) + (Consistency \times 0.3)")
    
    st.markdown("""
    **Components:**
    
    | Component | Weight | What it measures |
    |-----------|--------|------------------|
    | Sharpe-like ratio | 40% | Return per unit of risk |
    | Drawdown score | 30% | How small the worst drop was |
    | Consistency | 30% | % of positive 5-year periods |
    
    **Sharpe-like ratio:** CAGR ÷ Volatility (simplified, assumes 0% risk-free rate)
    
    **Drawdown score:** Scaled from 0-100 where -20% drawdown = 80 points, -50% = 50 points
    
    **Consistency:** Directly uses the 5-year positive percentage
    """)
    
    # Section 7: Grade Assignment
    st.subheader("7️⃣ Grade Assignment")
    render_grade_legend()
    
    st.markdown("""
    **Investment Recommendations by Grade:**
    
    - **Grade A:** Consider for core portfolio holdings
    - **Grade B:** Good for diversification, solid long-term options
    - **Grade C:** Acceptable with caution, monitor regularly
    - **Grade D:** Higher risk, only for experienced investors
    - **Grade F:** Generally avoid or use only for speculation
    """)
    
    # Section 8: Limitations
    st.subheader("8️⃣ Important Limitations")
    st.warning("""
    **⚠️ Past performance does not guarantee future results.**
    
    This tool analyzes historical data only. Consider:
    
    - Market conditions change over time
    - Past drawdowns may be exceeded in the future
    - High reliability scores don't prevent losses
    - This is not financial advice
    
    Always do your own research and consider consulting a financial advisor.
    """)


# =============================================================================
# COLUMN HEADER WITH TOOLTIP
# =============================================================================

def column_with_help(column_name: str, metric_key: str) -> str:
    """
    Generate a column header string with help indicator.
    
    Args:
        column_name: Display name for the column
        metric_key: Key to look up in METRIC_DEFINITIONS
        
    Returns:
        Column name with help icon
    """
    if metric_key in METRIC_DEFINITIONS:
        return f"{column_name} ℹ️"
    return column_name


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Help Section Test", page_icon="❓", layout="wide")
    
    st.title("❓ Help Section Component Test")
    
    # Test all components
    render_quick_help_sidebar()
    
    st.markdown("---")
    render_how_it_works()
    
    st.markdown("---")
    render_all_metric_explanations()
    
    st.markdown("---")
    st.subheader("Chart Legends")
    for chart_type in ["risk_return", "cagr", "drawdown", "reliability", "radar"]:
        st.markdown(f"**{chart_type}:**")
        render_chart_legend(chart_type)
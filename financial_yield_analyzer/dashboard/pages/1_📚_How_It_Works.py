"""
How It Works - Documentation Page
==================================
A dedicated page for comprehensive documentation and education.

This is a Streamlit multipage app page.
To use multipage: Place this file in dashboard/pages/ folder.

When running `streamlit run dashboard/app.py`, this page will appear
in the sidebar navigation automatically.
"""

import streamlit as st
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP
# =============================================================================

# Add project root to path
PAGES_DIR = Path(__file__).parent
DASHBOARD_DIR = PAGES_DIR.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import help section component
try:
    from dashboard.components.help_section import (
        render_how_it_works,
        render_all_metric_explanations,
        render_grade_legend,
        render_chart_legend,
        METRIC_DEFINITIONS,
        GRADE_THRESHOLDS
    )
    HELP_AVAILABLE = True
except ImportError as e:
    HELP_AVAILABLE = False
    IMPORT_ERROR = str(e)


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="How It Works",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =============================================================================
# CUSTOM CSS
# =============================================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    .help-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #3498db;
        margin: 10px 0;
    }
    
    .example-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# SIDEBAR NAVIGATION
# =============================================================================

st.sidebar.title("📖 How It Works")
st.sidebar.markdown("---")

# Navigation within help page
help_section = st.sidebar.radio(
    "Jump to Section",
    [
        "📚 Overview",
        "📊 Metric Definitions",
        "🎓 Grade System",
        "📈 Chart Guides",
        "🔧 Calculations",
        "❓ FAQ"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Quick Links:**")
st.sidebar.markdown("[← Back to Dashboard](./)")


# =============================================================================
# MAIN CONTENT
# =============================================================================

st.title("📖 How It Works")
st.markdown("*Everything you need to understand the Financial Yield Analyzer*")
st.markdown("---")

# =============================================================================
# SECTION: OVERVIEW
# =============================================================================

if help_section == "📚 Overview":
    st.header("📚 Overview")
    
    st.markdown("""
    ## What is the Financial Yield Analyzer?
    
    This tool helps you analyze **yield-bearing investments** like:
    - 📈 **Dividend ETFs** (SCHD, VYM, DVY)
    - 🏢 **REITs** (O, MAIN, STAG)
    - 💰 **Income ETFs** (JEPI, JEPQ, DIVO)
    - 📊 **Broad Market ETFs** (VTI, SPY, VOO)
    
    ## What Does It Do?
    
    1. **Fetches historical data** from Yahoo Finance
    2. **Calculates key metrics** like CAGR, volatility, and drawdowns
    3. **Assigns a reliability score** (0-100) and grade (A-F)
    4. **Visualizes results** with interactive charts
    5. **Lets you filter and export** the data
    
    ## Who Is This For?
    
    - **Beginner investors** learning to evaluate investments
    - **DIY investors** building portfolios
    - **Income seekers** comparing dividend options
    - **Anyone** who wants data-driven investment insights
    """)
    
    # Quick start guide
    st.subheader("🚀 Quick Start Guide")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### Step 1: Select Tickers
        - Use a preset (e.g., "Dividend ETFs")
        - Or enter your own tickers
        - Separate with commas: `SCHD, VTI, O`
        """)
    
    with col2:
        st.markdown("""
        ### Step 2: Analyze
        - Click the **"Analyze Assets"** button
        - Wait for data to load
        - Results appear automatically
        """)
    
    with col3:
        st.markdown("""
        ### Step 3: Explore
        - View summary metrics
        - Explore interactive charts
        - Sort and filter the table
        - Export to Excel/CSV
        """)


# =============================================================================
# SECTION: METRIC DEFINITIONS
# =============================================================================

elif help_section == "📊 Metric Definitions":
    st.header("📊 Metric Definitions")
    
    st.markdown("""
    Below are detailed explanations of every metric used in the analyzer.
    Click any metric to expand and learn more.
    """)
    
    if HELP_AVAILABLE:
        render_all_metric_explanations()
    else:
        st.error(f"Could not load help content: {IMPORT_ERROR}")


# =============================================================================
# SECTION: GRADE SYSTEM
# =============================================================================

elif help_section == "🎓 Grade System":
    st.header("🎓 Understanding the Grade System")
    
    st.markdown("""
    The grading system provides a **quick, easy-to-understand rating** for each investment.
    Grades are based on the **Reliability Score**, which combines multiple factors.
    """)
    
    if HELP_AVAILABLE:
        render_grade_legend()
    
    st.markdown("---")
    st.subheader("How to Use Grades")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### ✅ What Grades Mean
        
        - **Grade A:** Historically excellent risk-adjusted returns
        - **Grade B:** Solid, reliable performance
        - **Grade C:** Average - acceptable for diversification
        - **Grade D:** Below average - proceed with caution
        - **Grade F:** Poor historical metrics - high risk
        """)
    
    with col2:
        st.markdown("""
        ### ⚠️ What Grades DON'T Mean
        
        - They don't predict future performance
        - A low grade doesn't mean "sell immediately"
        - A high grade doesn't mean "guaranteed returns"
        - Grades are based on historical data only
        - Your goals may differ from the grading criteria
        """)
    
    st.info("""
    💡 **Tip:** Use grades as a starting point, not a final decision. 
    Always consider your investment goals, time horizon, and risk tolerance.
    """)


# =============================================================================
# SECTION: CHART GUIDES
# =============================================================================

elif help_section == "📈 Chart Guides":
    st.header("📈 Understanding the Charts")
    
    st.markdown("Each chart in the analyzer tells a different story. Here's how to read them:")
    
    # Risk-Return Chart
    st.subheader("1. Risk-Return Scatter Plot")
    if HELP_AVAILABLE:
        render_chart_legend("risk_return")
    
    st.markdown("""
    **How to read it:**
    - Look for assets in the **upper-left** (high return, low risk)
    - Avoid assets in the **lower-right** (low return, high risk)
    - Larger bubbles = higher reliability scores
    - Same-colored clusters often have similar characteristics
    """)
    
    st.markdown("---")
    
    # CAGR Chart
    st.subheader("2. CAGR Comparison")
    if HELP_AVAILABLE:
        render_chart_legend("cagr")
    
    st.markdown("""
    **How to read it:**
    - Longer bars = higher annual growth
    - Compare similar asset types (don't compare bonds to growth stocks)
    - Green bars typically indicate better overall quality
    """)
    
    st.markdown("---")
    
    # Drawdown Chart
    st.subheader("3. Maximum Drawdown")
    if HELP_AVAILABLE:
        render_chart_legend("drawdown")
    
    st.markdown("""
    **How to read it:**
    - Bars closer to zero = smaller drops (better)
    - Deep drops (>50%) require more gains to recover
    - Consider your ability to "stay the course" during drops
    """)
    
    st.markdown("---")
    
    # Radar Chart
    st.subheader("4. Multi-Metric Radar")
    if HELP_AVAILABLE:
        render_chart_legend("radar")
    
    st.markdown("""
    **How to read it:**
    - Larger overall area = better balanced asset
    - Pointed shapes indicate strengths/weaknesses
    - Compare shapes to see tradeoffs between assets
    """)


# =============================================================================
# SECTION: HOW IT WORKS
# =============================================================================

elif help_section == "🔧 Calculations":
    if HELP_AVAILABLE:
        render_how_it_works()
    else:
        st.error(f"Could not load content: {IMPORT_ERROR}")


# =============================================================================
# SECTION: FAQ
# =============================================================================

elif help_section == "❓ FAQ":
    st.header("❓ Frequently Asked Questions")
    
    faqs = [
        {
            "question": "Why doesn't my ticker show up?",
            "answer": """
            **Possible reasons:**
            - The ticker symbol might be incorrect
            - The asset might be too new (no historical data)
            - Yahoo Finance might not have data for this asset
            - Some international tickers use different formats
            
            **Try:** Double-check the ticker on Yahoo Finance directly.
            """
        },
        {
            "question": "Why is SGOV Grade A with only 2.9% CAGR?",
            "answer": """
            The grade is based on **reliability**, not just returns. SGOV (T-Bills) has:
            - Near-zero volatility (0.24%)
            - Essentially no drawdown (-0.03%)
            - 100% positive periods
            
            For ultra-conservative investors, this stability is exactly what they want.
            The low CAGR is expected for risk-free investments.
            """
        },
        {
            "question": "Why is SPY only Grade C?",
            "answer": """
            Despite strong returns, SPY has:
            - A -55% max drawdown (2008-2009)
            - Higher volatility than bond funds
            - Some negative 5-year periods historically
            
            The reliability score penalizes severe drawdowns. 
            Grade C doesn't mean "bad" - it means moderate reliability.
            """
        },
        {
            "question": "How often should I run new analysis?",
            "answer": """
            - **Daily:** Not necessary for long-term investors
            - **Weekly:** Good for active monitoring
            - **Monthly:** Recommended minimum
            - **Quarterly:** Good for buy-and-hold investors
            
            Grades don't change frequently since they're based on long-term data.
            """
        },
        {
            "question": "Can I use this for day trading?",
            "answer": """
            **No.** This tool is designed for:
            - Long-term investors (5+ year horizon)
            - Evaluating dividend/income investments
            - Understanding historical risk profiles
            
            Day trading requires real-time data and different metrics.
            """
        },
        {
            "question": "Why don't you show dividend yield?",
            "answer": """
            The current version focuses on **total return** (price + dividends reinvested).
            
            Dividend yield is useful but can be misleading:
            - High yield sometimes indicates distress
            - Yield changes as price changes
            - Total return matters more for wealth building
            
            Dividend yield may be added in a future update!
            """
        },
        {
            "question": "Is this financial advice?",
            "answer": """
            **No.** This is an educational and analytical tool only.
            
            - Past performance doesn't guarantee future results
            - Always do your own research
            - Consider consulting a licensed financial advisor
            - Your situation may require personalized advice
            """
        },
    ]
    
    for faq in faqs:
        with st.expander(f"**{faq['question']}**"):
            st.markdown(faq['answer'])
    
    st.markdown("---")
    st.markdown("""
    **Still have questions?**
    
    This tool is open for improvement. If you have suggestions or find issues,
    the code is designed to be modular and easy to extend.
    """)


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.8em;'>
    Financial Yield Analyzer | Help & Documentation<br>
    This is educational content, not financial advice.
    </div>
    """,
    unsafe_allow_html=True
)
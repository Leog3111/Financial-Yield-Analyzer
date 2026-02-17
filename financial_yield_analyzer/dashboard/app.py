"""
Financial Yield Analyzer Dashboard
===================================
Main application file - run this to launch the dashboard.

Launch command:
    cd financial_yield_analyzer
    streamlit run dashboard/app.py

ALL PHASES COMPLETE:
    ✅ Phase 1: Core Layout - Sidebar, ticker input, data fetching
    ✅ Phase 2: Results Display - Color-coded table, sortable, detailed view
    ✅ Phase 3: Interactive Charts - Risk-return, CAGR, drawdowns, reliability
    ✅ Phase 4: Advanced Filters - Reliability slider, CAGR filter, grade filter
    ✅ Phase 5: Export Tools - Excel/CSV downloads
"""

import streamlit as st
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# =============================================================================
# IMPORTS
# =============================================================================

# Dashboard config
from dashboard.config import (
    PAGE_TITLE, 
    PAGE_ICON, 
    LAYOUT,
    DEFAULT_TICKERS,
)

# Dashboard components
from dashboard.components.input_panel import (
    render_ticker_input,
    render_analyze_button,
    fetch_data_with_progress,
    render_data_summary
)

from dashboard.components.results_table import (
    render_results_table,
    render_asset_details,
    render_summary_metrics
)

from dashboard.components.charts import (
    render_charts_section
)

from dashboard.components.filters import (
    render_filter_controls,
    apply_filters,
    render_filter_summary
)

from dashboard.components.export_tools import (
    render_export_section,
    render_export_sidebar_button
)

# Existing analysis modules
try:
    from step1_data_fetcher import fetch_asset_data
    from step2_calculation_engine import analyze_all_assets
    ANALYSIS_AVAILABLE = True
except ImportError as e:
    ANALYSIS_AVAILABLE = False
    IMPORT_ERROR = str(e)


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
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
    
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    
    [data-testid="metric-container"] {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #e9ecef;
    }
    
    .streamlit-expanderHeader {
        font-size: 16px;
        font-weight: 600;
    }
    
    .stButton > button {
        width: 100%;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 5px;
    }
    
    /* Success message styling */
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================

if "asset_data" not in st.session_state:
    st.session_state.asset_data = None

if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None

if "filtered_results" not in st.session_state:
    st.session_state.filtered_results = None

if "tickers" not in st.session_state:
    st.session_state.tickers = DEFAULT_TICKERS

if "show_details" not in st.session_state:
    st.session_state.show_details = False

if "show_charts" not in st.session_state:
    st.session_state.show_charts = True


# =============================================================================
# SIDEBAR
# =============================================================================

with st.sidebar:
    st.title(f"{PAGE_ICON} {PAGE_TITLE}")
    st.markdown("---")
    
    # Ticker input section
    tickers = render_ticker_input()
    st.session_state.tickers = tickers
    
    st.markdown("---")
    
    # Analyze button
    analyze_clicked = render_analyze_button()
    
    # Filter controls (Phase 4)
    filters = render_filter_controls()
    
    # View options
    st.sidebar.markdown("---")
    st.sidebar.markdown("**📊 View Options**")
    
    show_charts = st.sidebar.checkbox(
        "Show Interactive Charts",
        value=st.session_state.show_charts,
        help="Display visual analysis charts"
    )
    st.session_state.show_charts = show_charts
    
    show_details = st.sidebar.checkbox(
        "Show Detailed Analysis",
        value=st.session_state.show_details,
        help="Expand each asset to see rolling returns"
    )
    st.session_state.show_details = show_details
    
    # Quick export button (Phase 5)
    if st.session_state.analysis_results:
        render_export_sidebar_button(
            st.session_state.filtered_results or st.session_state.analysis_results
        )
    
    # Help section
    st.sidebar.markdown("---")
    with st.sidebar.expander("ℹ️ How to Use"):
        st.markdown("""
        1. **Select tickers** using a preset or enter your own
        2. **Click Analyze** to fetch data
        3. **Apply filters** to narrow results
        4. **View charts** for visual insights
        5. **Export results** to Excel/CSV
        
        **Color Guide:**
        - 🟢 Green = Excellent
        - 🔵 Blue = Good
        - 🟠 Orange = Moderate
        - 🔴 Red = Poor
        """)
    
    # Status indicator
    st.sidebar.markdown("---")
    if ANALYSIS_AVAILABLE:
        st.sidebar.success("✅ All modules loaded")
    else:
        st.sidebar.error(f"❌ Import error: {IMPORT_ERROR}")


# =============================================================================
# MAIN CONTENT AREA
# =============================================================================

st.title("📊 Financial Yield Analyzer")
st.markdown("*Analyze yield-bearing assets: ETFs, REITs, and dividend stocks*")

# =============================================================================
# ANALYSIS EXECUTION
# =============================================================================

if analyze_clicked:
    if not tickers:
        st.error("⚠️ Please enter at least one ticker symbol")
    elif not ANALYSIS_AVAILABLE:
        st.error("❌ Analysis modules not available.")
    else:
        # Step 1: Fetch Data
        st.markdown("---")
        st.header("🔄 Step 1: Fetching Data")
        
        with st.spinner("Connecting to Yahoo Finance..."):
            data = fetch_data_with_progress(tickers)
        
        if data:
            st.session_state.asset_data = data
            
            with st.expander("📋 Data Summary", expanded=False):
                render_data_summary(data)
            
            # Step 2: Run Analysis
            st.markdown("---")
            st.header("📊 Step 2: Running Analysis")
            
            with st.spinner("Calculating metrics..."):
                try:
                    results = analyze_all_assets(data)
                    st.session_state.analysis_results = results
                    st.session_state.filtered_results = results  # Initialize filtered
                    st.success(f"✅ Analysis complete for {len(results)} assets")
                except Exception as e:
                    st.error(f"❌ Analysis failed: {str(e)}")
                    st.exception(e)
                    results = None
        else:
            results = None

# Use cached results if no new analysis
if not analyze_clicked and st.session_state.analysis_results is not None:
    results = st.session_state.analysis_results
    st.info("📊 Showing previous analysis results. Click **Analyze Assets** to update.")
elif not analyze_clicked:
    results = None


# =============================================================================
# APPLY FILTERS (Phase 4)
# =============================================================================

if results:
    filtered_results, filter_stats = apply_filters(results, filters)
    st.session_state.filtered_results = filtered_results
else:
    filtered_results = None
    filter_stats = None


# =============================================================================
# RESULTS DISPLAY
# =============================================================================

if filtered_results:
    st.markdown("---")
    
    # Filter summary (Phase 4)
    render_filter_summary(filter_stats, filters)
    
    # Summary metrics bar (uses filtered results)
    render_summary_metrics(filtered_results)
    
    # Interactive Charts (Phase 3) - uses filtered results
    if st.session_state.show_charts:
        st.markdown("---")
        render_charts_section(filtered_results)
    
    st.markdown("---")
    
    # Results table (uses filtered results)
    render_results_table(filtered_results)
    
    # Detailed analysis (expandable)
    if st.session_state.show_details:
        st.markdown("---")
        render_asset_details(filtered_results)
    
    # Export section (Phase 5)
    st.markdown("---")
    render_export_section(results, filtered_results)


# =============================================================================
# WELCOME MESSAGE
# =============================================================================

if results is None and not analyze_clicked:
    st.markdown("---")
    
    st.markdown("""
    ## Welcome! 👋
    
    This dashboard analyzes **yield-bearing assets** including:
    - 📈 **Dividend ETFs** (SCHD, VYM, DVY, etc.)
    - 🏢 **REITs** (O, MAIN, STAG, etc.)
    - 💰 **Income ETFs** (JEPI, JEPQ, DIVO, etc.)
    
    ### Features:
    
    | Feature | Description |
    |---------|-------------|
    | **📊 Interactive Charts** | Risk-return scatter, CAGR bars, drawdown comparison |
    | **📋 Color-Coded Table** | Sortable results with grade badges |
    | **🔍 Advanced Filters** | Filter by reliability, CAGR, drawdown, grades |
    | **📥 Export Tools** | Download results as Excel or CSV |
    | **📈 Rolling Analysis** | 5-year and 10-year window performance |
    
    ### Get Started:
    1. **Select tickers** in the sidebar (use a preset or enter your own)
    2. **Click "Analyze Assets"** to run the analysis
    3. **Apply filters** to find the best assets
    4. **Export results** for further analysis
    """)
    
    # Show current selection
    st.markdown("---")
    st.subheader("🎯 Currently Selected Tickers")
    
    if st.session_state.tickers:
        cols = st.columns(min(len(st.session_state.tickers), 6))
        for i, ticker in enumerate(st.session_state.tickers[:6]):
            cols[i].metric(label="", value=ticker)
        
        if len(st.session_state.tickers) > 6:
            st.caption(f"...and {len(st.session_state.tickers) - 6} more")
    else:
        st.warning("No tickers selected.")


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.8em;'>
    Financial Yield Analyzer Dashboard | All Phases Complete ✅<br>
    Built with Streamlit & Plotly • Data from Yahoo Finance
    </div>
    """,
    unsafe_allow_html=True
)
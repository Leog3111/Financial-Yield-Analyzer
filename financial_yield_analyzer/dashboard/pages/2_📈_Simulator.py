"""
Investment Simulator Page
==========================
A dedicated page for investment simulations and projections.

This is a Streamlit multipage app page.
Place this file in dashboard/pages/ folder.

Features:
- Future Projection: Estimate growth using expected return rates
- Historical Backtest: See actual past performance with real prices
- Interactive growth charts
- Year-by-year breakdown tables
- Scenario comparison
"""

import streamlit as st
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP
# =============================================================================

PAGES_DIR = Path(__file__).parent
DASHBOARD_DIR = PAGES_DIR.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import simulator component
try:
    from dashboard.components.simulator import render_simulator
    SIMULATOR_AVAILABLE = True
except ImportError as e:
    try:
        # Alternative import path
        sys.path.insert(0, str(DASHBOARD_DIR))
        from components.simulator import render_simulator
        SIMULATOR_AVAILABLE = True
    except ImportError as e2:
        SIMULATOR_AVAILABLE = False
        IMPORT_ERROR = str(e2)


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Investment Simulator",
    page_icon="📈",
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
    
    /* Style metric cards */
    [data-testid="metric-container"] {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 15px;
        border-left: 4px solid #3498db;
    }
    
    /* Style buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
    
    /* Style number inputs */
    .stNumberInput > div > div > input {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# =============================================================================
# SIDEBAR
# =============================================================================

st.sidebar.title("📈 Investment Simulator")
st.sidebar.markdown("---")

st.sidebar.markdown("""
**Quick Guide:**

1. **Choose Mode**
   - Projection: Estimate future growth
   - Backtest: See past performance

2. **Enter Parameters**
   - Starting amount
   - Monthly contribution
   - Time horizon

3. **Calculate**
   - View results and charts
   - Compare scenarios
""")

st.sidebar.markdown("---")
st.sidebar.markdown("**Quick Links:**")
st.sidebar.markdown("[← Back to Dashboard](./)")
st.sidebar.markdown("[📖 How It Works](./How_It_Works)")


# =============================================================================
# MAIN CONTENT
# =============================================================================

if SIMULATOR_AVAILABLE:
    # Check if we have analysis results from the main dashboard
    analysis_results = st.session_state.get("analysis_results", None)
    
    # Render the simulator
    render_simulator(analysis_results)

else:
    st.error(f"Simulator not available: {IMPORT_ERROR}")
    st.info("""
    **Troubleshooting:**
    
    1. Make sure `simulation_engine.py` exists in the project root
    2. Make sure `simulator.py` exists in `dashboard/components/`
    3. Restart Streamlit
    """)


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; font-size: 0.8em;'>
    Financial Yield Analyzer | Investment Simulator<br>
    This is educational content, not financial advice.
    </div>
    """,
    unsafe_allow_html=True
)
"""
Input Panel Component
=====================
Handles all user input controls for the dashboard:
- Ticker text input
- Preset dropdown selection
- Analyze button
- Filter controls (for Phase 4)

This component is INDEPENDENT - you can test it by running:
    streamlit run input_panel.py

It imports from the existing step1_data_fetcher.py module.
"""

import streamlit as st
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP - Allow imports from parent directory
# =============================================================================
# This adds the main financial_yield_analyzer folder to Python's path
# so we can import step1_data_fetcher, step2_calculation_engine, etc.

# Get the path to the dashboard folder, then go up one level
DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

# Add project root to Python path if not already there
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Now we can import our existing modules
try:
    from step1_data_fetcher import fetch_asset_data, validate_data_quality
    IMPORTS_AVAILABLE = True
except ImportError as e:
    IMPORTS_AVAILABLE = False
    IMPORT_ERROR = str(e)

# Import config (from dashboard folder)
try:
    from dashboard.config import TICKER_PRESETS, DEFAULT_TICKERS
except ImportError:
    # Fallback if running component directly
    try:
        from config import TICKER_PRESETS, DEFAULT_TICKERS
    except ImportError:
        TICKER_PRESETS = {"Default": ["SCHD", "VTI", "O"]}
        DEFAULT_TICKERS = ["SCHD", "VTI", "O"]


# =============================================================================
# INPUT PANEL FUNCTIONS
# =============================================================================

def render_ticker_input() -> list:
    """
    Render the ticker input section in the sidebar.
    
    Returns:
        list: List of ticker symbols entered by the user
    """
    st.sidebar.header("📊 Asset Selection")
    
    # Preset dropdown
    preset_names = ["Custom"] + list(TICKER_PRESETS.keys())
    selected_preset = st.sidebar.selectbox(
        "Quick Select Preset",
        preset_names,
        help="Choose a preset group or select 'Custom' to enter your own tickers"
    )
    
    # Get tickers based on selection
    if selected_preset == "Custom":
        default_text = ", ".join(DEFAULT_TICKERS)
    else:
        default_text = ", ".join(TICKER_PRESETS[selected_preset])
    
    # Text input for tickers
    ticker_input = st.sidebar.text_area(
        "Enter Tickers",
        value=default_text,
        height=100,
        help="Enter ticker symbols separated by commas (e.g., SCHD, VTI, O)"
    )
    
    # Parse tickers from input
    tickers = parse_tickers(ticker_input)
    
    # Show parsed tickers count
    if tickers:
        st.sidebar.caption(f"✅ {len(tickers)} tickers selected")
    else:
        st.sidebar.warning("⚠️ No valid tickers entered")
    
    return tickers


def parse_tickers(ticker_string: str) -> list:
    """
    Parse a string of tickers into a clean list.
    
    Args:
        ticker_string: Comma or space separated ticker symbols
        
    Returns:
        list: Cleaned list of uppercase ticker symbols
    """
    if not ticker_string:
        return []
    
    # Replace common separators with commas
    cleaned = ticker_string.replace("\n", ",").replace(";", ",").replace(" ", ",")
    
    # Split and clean each ticker
    tickers = []
    for ticker in cleaned.split(","):
        ticker = ticker.strip().upper()
        if ticker and ticker.isalnum():  # Basic validation
            tickers.append(ticker)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_tickers = []
    for ticker in tickers:
        if ticker not in seen:
            seen.add(ticker)
            unique_tickers.append(ticker)
    
    return unique_tickers


def render_analyze_button() -> bool:
    """
    Render the analyze button.
    
    Returns:
        bool: True if button was clicked
    """
    return st.sidebar.button(
        "🚀 Analyze Assets",
        type="primary",
        use_container_width=True,
        help="Click to fetch data and run analysis"
    )


def fetch_data_with_progress(tickers: list) -> dict:
    """
    Fetch data for tickers with a progress indicator.
    
    This wraps the existing step1_data_fetcher.fetch_asset_data() function
    and adds Streamlit progress feedback.
    
    Args:
        tickers: List of ticker symbols
        
    Returns:
        dict: Asset data dictionary from step1_data_fetcher
    """
    if not IMPORTS_AVAILABLE:
        st.error(f"❌ Cannot import data fetcher: {IMPORT_ERROR}")
        return {}
    
    if not tickers:
        st.warning("⚠️ No tickers to analyze")
        return {}
    
    # Show progress
    progress_bar = st.progress(0, text="Initializing...")
    status_text = st.empty()
    
    try:
        status_text.text(f"Fetching data for {len(tickers)} assets...")
        progress_bar.progress(10, text="Connecting to Yahoo Finance...")
        
        # Call our existing data fetcher
        data = fetch_asset_data(tickers)
        
        progress_bar.progress(100, text="Complete!")
        status_text.empty()
        progress_bar.empty()
        
        # Show results summary
        if data:
            success_count = len(data)
            failed_count = len(tickers) - success_count
            
            if failed_count > 0:
                st.warning(f"⚠️ {failed_count} ticker(s) could not be fetched")
            
            st.success(f"✅ Successfully loaded {success_count} assets")
        else:
            st.error("❌ No data could be fetched. Check your ticker symbols.")
        
        return data
        
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"❌ Error fetching data: {str(e)}")
        return {}


def render_data_summary(data: dict):
    """
    Render a quick summary of fetched data.
    
    Args:
        data: Asset data dictionary from step1_data_fetcher
    """
    if not data:
        return
    
    st.subheader("📋 Data Summary")
    
    # Create summary table
    summary_rows = []
    for ticker, asset_data in data.items():
        summary_rows.append({
            "Ticker": ticker,
            "Name": asset_data.get('name', 'N/A')[:30],
            "Type": asset_data.get('type', 'N/A'),
            "Years": f"{asset_data.get('years_of_data', 0):.1f}",
            "From": asset_data.get('inception_date').strftime('%Y-%m-%d') if asset_data.get('inception_date') else 'N/A',
        })
    
    # Display as dataframe
    st.dataframe(
        summary_rows,
        use_container_width=True,
        hide_index=True
    )


# =============================================================================
# STANDALONE TEST MODE
# =============================================================================
# This allows testing the component independently by running:
#     streamlit run input_panel.py

if __name__ == "__main__":
    st.set_page_config(page_title="Input Panel Test", page_icon="🧪", layout="wide")
    
    st.title("🧪 Input Panel Component Test")
    st.markdown("---")
    
    # Test the input panel
    tickers = render_ticker_input()
    
    # Test the analyze button
    if render_analyze_button():
        st.markdown("---")
        
        # Test data fetching
        with st.spinner("Fetching data..."):
            data = fetch_data_with_progress(tickers)
        
        if data:
            render_data_summary(data)
            
            # Show raw data for debugging
            with st.expander("🔍 Raw Data (Debug)"):
                st.json({
                    ticker: {
                        "name": d.get("name"),
                        "type": d.get("type"),
                        "years_of_data": d.get("years_of_data"),
                        "total_trading_days": d.get("total_trading_days"),
                    }
                    for ticker, d in data.items()
                })
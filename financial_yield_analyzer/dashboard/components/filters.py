"""
Filters Component
=================
Advanced filtering controls for the Financial Yield Analyzer dashboard.

Features:
- Reliability score slider
- Minimum CAGR filter
- Maximum drawdown filter
- Grade filter (checkboxes)
- Quick filter presets

This component is INDEPENDENT - filters are applied to results in real-time.
"""

import streamlit as st
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================================
# FILTER PRESETS
# =============================================================================

FILTER_PRESETS = {
    "All Assets": {
        "min_reliability": 0,
        "min_cagr": -100,
        "max_drawdown": -100,
        "grades": ["A", "B", "C", "D", "F"],
    },
    "Top Quality (A & B Only)": {
        "min_reliability": 60,
        "min_cagr": 0,
        "max_drawdown": -60,
        "grades": ["A", "B"],
    },
    "High Growth (CAGR > 10%)": {
        "min_reliability": 0,
        "min_cagr": 10,
        "max_drawdown": -100,
        "grades": ["A", "B", "C", "D", "F"],
    },
    "Conservative (Low Drawdown)": {
        "min_reliability": 50,
        "min_cagr": 0,
        "max_drawdown": -40,
        "grades": ["A", "B", "C"],
    },
    "Balanced (B & C, DD < 50%)": {
        "min_reliability": 45,
        "min_cagr": 5,
        "max_drawdown": -55,
        "grades": ["A", "B", "C"],
    },
}


# =============================================================================
# FILTER STATE MANAGEMENT
# =============================================================================

def init_filter_state():
    """Initialize filter state in session state."""
    if "filter_min_reliability" not in st.session_state:
        st.session_state.filter_min_reliability = 0
    if "filter_min_cagr" not in st.session_state:
        st.session_state.filter_min_cagr = -50.0
    if "filter_max_drawdown" not in st.session_state:
        st.session_state.filter_max_drawdown = -100.0
    if "filter_grades" not in st.session_state:
        st.session_state.filter_grades = ["A", "B", "C", "D", "F"]
    if "filters_enabled" not in st.session_state:
        st.session_state.filters_enabled = False


def apply_preset(preset_name: str):
    """Apply a filter preset to session state."""
    if preset_name in FILTER_PRESETS:
        preset = FILTER_PRESETS[preset_name]
        st.session_state.filter_min_reliability = preset["min_reliability"]
        st.session_state.filter_min_cagr = preset["min_cagr"]
        st.session_state.filter_max_drawdown = preset["max_drawdown"]
        st.session_state.filter_grades = preset["grades"]


# =============================================================================
# FILTER UI COMPONENTS
# =============================================================================

def render_filter_controls() -> Dict:
    """
    Render filter controls in the sidebar.
    
    Returns:
        Dict with current filter settings
    """
    init_filter_state()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**🔍 Filters**")
    
    # Enable/disable filters toggle
    filters_enabled = st.sidebar.checkbox(
        "Enable Filters",
        value=st.session_state.filters_enabled,
        help="Turn on to filter results"
    )
    st.session_state.filters_enabled = filters_enabled
    
    if not filters_enabled:
        return {
            "enabled": False,
            "min_reliability": 0,
            "min_cagr": -100,
            "max_drawdown": -100,
            "grades": ["A", "B", "C", "D", "F"],
        }
    
    # Filter preset dropdown
    preset_options = ["Custom"] + list(FILTER_PRESETS.keys())
    selected_preset = st.sidebar.selectbox(
        "Quick Presets",
        preset_options,
        index=0,
        key="filter_preset_select"
    )
    
    if selected_preset != "Custom":
        apply_preset(selected_preset)
    
    # Reliability score slider
    min_reliability = st.sidebar.slider(
        "Min Reliability Score",
        min_value=0,
        max_value=100,
        value=st.session_state.filter_min_reliability,
        step=5,
        help="Filter assets with reliability score >= this value"
    )
    st.session_state.filter_min_reliability = min_reliability
    
    # Minimum CAGR slider
    min_cagr = st.sidebar.slider(
        "Min CAGR %",
        min_value=-20.0,
        max_value=30.0,
        value=float(st.session_state.filter_min_cagr),
        step=1.0,
        help="Filter assets with CAGR >= this value"
    )
    st.session_state.filter_min_cagr = min_cagr
    
    # Maximum drawdown slider
    max_drawdown = st.sidebar.slider(
        "Max Drawdown % (less negative = stricter)",
        min_value=-100.0,
        max_value=0.0,
        value=float(st.session_state.filter_max_drawdown),
        step=5.0,
        help="Filter assets with max drawdown >= this value (less negative)"
    )
    st.session_state.filter_max_drawdown = max_drawdown
    
    # Grade checkboxes
    st.sidebar.markdown("**Include Grades:**")
    grade_cols = st.sidebar.columns(5)
    
    grades_selected = []
    grade_labels = ["A", "B", "C", "D", "F"]
    
    for i, grade in enumerate(grade_labels):
        with grade_cols[i]:
            if st.checkbox(
                grade,
                value=grade in st.session_state.filter_grades,
                key=f"grade_{grade}"
            ):
                grades_selected.append(grade)
    
    st.session_state.filter_grades = grades_selected if grades_selected else ["A", "B", "C", "D", "F"]
    
    return {
        "enabled": True,
        "min_reliability": min_reliability,
        "min_cagr": min_cagr,
        "max_drawdown": max_drawdown,
        "grades": st.session_state.filter_grades,
    }


# =============================================================================
# FILTER APPLICATION
# =============================================================================

def apply_filters(results: dict, filters: Dict) -> Tuple[dict, dict]:
    """
    Apply filters to results and return filtered results.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        filters: Filter settings dictionary
        
    Returns:
        Tuple of (filtered_results, filter_stats)
    """
    if not filters.get("enabled", False):
        return results, {"original": len(results), "filtered": len(results), "removed": 0}
    
    filtered = {}
    
    for ticker, analysis in results.items():
        # Check reliability score
        if analysis.reliability_score < filters["min_reliability"]:
            continue
        
        # Check CAGR
        if analysis.cagr_pct < filters["min_cagr"]:
            continue
        
        # Check max drawdown (remember: less negative is better)
        if analysis.max_drawdown_pct < filters["max_drawdown"]:
            continue
        
        # Check grade
        if analysis.reliability_grade not in filters["grades"]:
            continue
        
        # Passed all filters
        filtered[ticker] = analysis
    
    stats = {
        "original": len(results),
        "filtered": len(filtered),
        "removed": len(results) - len(filtered),
    }
    
    return filtered, stats


def render_filter_summary(stats: dict, filters: Dict):
    """
    Render a summary of applied filters.
    
    Args:
        stats: Filter statistics
        filters: Current filter settings
    """
    if not filters.get("enabled", False):
        return
    
    if stats["removed"] > 0:
        st.info(
            f"🔍 **Filters Applied:** Showing {stats['filtered']} of {stats['original']} assets "
            f"({stats['removed']} filtered out)"
        )
        
        # Show active filter details
        filter_details = []
        if filters["min_reliability"] > 0:
            filter_details.append(f"Reliability ≥ {filters['min_reliability']}")
        if filters["min_cagr"] > -50:
            filter_details.append(f"CAGR ≥ {filters['min_cagr']}%")
        if filters["max_drawdown"] > -100:
            filter_details.append(f"Max DD ≥ {filters['max_drawdown']}%")
        if len(filters["grades"]) < 5:
            filter_details.append(f"Grades: {', '.join(filters['grades'])}")
        
        if filter_details:
            st.caption("Active filters: " + " | ".join(filter_details))
    else:
        st.success(f"✅ All {stats['original']} assets match current filters")


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Filters Test", page_icon="🔍", layout="wide")
    
    st.title("🔍 Filters Component Test")
    
    # Test filter controls
    filters = render_filter_controls()
    
    st.markdown("---")
    st.subheader("Current Filter Settings")
    st.json(filters)
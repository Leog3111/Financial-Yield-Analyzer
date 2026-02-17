"""
Export Tools Component
======================
Download functionality for the Financial Yield Analyzer dashboard.

Features:
- Export to Excel (multi-sheet workbook)
- Export to CSV
- Export filtered results
- Generate downloadable reports

This component connects to the existing step3_filter_export.py module.
"""

import streamlit as st
import pandas as pd
import io
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Try to import existing export module
try:
    from step3_filter_export import get_full_dataframe
    EXPORT_MODULE_AVAILABLE = True
except ImportError:
    EXPORT_MODULE_AVAILABLE = False


# =============================================================================
# DATA CONVERSION
# =============================================================================

def results_to_dataframe(results: dict) -> pd.DataFrame:
    """
    Convert results dictionary to a comprehensive pandas DataFrame.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        
    Returns:
        DataFrame with all metrics
    """
    rows = []
    
    for ticker, analysis in results.items():
        row = {
            "Ticker": ticker,
            "Name": analysis.name,
            "Years Analyzed": round(analysis.years_analyzed, 1),
            "Total Return %": round(analysis.total_return_pct, 2),
            "CAGR %": round(analysis.cagr_pct, 2),
            "Volatility %": round(analysis.annual_volatility_pct, 2),
            "Max Drawdown %": round(analysis.max_drawdown_pct, 2),
            "Drawdown Start": analysis.max_drawdown_start.strftime("%Y-%m-%d"),
            "Drawdown End": analysis.max_drawdown_end.strftime("%Y-%m-%d"),
            "Reliability Score": round(analysis.reliability_score, 1),
            "Grade": analysis.reliability_grade,
        }
        
        # Add 5-year rolling metrics
        if analysis.rolling_5yr:
            row["5yr Avg Return %"] = round(analysis.rolling_5yr.avg_annualized_return, 2)
            row["5yr Positive %"] = round(analysis.rolling_5yr.positive_periods_pct, 1)
            row["5yr Best %"] = round(analysis.rolling_5yr.best_period_return, 2)
            row["5yr Worst %"] = round(analysis.rolling_5yr.worst_period_return, 2)
        else:
            row["5yr Avg Return %"] = None
            row["5yr Positive %"] = None
            row["5yr Best %"] = None
            row["5yr Worst %"] = None
        
        # Add 10-year rolling metrics
        if analysis.rolling_10yr:
            row["10yr Avg Return %"] = round(analysis.rolling_10yr.avg_annualized_return, 2)
            row["10yr Positive %"] = round(analysis.rolling_10yr.positive_periods_pct, 1)
            row["10yr Best %"] = round(analysis.rolling_10yr.best_period_return, 2)
            row["10yr Worst %"] = round(analysis.rolling_10yr.worst_period_return, 2)
        else:
            row["10yr Avg Return %"] = None
            row["10yr Positive %"] = None
            row["10yr Best %"] = None
            row["10yr Worst %"] = None
        
        rows.append(row)
    
    df = pd.DataFrame(rows)
    
    # Sort by reliability score descending
    df = df.sort_values("Reliability Score", ascending=False).reset_index(drop=True)
    
    # Add rank column
    df.insert(0, "Rank", range(1, len(df) + 1))
    
    return df


def create_summary_dataframe(results: dict) -> pd.DataFrame:
    """Create a summary statistics DataFrame."""
    grades = [a.reliability_grade for a in results.values()]
    cagrs = [a.cagr_pct for a in results.values()]
    scores = [a.reliability_score for a in results.values()]
    drawdowns = [a.max_drawdown_pct for a in results.values()]
    
    summary = {
        "Metric": [
            "Total Assets",
            "Average CAGR %",
            "Median CAGR %",
            "Best CAGR %",
            "Worst CAGR %",
            "Average Reliability",
            "Average Max Drawdown %",
            "Grade A Count",
            "Grade B Count",
            "Grade C Count",
            "Grade D Count",
            "Grade F Count",
        ],
        "Value": [
            len(results),
            round(sum(cagrs) / len(cagrs), 2),
            round(sorted(cagrs)[len(cagrs) // 2], 2),
            round(max(cagrs), 2),
            round(min(cagrs), 2),
            round(sum(scores) / len(scores), 1),
            round(sum(drawdowns) / len(drawdowns), 2),
            grades.count("A"),
            grades.count("B"),
            grades.count("C"),
            grades.count("D"),
            grades.count("F"),
        ]
    }
    
    return pd.DataFrame(summary)


# =============================================================================
# EXCEL EXPORT
# =============================================================================

def create_excel_download(results: dict) -> bytes:
    """
    Create an Excel workbook with multiple sheets.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        
    Returns:
        Excel file as bytes
    """
    # Create dataframes
    df_full = results_to_dataframe(results)
    df_summary = create_summary_dataframe(results)
    
    # Filter for top grades
    df_top = df_full[df_full["Grade"].isin(["A", "B"])].copy()
    df_top["Rank"] = range(1, len(df_top) + 1)
    
    # Create Excel file in memory
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Summary sheet
        df_summary.to_excel(writer, sheet_name="Summary", index=False)
        
        # Full results sheet
        df_full.to_excel(writer, sheet_name="All Results", index=False)
        
        # Top grades sheet
        if len(df_top) > 0:
            df_top.to_excel(writer, sheet_name="Grade A & B", index=False)
        
        # Auto-adjust column widths (approximate)
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
    
    output.seek(0)
    return output.getvalue()


# =============================================================================
# CSV EXPORT
# =============================================================================

def create_csv_download(results: dict) -> str:
    """
    Create a CSV file from results.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        
    Returns:
        CSV file as string
    """
    df = results_to_dataframe(results)
    return df.to_csv(index=False)


# =============================================================================
# EXPORT UI COMPONENT
# =============================================================================

def render_export_section(results: dict, filtered_results: Optional[dict] = None):
    """
    Render the export section with download buttons.
    
    Args:
        results: Full results dictionary
        filtered_results: Optionally filtered results (if different from full)
    """
    if not results:
        st.warning("No results to export.")
        return
    
    st.subheader("📥 Export Results")
    
    # Determine which results to export
    export_filtered = filtered_results is not None and len(filtered_results) != len(results)
    
    if export_filtered:
        st.info(f"📊 Exporting {len(filtered_results)} filtered assets (out of {len(results)} total)")
        export_results = filtered_results
    else:
        export_results = results
    
    # Generate timestamp for filenames
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create columns for download buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Excel download
        try:
            excel_data = create_excel_download(export_results)
            st.download_button(
                label="📊 Download Excel",
                data=excel_data,
                file_name=f"yield_analysis_{timestamp}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                help="Download multi-sheet Excel workbook with summary and full data"
            )
        except Exception as e:
            st.error(f"Excel export error: {e}")
            st.info("Install openpyxl: pip install openpyxl")
    
    with col2:
        # CSV download
        try:
            csv_data = create_csv_download(export_results)
            st.download_button(
                label="📄 Download CSV",
                data=csv_data,
                file_name=f"yield_analysis_{timestamp}.csv",
                mime="text/csv",
                help="Download results as CSV file"
            )
        except Exception as e:
            st.error(f"CSV export error: {e}")
    
    with col3:
        # Show data preview option
        if st.button("👁️ Preview Data", help="Show exportable data in browser"):
            st.session_state.show_export_preview = True
    
    # Data preview
    if st.session_state.get("show_export_preview", False):
        with st.expander("📋 Data Preview (first 10 rows)", expanded=True):
            df = results_to_dataframe(export_results)
            st.dataframe(df.head(10), use_container_width=True)
            
            if st.button("Hide Preview"):
                st.session_state.show_export_preview = False
                st.rerun()


def render_export_sidebar_button(results: dict):
    """
    Render a compact export button in the sidebar.
    """
    if not results:
        return
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("**📥 Quick Export**")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # CSV is simpler and always works
    try:
        csv_data = create_csv_download(results)
        st.sidebar.download_button(
            label="📄 Download CSV",
            data=csv_data,
            file_name=f"yield_analysis_{timestamp}.csv",
            mime="text/csv",
            use_container_width=True
        )
    except Exception as e:
        st.sidebar.error(f"Export error: {e}")


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Export Test", page_icon="📥", layout="wide")
    
    st.title("📥 Export Tools Component Test")
    
    try:
        from step1_data_fetcher import fetch_asset_data
        from step2_calculation_engine import analyze_all_assets
        
        if st.button("Load Sample Data"):
            with st.spinner("Loading..."):
                data = fetch_asset_data(["SCHD", "VYM", "O", "JEPI", "VTI"])
                results = analyze_all_assets(data)
                st.session_state.export_test_results = results
        
        if "export_test_results" in st.session_state:
            render_export_section(st.session_state.export_test_results)
    
    except ImportError as e:
        st.error(f"Import error: {e}")
"""
Charts Component
================
Interactive visualizations for the Financial Yield Analyzer dashboard.

Features:
- CAGR comparison bar chart
- Risk-return scatter plot (CAGR vs Volatility)
- Max drawdown comparison
- Reliability score ranking
- All charts are interactive (hover, zoom, pan)

This component uses Plotly for rich interactivity.

Test independently:
    streamlit run charts.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import sys
from pathlib import Path
from typing import Optional, List

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import config
try:
    from dashboard.config import GRADE_COLORS, CHART_COLORS, CHART_HEIGHT
except ImportError:
    try:
        from config import GRADE_COLORS, CHART_COLORS, CHART_HEIGHT
    except ImportError:
        GRADE_COLORS = {"A": "#2ecc71", "B": "#3498db", "C": "#f39c12", "D": "#e67e22", "F": "#e74c3c"}
        CHART_COLORS = ["#2ecc71", "#3498db", "#9b59b6", "#e74c3c", "#f39c12"]
        CHART_HEIGHT = 500


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_grade_color(grade: str) -> str:
    """Get color for a grade."""
    return GRADE_COLORS.get(grade, "#95a5a6")


def results_to_dataframe(results: dict) -> pd.DataFrame:
    """Convert results dictionary to a pandas DataFrame for charting."""
    rows = []
    for ticker, analysis in results.items():
        row = {
            "Ticker": ticker,
            "Name": analysis.name[:30],
            "CAGR %": analysis.cagr_pct,
            "Volatility %": analysis.annual_volatility_pct,
            "Max Drawdown %": analysis.max_drawdown_pct,
            "Reliability": analysis.reliability_score,
            "Grade": analysis.reliability_grade,
            "Years": analysis.years_analyzed,
            "Total Return %": analysis.total_return_pct,
        }
        
        # Add 5yr metrics if available
        if analysis.rolling_5yr:
            row["5yr Avg %"] = analysis.rolling_5yr.avg_annualized_return
            row["5yr Positive %"] = analysis.rolling_5yr.positive_periods_pct
        else:
            row["5yr Avg %"] = None
            row["5yr Positive %"] = None
        
        rows.append(row)
    
    df = pd.DataFrame(rows)
    df["Color"] = df["Grade"].apply(get_grade_color)
    
    return df


# =============================================================================
# CHART 1: CAGR COMPARISON BAR CHART
# =============================================================================

def render_cagr_chart(results: dict, top_n: Optional[int] = None):
    """
    Render a horizontal bar chart comparing CAGR across assets.
    
    Args:
        results: Dictionary of AssetAnalysis objects
        top_n: Optional limit to show only top N assets
    """
    df = results_to_dataframe(results)
    df = df.sort_values("CAGR %", ascending=True)  # Ascending for horizontal bars
    
    if top_n:
        df = df.tail(top_n)
    
    fig = go.Figure()
    
    # Add bars with grade colors
    fig.add_trace(go.Bar(
        y=df["Ticker"],
        x=df["CAGR %"],
        orientation='h',
        marker_color=df["Color"],
        text=df["CAGR %"].apply(lambda x: f"{x:+.2f}%"),
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "CAGR: %{x:.2f}%<br>"
            "<extra></extra>"
        )
    ))
    
    fig.update_layout(
        title="📊 CAGR Comparison (Compound Annual Growth Rate)",
        xaxis_title="CAGR %",
        yaxis_title="",
        height=max(400, len(df) * 28),  # Dynamic height based on number of assets
        showlegend=False,
        xaxis=dict(zeroline=True, zerolinewidth=2, zerolinecolor='gray'),
        margin=dict(l=10, r=100, t=50, b=30),
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# CHART 2: RISK-RETURN SCATTER PLOT
# =============================================================================

def render_risk_return_chart(results: dict):
    """
    Render a scatter plot showing CAGR vs Volatility (risk-return profile).
    Bubble size = Reliability score
    Color = Grade
    """
    df = results_to_dataframe(results)
    
    fig = px.scatter(
        df,
        x="Volatility %",
        y="CAGR %",
        size="Reliability",
        color="Grade",
        color_discrete_map=GRADE_COLORS,
        hover_name="Ticker",
        hover_data={
            "Name": True,
            "CAGR %": ":.2f",
            "Volatility %": ":.2f",
            "Max Drawdown %": ":.2f",
            "Reliability": ":.1f",
            "Grade": True,
        },
        title="📈 Risk-Return Profile (CAGR vs Volatility)",
        labels={
            "Volatility %": "Volatility % (Risk)",
            "CAGR %": "CAGR % (Return)",
        }
    )
    
    # Add quadrant lines at median values
    median_vol = df["Volatility %"].median()
    median_cagr = df["CAGR %"].median()
    
    fig.add_hline(y=median_cagr, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=median_vol, line_dash="dash", line_color="gray", opacity=0.5)
    
    # Add quadrant labels
    fig.add_annotation(
        x=df["Volatility %"].min() + 2,
        y=df["CAGR %"].max() - 1,
        text="⭐ Best: High Return, Low Risk",
        showarrow=False,
        font=dict(size=10, color="green"),
    )
    
    fig.add_annotation(
        x=df["Volatility %"].max() - 5,
        y=df["CAGR %"].min() + 1,
        text="⚠️ Worst: Low Return, High Risk",
        showarrow=False,
        font=dict(size=10, color="red"),
    )
    
    fig.update_layout(
        height=CHART_HEIGHT,
        legend_title="Grade",
    )
    
    # Add ticker labels to points
    fig.update_traces(
        textposition='top center',
        marker=dict(sizemin=8)
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# CHART 3: MAX DRAWDOWN COMPARISON
# =============================================================================

def render_drawdown_chart(results: dict, top_n: Optional[int] = None):
    """
    Render a bar chart showing maximum drawdowns.
    Sorted from best (least negative) to worst (most negative).
    """
    df = results_to_dataframe(results)
    df = df.sort_values("Max Drawdown %", ascending=False)  # Best (least negative) first
    
    if top_n:
        df = df.head(top_n)
    
    # Create color scale based on drawdown severity
    def get_drawdown_color(dd):
        if dd >= -25:
            return "#2ecc71"  # Green
        elif dd >= -40:
            return "#3498db"  # Blue
        elif dd >= -55:
            return "#f39c12"  # Orange
        else:
            return "#e74c3c"  # Red
    
    df["DD_Color"] = df["Max Drawdown %"].apply(get_drawdown_color)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df["Ticker"],
        y=df["Max Drawdown %"],
        marker_color=df["DD_Color"],
        text=df["Max Drawdown %"].apply(lambda x: f"{x:.1f}%"),
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Max Drawdown: %{y:.2f}%<br>"
            "<extra></extra>"
        )
    ))
    
    # Add threshold lines
    fig.add_hline(y=-25, line_dash="dash", line_color="green", opacity=0.5,
                  annotation_text="Good (-25%)", annotation_position="right")
    fig.add_hline(y=-50, line_dash="dash", line_color="orange", opacity=0.5,
                  annotation_text="Caution (-50%)", annotation_position="right")
    
    fig.update_layout(
        title="📉 Maximum Drawdown Comparison (Less Negative = Better)",
        xaxis_title="",
        yaxis_title="Max Drawdown %",
        height=CHART_HEIGHT,
        showlegend=False,
        xaxis_tickangle=-45,
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# CHART 4: RELIABILITY SCORE RANKING
# =============================================================================

def render_reliability_chart(results: dict, top_n: Optional[int] = None):
    """
    Render a horizontal bar chart of reliability scores.
    """
    df = results_to_dataframe(results)
    df = df.sort_values("Reliability", ascending=True)
    
    if top_n:
        df = df.tail(top_n)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=df["Ticker"],
        x=df["Reliability"],
        orientation='h',
        marker_color=df["Color"],
        text=df.apply(lambda row: f"{row['Reliability']:.1f} ({row['Grade']})", axis=1),
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Reliability: %{x:.1f}<br>"
            "<extra></extra>"
        )
    ))
    
    # Add threshold lines
    fig.add_vline(x=65, line_dash="dash", line_color="blue", opacity=0.5,
                  annotation_text="B Grade (65)")
    fig.add_vline(x=50, line_dash="dash", line_color="orange", opacity=0.5,
                  annotation_text="C Grade (50)")
    
    fig.update_layout(
        title="🏆 Reliability Score Ranking",
        xaxis_title="Reliability Score (0-100)",
        yaxis_title="",
        height=max(400, len(df) * 28),
        showlegend=False,
        xaxis=dict(range=[0, 105]),
        margin=dict(l=10, r=100, t=50, b=30),
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# CHART 5: GRADE DISTRIBUTION PIE CHART
# =============================================================================

def render_grade_pie_chart(results: dict):
    """
    Render a pie chart showing grade distribution.
    """
    df = results_to_dataframe(results)
    grade_counts = df["Grade"].value_counts().sort_index()
    
    fig = go.Figure(data=[go.Pie(
        labels=grade_counts.index,
        values=grade_counts.values,
        marker_colors=[GRADE_COLORS.get(g, "#95a5a6") for g in grade_counts.index],
        hole=0.4,
        textinfo='label+value',
        texttemplate='%{label}: %{value}',
        hovertemplate="Grade %{label}<br>Count: %{value}<br>%{percent}<extra></extra>"
    )])
    
    fig.update_layout(
        title="📊 Grade Distribution",
        height=400,
        showlegend=True,
        legend_title="Grade",
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# CHART 6: VOLATILITY VS DRAWDOWN SCATTER
# =============================================================================

def render_volatility_drawdown_chart(results: dict):
    """
    Render scatter plot of Volatility vs Max Drawdown.
    Shows relationship between daily volatility and worst-case scenarios.
    """
    df = results_to_dataframe(results)
    
    fig = px.scatter(
        df,
        x="Volatility %",
        y="Max Drawdown %",
        color="Grade",
        color_discrete_map=GRADE_COLORS,
        hover_name="Ticker",
        hover_data={
            "Name": True,
            "CAGR %": ":.2f",
            "Reliability": ":.1f",
        },
        title="⚠️ Volatility vs Maximum Drawdown",
    )
    
    fig.update_layout(
        height=CHART_HEIGHT,
        xaxis_title="Annual Volatility %",
        yaxis_title="Maximum Drawdown %",
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# COMBINED METRICS CHART
# =============================================================================

def render_metrics_comparison(results: dict, selected_tickers: Optional[List[str]] = None):
    """
    Render a radar/spider chart comparing multiple metrics for selected assets.
    """
    df = results_to_dataframe(results)
    
    if selected_tickers:
        df = df[df["Ticker"].isin(selected_tickers)]
    
    if len(df) == 0:
        st.warning("No assets selected for comparison.")
        return
    
    if len(df) > 8:
        st.info(f"Showing top 8 assets by reliability (out of {len(df)} selected)")
        df = df.nlargest(8, "Reliability")
    
    # Normalize metrics to 0-100 scale for radar chart
    df_norm = df.copy()
    
    # CAGR: Normalize to 0-100 (assuming -10% to 30% range)
    df_norm["CAGR Score"] = ((df["CAGR %"] + 10) / 40 * 100).clip(0, 100)
    
    # Volatility: Invert (lower is better), normalize
    df_norm["Stability Score"] = (100 - (df["Volatility %"] / 50 * 100)).clip(0, 100)
    
    # Drawdown: Invert (less negative is better), normalize
    df_norm["Drawdown Score"] = (100 + df["Max Drawdown %"]).clip(0, 100)
    
    # Reliability is already 0-100
    df_norm["Reliability Score"] = df["Reliability"]
    
    # 5yr Positive: Already percentage
    df_norm["Consistency Score"] = df["5yr Positive %"].fillna(50)
    
    categories = ["CAGR Score", "Stability Score", "Drawdown Score", 
                  "Reliability Score", "Consistency Score"]
    
    fig = go.Figure()
    
    for _, row in df_norm.iterrows():
        values = [row[cat] for cat in categories]
        values.append(values[0])  # Close the radar
        
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=categories + [categories[0]],
            name=row["Ticker"],
            fill='toself',
            opacity=0.6,
        ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        title="🎯 Multi-Metric Comparison (Radar Chart)",
        height=500,
        showlegend=True,
    )
    
    st.plotly_chart(fig, use_container_width=True)


# =============================================================================
# MAIN CHARTS SECTION RENDERER
# =============================================================================

def render_charts_section(results: dict):
    """
    Render the complete charts section with tabs for different visualizations.
    """
    if not results:
        st.warning("No results to visualize. Run an analysis first.")
        return
    
    st.header("📊 Interactive Charts")
    
    # Chart selection tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Risk-Return",
        "📊 CAGR Ranking", 
        "📉 Drawdowns",
        "🏆 Reliability",
        "🎯 Compare"
    ])
    
    with tab1:
        st.markdown("**Bubble size = Reliability Score | Color = Grade**")
        st.markdown("*Best assets are in the upper-left quadrant (high return, low risk)*")
        
        # Expandable legend
        with st.expander("ℹ️ How to read this chart"):
            st.markdown("""
            - **X-axis (Volatility):** How much prices swing — lower is more stable
            - **Y-axis (CAGR):** Average annual return — higher is better
            - **Bubble size:** Larger = higher reliability score
            - **Bubble color:** Grade (🟢 A/B = Good, 🟠 C = Average, 🔴 D/F = Poor)
            - **Dashed lines:** Median values — divides assets into quadrants
            - **Best position:** Upper-left (high return + low risk)
            - **Worst position:** Lower-right (low return + high risk)
            """)
        
        render_risk_return_chart(results)
    
    with tab2:
        # Options for CAGR chart
        col1, col2 = st.columns([3, 1])
        with col2:
            show_all_cagr = st.checkbox("Show all assets", value=len(results) <= 20, key="cagr_all")
        
        # Expandable legend
        with st.expander("ℹ️ How to read this chart"):
            st.markdown("""
            - **Bar length:** Compound Annual Growth Rate (%)
            - **Bar color:** Based on grade (🟢 Good, 🔵 Above Avg, 🟠 Average, 🔴 Below Avg)
            - **Longer bars = higher returns:** But also consider risk!
            - **Compare similar types:** Don't compare bonds to growth stocks
            """)
        
        if show_all_cagr or len(results) <= 20:
            render_cagr_chart(results)
        else:
            render_cagr_chart(results, top_n=20)
            st.caption(f"Showing top 20 of {len(results)} assets. Check 'Show all' to see more.")
    
    with tab3:
        col1, col2 = st.columns([3, 1])
        with col2:
            show_all_dd = st.checkbox("Show all assets", value=len(results) <= 20, key="dd_all")
        
        # Expandable legend
        with st.expander("ℹ️ How to read this chart"):
            st.markdown("""
            - **Bar length:** Worst peak-to-trough decline (%)
            - **Closer to 0% is better:** Smaller drops are less painful
            - **🟢 Green (> -25%):** Small drawdowns — stable
            - **🔵 Blue (-25% to -40%):** Moderate drawdowns
            - **🟠 Orange (-40% to -55%):** Significant drawdowns
            - **🔴 Red (< -55%):** Severe drawdowns — could you hold through this?
            - **Dashed lines:** Quality thresholds
            """)
        
        if show_all_dd or len(results) <= 20:
            render_drawdown_chart(results)
        else:
            render_drawdown_chart(results, top_n=20)
            st.caption(f"Showing 20 of {len(results)} assets (best drawdowns). Check 'Show all' to see more.")
    
    with tab4:
        col1, col2 = st.columns([3, 1])
        with col2:
            show_all_rel = st.checkbox("Show all assets", value=len(results) <= 20, key="rel_all")
        
        # Expandable legend
        with st.expander("ℹ️ How to read this chart"):
            st.markdown("""
            - **Bar length:** Reliability score (0-100)
            - **Higher = more reliable:** Based on risk-adjusted returns
            - **Score components:** Sharpe ratio (40%) + Drawdown (30%) + Consistency (30%)
            - **Dashed lines:** Grade thresholds (65 = B grade, 50 = C grade)
            - **Grade shown in text:** Letter grade in parentheses
            """)
        
        if show_all_rel or len(results) <= 20:
            render_reliability_chart(results)
        else:
            render_reliability_chart(results, top_n=20)
            st.caption(f"Showing top 20 of {len(results)} assets. Check 'Show all' to see more.")
    
    with tab5:
        st.markdown("**Select assets to compare on a radar chart:**")
        
        # Expandable legend
        with st.expander("ℹ️ How to read this chart"):
            st.markdown("""
            - **Radar chart:** Each axis is a different metric (normalized 0-100)
            - **Larger area = better overall:** Balanced across all metrics
            - **CAGR Score:** Return performance
            - **Stability Score:** Inverse of volatility (higher = less volatile)
            - **Drawdown Score:** How small the worst drop was
            - **Reliability Score:** Overall quality rating
            - **Consistency Score:** % of positive 5-year periods
            - **Compare shapes:** See which assets excel in which areas
            """)
        
        # Multi-select for comparison
        all_tickers = sorted([t for t in results.keys()])
        
        # Default to top 5 by reliability
        default_tickers = sorted(results.keys(), 
                                 key=lambda x: results[x].reliability_score, 
                                 reverse=True)[:5]
        
        selected = st.multiselect(
            "Select assets to compare (max 8)",
            all_tickers,
            default=default_tickers,
            max_selections=8,
            key="radar_select"
        )
        
        if selected:
            render_metrics_comparison(results, selected)
        else:
            st.info("Select at least one asset to see the comparison.")


# =============================================================================
# STANDALONE TEST MODE
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(page_title="Charts Test", page_icon="📊", layout="wide")
    
    st.title("📊 Charts Component Test")
    
    try:
        from step1_data_fetcher import fetch_asset_data
        from step2_calculation_engine import analyze_all_assets
        
        if st.button("Load Sample Data"):
            with st.spinner("Fetching and analyzing..."):
                data = fetch_asset_data(["SCHD", "VYM", "O", "JEPI", "VTI", "SPY", "QQQ", "VOO"])
                results = analyze_all_assets(data)
                st.session_state.chart_test_results = results
        
        if "chart_test_results" in st.session_state:
            render_charts_section(st.session_state.chart_test_results)
    
    except ImportError as e:
        st.error(f"Import error: {e}")
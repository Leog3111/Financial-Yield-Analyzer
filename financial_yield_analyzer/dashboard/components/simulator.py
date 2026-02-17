"""
Simulator UI Component
=======================
User interface components for the Investment Simulator.

Features:
- Parameter input forms
- Results display cards
- Interactive growth chart
- Year-by-year breakdown table
- Scenario comparison

This component works with simulation_engine.py for calculations.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import sys
from pathlib import Path

# =============================================================================
# PATH SETUP
# =============================================================================

DASHBOARD_DIR = Path(__file__).parent.parent
PROJECT_ROOT = DASHBOARD_DIR.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import simulation engine
try:
    from simulation_engine import (
        project_investment,
        backtest_investment,
        calculate_future_value_table,
        compare_return_scenarios,
        SimulationResult
    )
    SIMULATION_AVAILABLE = True
except ImportError as e:
    SIMULATION_AVAILABLE = False
    IMPORT_ERROR = str(e)

# Import data fetcher for backtests
try:
    from step1_data_fetcher import fetch_asset_data
    DATA_FETCHER_AVAILABLE = True
except ImportError:
    DATA_FETCHER_AVAILABLE = False


# =============================================================================
# STYLING CONSTANTS
# =============================================================================

COLORS = {
    "primary": "#3498db",
    "success": "#2ecc71",
    "warning": "#f39c12",
    "danger": "#e74c3c",
    "info": "#9b59b6",
    "light_bg": "#f8f9fa",
    "dark_text": "#2c3e50",
    "muted_text": "#7f8c8d"
}


# =============================================================================
# INPUT COMPONENTS
# =============================================================================

def render_simulation_mode_selector() -> str:
    """Render the simulation mode selector."""
    st.markdown("### 🎯 Simulation Mode")
    
    mode = st.radio(
        "Choose simulation type",
        ["📈 Future Projection", "📜 Historical Backtest"],
        horizontal=True,
        help="Projection uses estimated returns. Backtest uses actual historical prices."
    )
    
    if "Projection" in mode:
        st.info("💡 **Future Projection** estimates growth using a fixed annual return rate. Great for retirement planning!")
    else:
        st.info("💡 **Historical Backtest** shows what would have happened if you invested in the past using real prices.")
    
    return "projection" if "Projection" in mode else "backtest"


def render_projection_inputs() -> Dict:
    """Render input form for future projection."""
    
    st.markdown("### 💰 Investment Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        initial_investment = st.number_input(
            "Starting Investment ($)",
            min_value=0,
            max_value=10_000_000,
            value=10000,
            step=1000,
            help="How much you're starting with"
        )
        
        recurring_amount = st.number_input(
            "Recurring Contribution ($)",
            min_value=0,
            max_value=100_000,
            value=500,
            step=50,
            help="Amount to add regularly"
        )
    
    with col2:
        frequency = st.selectbox(
            "Contribution Frequency",
            ["Monthly", "Weekly", "Yearly"],
            index=0,
            help="How often you add money"
        )
        
        years = st.slider(
            "Investment Horizon (Years)",
            min_value=1,
            max_value=50,
            value=20,
            help="How long you plan to invest"
        )
    
    st.markdown("### 📊 Expected Returns")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        annual_return = st.slider(
            "Expected Annual Return (%)",
            min_value=0.0,
            max_value=20.0,
            value=10.0,
            step=0.5,
            help="Historical S&P 500 average is ~10%. Be conservative for planning."
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if annual_return >= 12:
            st.warning("🔥 Optimistic")
        elif annual_return >= 8:
            st.success("✅ Reasonable")
        elif annual_return >= 5:
            st.info("📊 Conservative")
        else:
            st.caption("💤 Very Safe")
    
    # Reference benchmarks
    with st.expander("📚 Historical Return Benchmarks"):
        st.markdown("""
        | Asset Class | Historical Return |
        |-------------|-------------------|
        | S&P 500 (Long-term) | ~10% |
        | Total Stock Market | ~9-10% |
        | Bonds (Aggregate) | ~4-5% |
        | 60/40 Portfolio | ~7-8% |
        | High Dividend ETFs | ~8-10% |
        | T-Bills / Money Market | ~2-4% |
        
        *Past performance doesn't guarantee future results*
        """)
    
    return {
        "initial_investment": initial_investment,
        "recurring_amount": recurring_amount,
        "frequency": frequency.lower(),
        "years": years,
        "annual_return": annual_return
    }


def render_backtest_inputs(available_tickers: List[str] = None) -> Dict:
    """Render input form for historical backtest."""
    
    st.markdown("### 📜 Backtest Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Ticker selection
        if available_tickers and len(available_tickers) > 0:
            ticker = st.selectbox(
                "Select Asset",
                available_tickers,
                help="Choose from your analyzed assets"
            )
        else:
            ticker = st.text_input(
                "Enter Ticker Symbol",
                value="VOO",
                help="Enter a valid stock/ETF ticker"
            ).upper()
        
        initial_investment = st.number_input(
            "Starting Investment ($)",
            min_value=0,
            max_value=10_000_000,
            value=10000,
            step=1000,
            help="How much you started with"
        )
    
    with col2:
        recurring_amount = st.number_input(
            "Recurring Contribution ($)",
            min_value=0,
            max_value=100_000,
            value=500,
            step=50,
            help="Amount added regularly"
        )
        
        frequency = st.selectbox(
            "Contribution Frequency",
            ["Monthly", "Weekly", "Yearly"],
            index=0,
            help="How often you added money"
        )
    
    st.markdown("### 📅 Time Period")
    
    col1, col2 = st.columns(2)
    
    # Default to 10 years ago
    default_start = datetime.now() - timedelta(days=10*365)
    default_end = datetime.now()
    
    with col1:
        start_date = st.date_input(
            "Start Date",
            value=default_start,
            min_value=datetime(1990, 1, 1),
            max_value=datetime.now() - timedelta(days=30),
            help="When you started investing"
        )
    
    with col2:
        end_date = st.date_input(
            "End Date",
            value=default_end,
            min_value=start_date + timedelta(days=30),
            max_value=datetime.now(),
            help="When to end the simulation"
        )
    
    return {
        "ticker": ticker,
        "initial_investment": initial_investment,
        "recurring_amount": recurring_amount,
        "frequency": frequency.lower(),
        "start_date": datetime.combine(start_date, datetime.min.time()),
        "end_date": datetime.combine(end_date, datetime.min.time())
    }


# =============================================================================
# RESULTS DISPLAY COMPONENTS
# =============================================================================

def render_results_summary(result: SimulationResult):
    """Render the main results summary cards."""
    
    st.markdown("### 🎉 Simulation Results")
    
    # Mode indicator
    if result.mode == "projection":
        mode_label = f"📈 Future Projection ({result.assumed_annual_return}% annual return)"
    else:
        mode_label = f"📜 Historical Backtest ({result.ticker})"
    
    st.markdown(f"**Mode:** {mode_label}")
    st.markdown(f"**Period:** {result.start_date.strftime('%b %Y')} → {result.end_date.strftime('%b %Y')} ({result.years:.1f} years)")
    
    st.markdown("---")
    
    # Main metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "💵 Total Invested",
            f"${result.total_invested:,.0f}",
            help="Sum of all your contributions"
        )
    
    with col2:
        st.metric(
            "💰 Final Value",
            f"${result.final_value:,.0f}",
            delta=f"${result.total_gain:+,.0f}",
            help="What your portfolio is worth at the end"
        )
    
    with col3:
        st.metric(
            "📈 Total Return",
            f"{result.total_return_pct:+.1f}%",
            help="Total percentage gain on your investment"
        )
    
    with col4:
        st.metric(
            "📊 Annualized",
            f"{result.annualized_return_pct:.1f}%",
            help="Average annual return rate"
        )
    
    # Visual summary card
    gain_color = COLORS["success"] if result.total_gain >= 0 else COLORS["danger"]
    multiplier = result.final_value / result.total_invested if result.total_invested > 0 else 1
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {COLORS['primary']} 0%, {COLORS['info']} 100%);
        border-radius: 16px;
        padding: 24px;
        color: white;
        margin: 20px 0;
    ">
        <div style="text-align: center;">
            <div style="font-size: 16px; opacity: 0.9;">Your Money Grew To</div>
            <div style="font-size: 48px; font-weight: bold; margin: 10px 0;">
                ${result.final_value:,.0f}
            </div>
            <div style="font-size: 18px;">
                That's <strong>{multiplier:.1f}x</strong> your investment!
            </div>
            <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid rgba(255,255,255,0.3);">
                <span style="background: rgba(255,255,255,0.2); padding: 5px 15px; border-radius: 20px;">
                    💵 ${result.total_invested:,.0f} invested → 💰 ${result.final_value:,.0f} final
                </span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_growth_chart(result: SimulationResult):
    """Render the interactive growth chart."""
    
    st.markdown("### 📈 Growth Over Time")
    
    timeline = result.timeline.copy()
    
    if len(timeline) == 0:
        st.warning("No data available for chart")
        return
    
    # Create figure with two lines: invested vs portfolio value
    fig = go.Figure()
    
    # Portfolio value line
    fig.add_trace(go.Scatter(
        x=timeline["date"],
        y=timeline["portfolio_value"],
        mode="lines",
        name="Portfolio Value",
        line=dict(color=COLORS["success"], width=3),
        fill="tozeroy",
        fillcolor="rgba(46, 204, 113, 0.2)"
    ))
    
    # Total invested line
    fig.add_trace(go.Scatter(
        x=timeline["date"],
        y=timeline["cumulative_invested"],
        mode="lines",
        name="Total Invested",
        line=dict(color=COLORS["primary"], width=2, dash="dash")
    ))
    
    # Update layout
    fig.update_layout(
        title=None,
        xaxis_title="Date",
        yaxis_title="Value ($)",
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        margin=dict(l=0, r=0, t=30, b=0),
        yaxis=dict(tickprefix="$", tickformat=",.0f")
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Legend explanation
    st.caption("🟢 Green area = Portfolio Value | 🔵 Blue dashed = Money Invested")


def render_yearly_breakdown(result: SimulationResult):
    """Render the year-by-year breakdown table."""
    
    st.markdown("### 📊 Year-by-Year Breakdown")
    
    yearly = result.yearly_breakdown.copy()
    
    if len(yearly) == 0:
        st.warning("No yearly data available")
        return
    
    # Format the dataframe for display
    display_df = yearly.copy()
    
    # Format currency columns
    currency_cols = ["Start Value", "Contributions", "Growth", "End Value", "Total Invested", "Total Gain"]
    for col in currency_cols:
        if col in display_df.columns:
            display_df[col] = display_df[col].apply(lambda x: f"${x:,.0f}")
    
    # Format percentage
    if "Return %" in display_df.columns:
        display_df["Return %"] = display_df["Return %"].apply(lambda x: f"{x:+.1f}%")
    
    # Display table
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
    
    # Download option
    csv = yearly.to_csv(index=False)
    st.download_button(
        "📥 Download Breakdown (CSV)",
        csv,
        "yearly_breakdown.csv",
        "text/csv",
        key="download_yearly"
    )


def render_milestone_projections(inputs: Dict):
    """Render projections at different time milestones."""
    
    st.markdown("### 🎯 Milestone Projections")
    st.caption("See how your investment could grow at different time horizons")
    
    milestones = calculate_future_value_table(
        initial_investment=inputs["initial_investment"],
        recurring_amount=inputs["recurring_amount"],
        frequency=inputs["frequency"],
        annual_return_pct=inputs["annual_return"]
    )
    
    # Create visual cards
    cols = st.columns(len(milestones))
    
    for i, (idx, row) in enumerate(milestones.iterrows()):
        with cols[i]:
            st.markdown(f"""
            <div style="
                background-color: {COLORS['light_bg']};
                border-radius: 12px;
                padding: 15px;
                text-align: center;
                border-left: 4px solid {COLORS['primary']};
            ">
                <div style="font-size: 14px; color: {COLORS['muted_text']};">Year {int(row['Years'])}</div>
                <div style="font-size: 22px; font-weight: bold; color: {COLORS['success']};">
                    ${row['Portfolio Value']:,.0f}
                </div>
                <div style="font-size: 12px; color: {COLORS['muted_text']};">
                    ${row['Total Invested']:,.0f} invested
                </div>
            </div>
            """, unsafe_allow_html=True)


def render_scenario_comparison(inputs: Dict):
    """Render comparison of different return rate scenarios."""
    
    st.markdown("### 🔄 Return Rate Scenarios")
    st.caption("What if returns are higher or lower than expected?")
    
    scenarios = compare_return_scenarios(
        initial_investment=inputs["initial_investment"],
        recurring_amount=inputs["recurring_amount"],
        frequency=inputs["frequency"],
        years=inputs["years"],
        return_rates=[4, 6, 8, 10, 12]
    )
    
    # Create bar chart
    fig = px.bar(
        scenarios,
        x="Annual Return",
        y="Portfolio Value",
        color="Portfolio Value",
        color_continuous_scale=["#e74c3c", "#f39c12", "#2ecc71"],
        text=scenarios["Portfolio Value"].apply(lambda x: f"${x:,.0f}")
    )
    
    fig.update_traces(textposition="outside")
    fig.update_layout(
        showlegend=False,
        coloraxis_showscale=False,
        yaxis=dict(tickprefix="$", tickformat=",.0f"),
        margin=dict(l=0, r=0, t=30, b=0)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show table
    display_df = scenarios.copy()
    display_df["Total Invested"] = display_df["Total Invested"].apply(lambda x: f"${x:,.0f}")
    display_df["Portfolio Value"] = display_df["Portfolio Value"].apply(lambda x: f"${x:,.0f}")
    display_df["Total Gain"] = display_df["Total Gain"].apply(lambda x: f"${x:,.0f}")
    display_df["Gain Multiple"] = display_df["Gain Multiple"].apply(lambda x: f"{x:.2f}x")
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)


# =============================================================================
# MAIN SIMULATOR COMPONENT
# =============================================================================

def render_simulator(analysis_results: Dict = None):
    """
    Render the complete investment simulator.
    
    Args:
        analysis_results: Optional dict of AssetAnalysis objects from main dashboard
                         Used to populate ticker dropdown for backtests
    """
    
    if not SIMULATION_AVAILABLE:
        st.error(f"Simulation engine not available: {IMPORT_ERROR}")
        return
    
    st.title("📈 Investment Simulator")
    st.markdown("*See how your investments could grow over time*")
    
    st.markdown("---")
    
    # Mode selection
    mode = render_simulation_mode_selector()
    
    st.markdown("---")
    
    # Get available tickers from analysis results
    available_tickers = list(analysis_results.keys()) if analysis_results else []
    
    # Render appropriate input form
    if mode == "projection":
        inputs = render_projection_inputs()
        
        # Run simulation button
        st.markdown("---")
        if st.button("🚀 Calculate Projection", type="primary", use_container_width=True):
            with st.spinner("Calculating..."):
                result = project_investment(
                    initial_investment=inputs["initial_investment"],
                    recurring_amount=inputs["recurring_amount"],
                    frequency=inputs["frequency"],
                    annual_return_pct=inputs["annual_return"],
                    years=inputs["years"]
                )
                st.session_state.simulation_result = result
                st.session_state.simulation_inputs = inputs
    
    else:  # backtest
        inputs = render_backtest_inputs(available_tickers)
        
        # Run simulation button
        st.markdown("---")
        if st.button("🚀 Run Backtest", type="primary", use_container_width=True):
            if not DATA_FETCHER_AVAILABLE:
                st.error("Data fetcher not available. Cannot run backtest.")
            else:
                with st.spinner(f"Fetching {inputs['ticker']} data and running backtest..."):
                    try:
                        # Fetch price data
                        data = fetch_asset_data([inputs["ticker"]])
                        
                        if inputs["ticker"] not in data or data[inputs["ticker"]] is None:
                            st.error(f"Could not fetch data for {inputs['ticker']}. Please check the ticker symbol.")
                        else:
                            # Get the price data - the fetcher returns 'prices' not 'history'
                            asset_data = data[inputs["ticker"]]
                            
                            # Check what keys are available
                            if "prices" in asset_data:
                                price_df = asset_data["prices"]
                            elif "history" in asset_data:
                                price_df = asset_data["history"]
                            else:
                                # Maybe the whole thing is the DataFrame
                                price_df = asset_data if isinstance(asset_data, pd.DataFrame) else None
                            
                            if price_df is None or (hasattr(price_df, 'empty') and price_df.empty):
                                st.error(f"No price data available for {inputs['ticker']}")
                            else:
                                result = backtest_investment(
                                    price_data=price_df,
                                    ticker=inputs["ticker"],
                                    initial_investment=inputs["initial_investment"],
                                    recurring_amount=inputs["recurring_amount"],
                                    frequency=inputs["frequency"],
                                    start_date=inputs["start_date"],
                                    end_date=inputs["end_date"]
                                )
                                st.session_state.simulation_result = result
                                st.session_state.simulation_inputs = inputs
                    
                    except Exception as e:
                        st.error(f"Error running backtest: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
    
    # Display results if available
    if "simulation_result" in st.session_state:
        result = st.session_state.simulation_result
        
        st.markdown("---")
        
        # Results summary
        render_results_summary(result)
        
        # Growth chart
        render_growth_chart(result)
        
        # Yearly breakdown
        render_yearly_breakdown(result)
        
        # Additional projections (only for projection mode)
        if result.mode == "projection" and "simulation_inputs" in st.session_state:
            inputs = st.session_state.simulation_inputs
            
            st.markdown("---")
            render_milestone_projections(inputs)
            
            st.markdown("---")
            render_scenario_comparison(inputs)
    
    # Disclaimer
    st.markdown("---")
    st.warning("""
    ⚠️ **Important Disclaimer**
    
    This simulator is for educational purposes only. Projections are based on assumptions 
    and historical data, not guarantees of future performance.
    
    - Past performance does not guarantee future results
    - Actual returns will vary and may be negative
    - This is not financial advice
    - Consult a licensed financial advisor for personalized guidance
    """)


# =============================================================================
# STANDALONE TEST
# =============================================================================

if __name__ == "__main__":
    st.set_page_config(
        page_title="Simulator Test",
        page_icon="📈",
        layout="wide"
    )
    
    render_simulator()
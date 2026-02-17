"""
Dashboard Configuration
=======================
Central settings file for the Financial Yield Analyzer Dashboard.
Edit this file to customize defaults, add ticker presets, and adjust display settings.

This keeps all "magic numbers" and settings in one place for easy maintenance.
"""

# =============================================================================
# TICKER PRESETS
# =============================================================================
# Add your favorite ticker groups here. These appear in the sidebar dropdown.
# Format: "Group Name": ["TICKER1", "TICKER2", ...]

TICKER_PRESETS = {
    "Dividend ETFs": [
        "SCHD",   # Schwab US Dividend Equity
        "VYM",    # Vanguard High Dividend Yield
        "DVY",    # iShares Select Dividend
        "HDV",    # iShares Core High Dividend
        "DGRO",   # iShares Core Dividend Growth
        "VIG",    # Vanguard Dividend Appreciation
        "SDY",    # SPDR S&P Dividend
    ],
    
    "Income ETFs": [
        "JEPI",   # JPMorgan Equity Premium Income
        "JEPQ",   # JPMorgan Nasdaq Equity Premium Income
        "DIVO",   # Amplify CWP Enhanced Dividend Income
        "QYLD",   # Global X NASDAQ 100 Covered Call
        "XYLD",   # Global X S&P 500 Covered Call
    ],
    
    "REITs": [
        "O",      # Realty Income
        "MAIN",   # Main Street Capital
        "STAG",   # STAG Industrial
        "NNN",    # NNN REIT
        "WPC",    # W.P. Carey
        "VICI",   # VICI Properties
    ],
    
    "Broad Market": [
        "VTI",    # Vanguard Total Stock Market
        "SPY",    # S&P 500 ETF
        "QQQ",    # Nasdaq 100
        "IWM",    # Russell 2000
        "VEA",    # Vanguard FTSE Developed Markets
    ],
    
    "Growth ETFs": [
        "QQQ",    # Nasdaq 100
        "VGT",    # Vanguard Information Technology
        "SMH",    # VanEck Semiconductor
        "ARKK",   # ARK Innovation
        "XLK",    # Technology Select Sector
    ],
    
    "My Watchlist": [
        # Add your personal favorites here
        "SCHD",
        "O",
        "VTI",
    ],
}

# Default tickers shown when the dashboard first loads
DEFAULT_TICKERS = ["SCHD", "VYM", "O", "JEPI", "VTI", "SPY"]


# =============================================================================
# DISPLAY SETTINGS
# =============================================================================

# Color coding thresholds for the results table
GRADE_COLORS = {
    "A": "#2ecc71",   # Green
    "B": "#3498db",   # Blue
    "C": "#f39c12",   # Orange
    "D": "#e67e22",   # Dark Orange
    "F": "#e74c3c",   # Red
}

# Reliability score color thresholds
RELIABILITY_THRESHOLDS = {
    "excellent": 75,   # Score >= 75 shows green
    "good": 60,        # Score >= 60 shows blue
    "moderate": 45,    # Score >= 45 shows orange
    "poor": 0,         # Score < 45 shows red
}

# CAGR color thresholds (percentage)
CAGR_THRESHOLDS = {
    "excellent": 12,   # CAGR >= 12% shows green
    "good": 8,         # CAGR >= 8% shows blue
    "moderate": 5,     # CAGR >= 5% shows orange
    "poor": 0,         # CAGR < 5% shows red
}

# Max drawdown color thresholds (negative percentages)
DRAWDOWN_THRESHOLDS = {
    "excellent": -20,  # Drawdown >= -20% shows green
    "good": -35,       # Drawdown >= -35% shows blue
    "moderate": -50,   # Drawdown >= -50% shows orange
    "poor": -100,      # Drawdown < -50% shows red
}


# =============================================================================
# CHART SETTINGS
# =============================================================================

# Default chart height in pixels
CHART_HEIGHT = 500

# Color palette for line charts (up to 10 assets)
CHART_COLORS = [
    "#2ecc71",  # Green
    "#3498db",  # Blue
    "#9b59b6",  # Purple
    "#e74c3c",  # Red
    "#f39c12",  # Orange
    "#1abc9c",  # Teal
    "#e91e63",  # Pink
    "#00bcd4",  # Cyan
    "#ff5722",  # Deep Orange
    "#795548",  # Brown
]


# =============================================================================
# ANALYSIS DEFAULTS
# =============================================================================

# Default filter settings
DEFAULT_MIN_RELIABILITY = 0      # Minimum reliability score (0-100)
DEFAULT_MIN_CAGR = 0             # Minimum CAGR percentage
DEFAULT_MAX_DRAWDOWN = -100      # Maximum acceptable drawdown percentage

# Time period options (in years, None = all available data)
TIME_PERIOD_OPTIONS = {
    "All Available": None,
    "20 Years": 20,
    "15 Years": 15,
    "10 Years": 10,
    "5 Years": 5,
    "3 Years": 3,
    "1 Year": 1,
}


# =============================================================================
# APP SETTINGS
# =============================================================================

# Page configuration
PAGE_TITLE = "Financial Yield Analyzer"
PAGE_ICON = "📊"
LAYOUT = "wide"  # "wide" or "centered"

# Sidebar width (doesn't directly control width but affects content)
SIDEBAR_STATE = "expanded"  # "expanded" or "collapsed"
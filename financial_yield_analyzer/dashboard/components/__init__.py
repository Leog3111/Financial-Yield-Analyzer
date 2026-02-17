"""
Dashboard Components Package
============================
This file makes the 'components' folder a Python package,
allowing clean imports like: from components import input_panel

Each component is designed to be:
1. Independent - can be tested alone
2. Reusable - can be used in multiple places
3. Swappable - easy to replace with an upgraded version
"""

# Import components for easy access
# As we add more components, we'll add them here
from . import input_panel
from . import results_table
from . import charts
from . import filters
from . import export_tools
from . import help_section
from . import period_analysis
from . import simulator

# Version tracking
__version__ = "1.3.0"  # Phase 3: Investment Simulator
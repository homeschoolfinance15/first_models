"""
Convenience wrapper: get sample city data as JSON from a single city/state string.

Usage:
    from first_model.city_sample import get_city_sample
    json_str = get_city_sample("waco,Tx")
"""

import sys
from pathlib import Path

# Ensure project root is on path so scraper package can be imported
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from scraper.data_gather.city_sample_query import get_city_sample

__all__ = ["get_city_sample"]

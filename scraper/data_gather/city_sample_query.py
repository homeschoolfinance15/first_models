"""
Single-city sample query: runs all scraper scripts for one city/state and returns
combined data as JSON (no files written).

Usage:
    from scraper.data_gather.city_sample_query import get_city_sample
    json_str = get_city_sample("waco,Tx")

    # Or from project root:
    python -m scraper.data_gather.city_sample_query waco,Tx

Note: On Windows, if you see encoding errors from sub-scripts, set
PYTHONIOENCODING=utf-8 or run in a terminal that supports UTF-8.
"""

import json
import importlib.util
import sys
from pathlib import Path

# Project root (parent of scraper/)
_SCRAPER_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRAPER_DIR.parent.parent

# When run as script, ensure project root is on path so package imports work
if __name__ == "__main__" and str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

# Fallback when geo fails (e.g. geopy not installed)
_STATE_REGIONS = {
    "CT": "Northeast", "ME": "Northeast", "MA": "Northeast", "NH": "Northeast",
    "RI": "Northeast", "VT": "Northeast", "NJ": "Northeast", "NY": "Northeast", "PA": "Northeast",
    "IL": "Midwest", "IN": "Midwest", "MI": "Midwest", "OH": "Midwest", "WI": "Midwest",
    "IA": "Midwest", "KS": "Midwest", "MN": "Midwest", "MO": "Midwest", "NE": "Midwest",
    "ND": "Midwest", "SD": "Midwest",
    "DE": "South", "FL": "South", "GA": "South", "MD": "South", "NC": "South",
    "SC": "South", "VA": "South", "DC": "South", "WV": "South", "AL": "South",
    "KY": "South", "MS": "South", "TN": "South", "AR": "South", "LA": "South",
    "OK": "South", "TX": "South",
    "AZ": "West", "CO": "West", "ID": "West", "MT": "West", "NV": "West",
    "NM": "West", "UT": "West", "WY": "West", "AK": "West", "CA": "West",
    "HI": "West", "OR": "West", "WA": "West",
}
_TYPICAL_SQFT = {"Northeast": 1800, "Midwest": 2000, "South": 2200, "West": 1900}


def _estimate_ppsf_from_value(median_value: float, state_abbr: str) -> float:
    """Estimate price per sqft from median value and region-typical home size."""
    region = _STATE_REGIONS.get((state_abbr or "").upper(), "South")
    typical = _TYPICAL_SQFT.get(region, 2200)
    if median_value > 800_000:
        typical *= 0.85
    elif median_value > 500_000:
        typical *= 0.95
    return median_value / typical


def _parse_city_state(input_str: str) -> tuple:
    """Parse 'city,state' (e.g. 'waco,Tx') -> (city_name, state_abbr)."""
    input_str = (input_str or "").strip()
    if "," not in input_str:
        raise ValueError("Input must be 'city,state' (e.g. 'waco,Tx')")
    parts = input_str.split(",", 1)
    city = parts[0].strip().title()
    state = parts[1].strip().upper()
    if len(state) == 2:
        pass
    elif len(state) > 2:
        # Allow "Texas" -> TX via simple map
        state_map = {
            "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR",
            "california": "CA", "colorado": "CO", "connecticut": "CT", "delaware": "DE",
            "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
            "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS",
            "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
            "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS",
            "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
            "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY",
            "north carolina": "NC", "north dakota": "ND", "ohio": "OH", "oklahoma": "OK",
            "oregon": "OR", "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC",
            "south dakota": "SD", "tennessee": "TN", "texas": "TX", "utah": "UT",
            "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV",
            "wisconsin": "WI", "wyoming": "WY", "district of columbia": "DC",
        }
        state = state_map.get(state.lower(), state[:2].upper())
    if not city or not state:
        raise ValueError("Could not parse city and state from input")
    return city, state


def _load_citydata_scraper():
    """Load CityDataScraper from city-dotscaper.com.py (filename has hyphen)."""
    spec = importlib.util.spec_from_file_location(
        "citydata_scraper",
        _SCRAPER_DIR / "city-dotscaper.com.py"
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules["citydata_scraper"] = mod
    spec.loader.exec_module(mod)
    return mod.CityDataScraper


def get_city_sample(city_state: str, verbose: bool = False) -> str:
    """
    Run all scraper scripts for one city/state and return combined data as JSON.

    Args:
        city_state: String like "waco,Tx" or "Austin, TX".
        verbose: If True, print progress (e.g. "Scraping city-data..."). Default False.

    Returns:
        JSON string (one object with all available fields). Does not write to any dataset.
    """
    city, state = _parse_city_state(city_state)
    out = {"City": city, "State": state}

    # ----- 1. City-data.com (demographics, income, unemployment, etc.) -----
    try:
        CityDataScraper = _load_citydata_scraper()
        scraper_citydata = CityDataScraper()
        cd = scraper_citydata.scrape_city(city, state)
        if "error" not in cd:
            for k, v in cd.items():
                if k not in ("city", "state", "url"):
                    out[k] = v
        else:
            out["citydata_error"] = cd.get("error", "Unknown error")
    except Exception as e:
        out["citydata_error"] = str(e)

    # ----- 2. Geo/Census (region, population, metro distance, lat/long) -----
    try:
        from . import cluadegeo
        collector = cluadegeo.CityDataCollector()
        geo = collector.process_city(city, state)
        out["Region"] = geo.get("Region")
        out["Distance to Nearest Metro (miles)"] = geo.get("Distance to Nearest Metro (miles)")
        out["Nearest Metro"] = geo.get("Nearest Metro")
        out["City Type"] = geo.get("City Type")
        out["Latitude"] = geo.get("Latitude")
        out["Longitude"] = geo.get("Longitude")
        if geo.get("Population") is not None and out.get("Population") is None:
            out["Population"] = geo.get("Population")
    except Exception as e:
        out["geo_error"] = str(e)
        out["Region"] = _STATE_REGIONS.get(state)

    # ----- 3. Census (industry composition, tax rates) -----
    try:
        try:
            from .cencusscaaprer import (
                CensusDataScraper,
                STATE_FIPS,
                process_industry_data,
                process_tax_data,
                CENSUS_API_KEY,
            )
        except ImportError:
            from scraper.data_gather.cencusscaaprer import (
                CensusDataScraper,
                STATE_FIPS,
                process_industry_data,
                process_tax_data,
                CENSUS_API_KEY,
            )
        state_fips = STATE_FIPS.get(state)
        if state_fips and CENSUS_API_KEY:
            census_scraper = CensusDataScraper(CENSUS_API_KEY)
            census_scraper.get_acs_industry_data(state_fips, year=2022)
            census_scraper.get_tax_rate_data(state_fips, year=2022)
            city_key = None
            for key, row in census_scraper.industry_cache.items():
                if state_fips in key and city.lower() in (row.get("NAME") or "").lower():
                    city_key = key
                    break
            if city_key:
                ind_row = census_scraper.industry_cache[city_key]
                industries = process_industry_data(ind_row)
                if industries:
                    for k, v in industries.items():
                        if k not in ("City", "State"):
                            out[k] = v
                if city_key in census_scraper.tax_cache:
                    tax_row = census_scraper.tax_cache[city_key]
                    taxes = process_tax_data(tax_row)
                    if taxes:
                        for k, v in taxes.items():
                            if k not in ("City", "State"):
                                out[k] = v
        else:
            out["census_error"] = "Missing state FIPS or API key"
    except Exception as e:
        out["census_error"] = str(e)

    # ----- 4. Housing (Zillow via headless browser: median home value, price/sqft) -----
    try:
        try:
            from .zillow_headless_scraper import fetch_city_housing
        except ImportError:
            from scraper.data_gather.zillow_headless_scraper import fetch_city_housing
        housing = fetch_city_housing(city, state)
        out["Median Home Value ($)"] = housing.get("median_home_value")
        out["Price per Sq Ft ($)"] = housing.get("price_per_sqft")
        out["Price/SqFt Source"] = housing.get("ppsf_source")
        out["Data Date"] = housing.get("data_date")
        if housing.get("error"):
            out["housing_error"] = housing.get("error")
        # Fallback: use city-data median house value if Zillow returned nothing
        if out.get("Median Home Value ($)") is None and out.get("median_house_value") is not None:
            mv = out["median_house_value"]
            if 10_000 < mv < 20_000_000:
                out["Median Home Value ($)"] = mv
                out["Price per Sq Ft ($)"] = _estimate_ppsf_from_value(mv, state)
                out["Price/SqFt Source"] = "City-Data (estimated)"
    except Exception as e:
        out["housing_error"] = str(e)

    # Normalize for JSON (e.g. numpy types, NaN)
    for key in list(out.keys()):
        v = out[key]
        if v is not None and (isinstance(v, float) and (v != v or abs(v) == float("inf"))):
            out[key] = None
        elif hasattr(v, "item"):
            out[key] = v.item()
        elif hasattr(v, "tolist"):
            out[key] = v.tolist()

    return json.dumps(out, indent=2, default=str)


if __name__ == "__main__":
    import sys as _sys
    example = "waco,Tx" if len(_sys.argv) < 2 else _sys.argv[1]
    print(get_city_sample(example, verbose=True))

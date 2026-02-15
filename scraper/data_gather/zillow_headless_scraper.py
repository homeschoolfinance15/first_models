"""
Headless Zillow scraper using Playwright (Chromium).
Gets median/average home value from Zillow city pages that load data via JavaScript.

Requires: pip install playwright && playwright install chromium
"""

import re
from datetime import date
from typing import Dict, Optional

_REGION_MAP = {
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

MIN_VALUE = 30_000
MAX_VALUE = 5_000_000


def _city_slug(city: str) -> str:
    """Build Zillow URL slug: 'Waco' -> 'waco', 'San Antonio' -> 'san-antonio'."""
    return city.lower().replace(" ", "-").replace(".", "").strip()


def _estimate_price_per_sqft(median_value: float, state_abbr: str) -> float:
    """Estimate price per sqft from median value and region-typical home size."""
    region = _REGION_MAP.get((state_abbr or "").upper(), "South")
    typical = _TYPICAL_SQFT.get(region, 2200)
    if median_value > 800_000:
        typical *= 0.85
    elif median_value > 500_000:
        typical *= 0.95
    return median_value / typical


def _parse_value_from_text(text: str) -> Optional[float]:
    """Find first $XXX,XXX or $XXXXXX or $250K or $1.2M in plausible home-value range."""
    if not text:
        return None
    # $250K, $1.2M
    for match in re.finditer(r"\$\s*([0-9]+(?:\.[0-9]+)?)\s*([KkMm])", text):
        try:
            num = float(match.group(1))
            unit = (match.group(2) or "").upper()
            if unit == "K":
                value = num * 1000
            elif unit == "M":
                value = num * 1_000_000
            else:
                continue
            if MIN_VALUE <= value <= MAX_VALUE:
                return value
        except (ValueError, IndexError):
            continue
    # $123,456 or $123456
    for match in re.finditer(r"\$\s*([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]+)?)", text):
        try:
            raw = match.group(1).replace(",", "")
            value = float(raw)
            if MIN_VALUE <= value <= MAX_VALUE:
                return value
        except ValueError:
            continue
    return None


def fetch_city_housing(city_name: str, state_abbr: str) -> Dict:
    """
    Fetch median/average home value for a city from Zillow using headless Chrome.

    Returns:
        Dict with keys: median_home_value, price_per_sqft, ppsf_source, data_date, error.
        Missing or failed fields are None; error is set on failure.
    """
    result = {
        "median_home_value": None,
        "price_per_sqft": None,
        "ppsf_source": None,
        "data_date": str(date.today()),
        "error": None,
    }

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        result["error"] = "Playwright not installed. Run: pip install playwright && playwright install chromium"
        return result

    state = (state_abbr or "").upper().strip()
    slug = _city_slug(city_name)
    # Try main city page first; Zillow may show home value there or on home-values subpage
    urls_to_try = [
        f"https://www.zillow.com/{slug}-{state.lower()}/",
        f"https://www.zillow.com/home-values/{slug}-{state.lower()}/",
    ]

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 720},
                locale="en-US",
            )
            page = context.new_page()
            value = None

            try:
                for url in urls_to_try:
                    try:
                        page.goto(url, wait_until="load", timeout=18000)
                    except Exception:
                        page.goto(url, wait_until="domcontentloaded", timeout=18000)
                    page.wait_for_timeout(5000)

                    # Strategy 1: visible text
                    try:
                        text = page.locator("body").inner_text(timeout=5000)
                        value = _parse_value_from_text(text)
                    except Exception:
                        pass
                    if value is not None:
                        break

                    # Strategy 2: raw HTML (value may be in script/data)
                    try:
                        html = page.content()
                        value = _parse_value_from_text(html)
                    except Exception:
                        pass
                    if value is not None:
                        break

                    # Strategy 3: text near section labels
                    for phrase in ["Home value", "Average home", "Median home", "Typical home", "ZHVI", "home values"]:
                        try:
                            loc = page.get_by_text(phrase, exact=False).first
                            loc.wait_for(state="visible", timeout=1500)
                            block_text = loc.evaluate("el => el.closest('div')?.innerText || el.innerText || ''")
                            if block_text:
                                value = _parse_value_from_text(block_text)
                                if value is not None:
                                    break
                        except Exception:
                            continue
                    if value is not None:
                        break
                # end urls_to_try

                if value is not None:
                    result["median_home_value"] = value
                    result["price_per_sqft"] = _estimate_price_per_sqft(value, state)
                    result["ppsf_source"] = "Zillow (headless)"
            finally:
                browser.close()
    except Exception as e:
        result["error"] = str(e) if str(e).strip() else "Zillow headless scrape failed"

    return result

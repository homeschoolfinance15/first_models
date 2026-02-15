"""
CityData.com Web Scraper
Scrapes city-level data from city-data.com for home price prediction model.

Data scraped:
- Median household income
- Unemployment rate
- Cost of living index
- Population
- Median age
- Land area (sq mi)
- Population density (population per sq mi)
- Area classification (urban / suburban / rural)
- College education rate
- Homeownership rate
- Vacancy rate
- Average commute time
- Climate data (temperature, rainfall, sunshine)
- Air quality (AQI)

WARNING: Use responsibly
- Add delays between requests (2-5 seconds)
- Respect robots.txt
- Don't overload their servers
- For educational/research purposes only
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re
from typing import Dict, Optional
import random

class CityDataScraper:
    def __init__(self):
        self.base_url = "https://www.city-data.com/city/"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
    def construct_url(self, city_name: str, state_code: str) -> list:
        """
        Construct possible city-data.com URLs for a given city.
        Returns a list of possible URLs to try (some cities have variations).
        
        Examples:
        - Austin, TX -> https://www.city-data.com/city/Austin-Texas.html
        - Nashville, TN -> https://www.city-data.com/city/Nashville-Davidson-Tennessee.html
        - Boise, ID -> https://www.city-data.com/city/Boise-City-Idaho.html
        """
        # Map state codes to full names (with hyphens for multi-word states)
        state_names = {
            'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
            'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
            'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
            'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
            'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
            'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
            'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
            'NH': 'New-Hampshire', 'NJ': 'New-Jersey', 'NM': 'New-Mexico', 'NY': 'New-York',
            'NC': 'North-Carolina', 'ND': 'North-Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
            'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode-Island', 'SC': 'South-Carolina',
            'SD': 'South-Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah',
            'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West-Virginia',
            'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District-of-Columbia'
        }
        
        # Known city name variations (some cities have different official names)
        city_variations = {
            'Nashville': ['Nashville-Davidson', 'Nashville'],
            'Boise': ['Boise-City', 'Boise'],
            'Louisville': ['Louisville-Jefferson-County', 'Louisville'],
            'Augusta': ['Augusta-Richmond-County', 'Augusta'],
            'Athens': ['Athens-Clarke-County', 'Athens'],
            'Indianapolis': ['Indianapolis-city-balance', 'Indianapolis'],
            'Jacksonville': ['Jacksonville-city', 'Jacksonville'],
            'Lexington': ['Lexington-Fayette', 'Lexington'],
        }
        
        state_name = state_names.get(state_code.upper(), state_code)
        
        # Get possible city name variations
        variations = city_variations.get(city_name, [city_name])
        
        # Generate URLs for all variations
        urls = []
        for variation in variations:
            city_formatted = variation.replace(' ', '-')
            url = f"{self.base_url}{city_formatted}-{state_name}.html"
            urls.append(url)
        
        return urls
    
    def extract_number(self, text: str) -> Optional[float]:
        """Extract a number from text, handling commas and dollar signs."""
        if not text:
            return None
        
        # Remove common characters
        cleaned = text.replace('$', '').replace(',', '').replace('%', '').strip()
        
        # Try to extract number
        match = re.search(r'[-+]?\d*\.?\d+', cleaned)
        if match:
            try:
                return float(match.group())
            except ValueError:
                return None
        return None

    def classify_area_by_density(self, density_per_sq_mi: Optional[float]) -> Optional[str]:
        """
        Classify area as urban, suburban, or rural based on population per sq mi.
        Uses common planning thresholds:
        - Urban: >= 2,000 people/sq mi
        - Suburban: 500 to < 2,000 people/sq mi
        - Rural: < 500 people/sq mi
        """
        if density_per_sq_mi is None or density_per_sq_mi < 0:
            return None
        if density_per_sq_mi >= 2000:
            return 'urban'
        if density_per_sq_mi >= 500:
            return 'suburban'
        return 'rural'
    
    def scrape_city(self, city_name: str, state_code: str) -> Dict:
        """
        Scrape data for a single city.
        
        Args:
            city_name: Name of the city (e.g., "Austin")
            state_code: Two-letter state code (e.g., "TX")
        
        Returns:
            Dictionary with scraped data
        """
        urls = self.construct_url(city_name, state_code)
        print(f"Scraping: {city_name}, {state_code}")
        
        # Try each URL variation until one works
        soup = None
        working_url = None
        
        for url in urls:
            print(f"  Trying: {url}")
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                working_url = url
                print(f"  [OK] Success!")
                break
            except requests.exceptions.RequestException as e:
                print(f"  [FAIL] Failed: {e}")
                continue
        
        # If no URL worked, return error
        if soup is None:
            return {
                'city': city_name, 
                'state': state_code, 
                'error': f'All URLs failed. Tried: {", ".join(urls)}'
            }
        
        data = {
            'city': city_name,
            'state': state_code,
            'url': working_url
        }
        
        # Extract data points with improved parsing
        try:
            # 1. Median Household Income - Look for pattern more carefully
            income_text = soup.find(string=re.compile(r'Estimated median household income in 20\d{2}:', re.IGNORECASE))
            if income_text:
                # Find the next bold or strong tag
                parent = income_text.find_parent()
                if parent:
                    # Try multiple ways to find the income value
                    income_value = None
                    
                    # Method 1: Look for next sibling or nearby bold text
                    for sibling in parent.next_siblings:
                        if sibling.name in ['b', 'strong']:
                            income_value = self.extract_number(sibling.text)
                            break
                        elif isinstance(sibling, str) and '$' in sibling:
                            income_value = self.extract_number(sibling)
                            break
                    
                    # Method 2: Look within parent for $ amount
                    if not income_value:
                        full_text = parent.get_text()
                        # Extract dollar amount after the colon
                        match = re.search(r':\s*\$([0-9,]+)', full_text)
                        if match:
                            income_value = self.extract_number(match.group(1))
                    
                    if income_value:
                        data['median_income'] = income_value
                        print(f"  Found income: ${income_value:,.0f}")
            
            # 1b. Median house or condo value (for housing fallback in sample query)
            house_value_text = soup.find(string=re.compile(r'Estimated median house or condo value in 20\d{2}:', re.IGNORECASE))
            if house_value_text:
                parent = house_value_text.find_parent()
                if parent:
                    house_value = None
                    full_text = parent.get_text()
                    match = re.search(r':\s*\$([0-9,]+)', full_text)
                    if match:
                        house_value = self.extract_number(match.group(1))
                    if not house_value:
                        for sibling in parent.next_siblings:
                            if sibling.name in ['b', 'strong']:
                                house_value = self.extract_number(sibling.text)
                                break
                            if isinstance(sibling, str) and '$' in sibling:
                                house_value = self.extract_number(sibling)
                                break
                    if house_value and 10_000 < house_value < 20_000_000:
                        data['median_house_value'] = house_value
                        print(f"  Found median house value: ${house_value:,.0f}")
            
            # 2. Unemployment Rate - More precise search
            unemployment_section = soup.find(string=re.compile(r'Unemployment in'))
            if unemployment_section:
                parent = unemployment_section.find_parent('section') or unemployment_section.find_parent('div')
                if parent:
                    # Look for table with unemployment data
                    table = parent.find('table')
                    if table:
                        rows = table.find_all('tr')
                        for row in rows:
                            if 'Here:' in row.get_text() or city_name in row.get_text():
                                cells = row.find_all('td')
                                if cells and '%' in cells[-1].get_text():
                                    data['unemployment_rate'] = self.extract_number(cells[-1].get_text())
                                    print(f"  Found unemployment: {data['unemployment_rate']}%")
                                    break
            
            # 3. Cost of Living Index
            cost_text = soup.find(string=re.compile(r'cost of living index', re.IGNORECASE))
            if cost_text:
                parent = cost_text.find_parent()
                if parent:
                    # Look for the index value - usually in bold near the text
                    bold = parent.find('b')
                    if bold:
                        data['cost_of_living_index'] = self.extract_number(bold.text)
                        print(f"  Found cost of living: {data['cost_of_living_index']}")
            
            # 4. Population - More robust search (page uses "Population in 2022:" or "Population in July 2023:")
            pop_section = soup.find(string=re.compile(r'Population in (?:July )?20\d{2}|Population\s*\(|Population:', re.IGNORECASE))
            if pop_section:
                parent = pop_section.find_parent()
                if parent:
                    row = parent.find_parent('tr')
                    block = parent.find_parent(['p', 'div', 'section'])  # block that has label + value
                    full_text = row.get_text() if row else (block.get_text() if block else parent.get_text())
                    if not row and not block:
                        for sib in parent.next_siblings:
                            if hasattr(sib, 'get_text'):
                                full_text += ' ' + sib.get_text()
                            elif isinstance(sib, str):
                                full_text += ' ' + sib
                            if len(full_text) > 150:
                                break
                    # "Population in 2022:" or "Population in July 2023:" then number
                    match = re.search(r'Population in (?:July )?\d{4}:\s*([0-9,]+)', full_text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'Population\s*\(?\d{4}\)?[:\s]*([0-9,]+)', full_text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'Population[^0-9]*([0-9,]+)', full_text, re.IGNORECASE)
                    if match:
                        data['population'] = self.extract_number(match.group(1))
                        if data['population'] and data['population'] > 0:
                            print(f"  Found population: {data['population']:,.0f}")
                        else:
                            data.pop('population', None)
            
            # 5. Median Age
            age_row = soup.find(string=re.compile(r'Median resident age:', re.IGNORECASE))
            if age_row:
                parent = age_row.find_parent('tr') or age_row.find_parent('td')
                if parent:
                    # Find the value cell
                    cells = parent.find_all('td')
                    if len(cells) >= 2:
                        data['median_age'] = self.extract_number(cells[1].get_text())
                        print(f"  Found median age: {data['median_age']}")
            
            # 6. Land area (sq mi)
            land_area_text = soup.find(string=re.compile(r'Land area|Total area', re.IGNORECASE))
            if land_area_text:
                parent = land_area_text.find_parent()
                if parent:
                    # Get text from parent and optionally from next siblings (value may be in next cell/element)
                    full_text = parent.get_text()
                    for sib in parent.next_siblings:
                        if hasattr(sib, 'get_text'):
                            full_text += ' ' + sib.get_text()
                        elif isinstance(sib, str):
                            full_text += ' ' + sib
                        if len(full_text) > 200:
                            break
                    # Match number (with optional decimal/comma) before "sq mi" / "square miles" (flexible spacing)
                    match = re.search(r'([0-9,]+(?:\.[0-9]+)?)\s*(?:sq\.?\s*mi\.?|square\s*miles?)', full_text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'(?:Land area|Total area)[^0-9]*([0-9,]+(?:\.[0-9]+)?)', full_text, re.IGNORECASE)
                    if match:
                        data['land_area_sq_mi'] = self.extract_number(match.group(1))
                        if data['land_area_sq_mi'] and data['land_area_sq_mi'] > 0:
                            print(f"  Found land area: {data['land_area_sq_mi']:,.2f} sq mi")
                        else:
                            data.pop('land_area_sq_mi', None)
                            print(f"  Did not find land area (invalid number)")
                    else:
                        print(f"  Did not find land area (no number matched)")
                else:
                    print(f"  Did not find land area (no parent)")
            else:
                print(f"  Did not find land area (not on page)")
            
            # 7. Population Density (population per sq mi) - page: "Population density:" 27,483 "people per square mile"
            density_text = soup.find(string=re.compile(r'Population density', re.IGNORECASE))
            if density_text:
                parent = density_text.find_parent()
                if parent:
                    row = parent.find_parent('tr')
                    block = parent.find_parent(['p', 'div', 'section', 'li'])  # block with label + value
                    full_text = row.get_text() if row else (block.get_text() if block else parent.get_text())
                    if not row and not block:
                        for sib in parent.next_siblings:
                            if hasattr(sib, 'get_text'):
                                full_text += ' ' + sib.get_text()
                            elif isinstance(sib, str):
                                full_text += ' ' + sib
                            if len(full_text) > 200:
                                break
                    # Only the number right after "Population density:" that is followed by "people" or "per" (avoids matching 30 from "30 feet" etc.)
                    match = re.search(r'Population density\s*:\s*([0-9,]+(?:\.[0-9]+)?)\s*(?:people|per)', full_text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'Population density[^0-9]*([0-9,]+(?:\.[0-9]+)?)\s*(?:people|per)', full_text, re.IGNORECASE)
                    if not match:
                        # Fallback: number with comma (e.g. 27,483) before "people per square mile" - real density is usually 100+
                        match = re.search(r'([0-9]{2,}(?:,[0-9]{3})+(?:\.[0-9]+)?)\s*(?:people|persons|residents)(?:\s*per\s*sq\.?\s*mi\.?)?', full_text, re.IGNORECASE)
                    if not match:
                        match = re.search(r'[Dd]ensity[:\s]+([0-9,]+(?:\.[0-9]+)?)\s*(?:people|per)', full_text)
                    if match:
                        data['population_density'] = self.extract_number(match.group(1))
                        data['population_per_sq_mi'] = data['population_density']
                        if data['population_density'] is not None:
                            print(f"  Found density: {data['population_density']:,.0f}/sq mi")
                        else:
                            data.pop('population_density', None)
                            data.pop('population_per_sq_mi', None)
                            print(f"  Did not find density (invalid number)")
                    else:
                        print(f"  Did not find density (no number matched)")
                else:
                    print(f"  Did not find density (no parent)")
            else:
                print(f"  Did not find density on page")
            
            # Compute density from population/land area only when we have both and population > 0
            if data.get('population_density') is None and data.get('population') and data['population'] > 0 and data.get('land_area_sq_mi') and data['land_area_sq_mi'] > 0:
                data['population_density'] = data['population'] / data['land_area_sq_mi']
                data['population_per_sq_mi'] = data['population_density']
                print(f"  Computed density: {data['population_density']:,.0f}/sq mi (from pop/area)")
            elif data.get('population_density') is None:
                print(f"  Did not find or compute density (missing population or land area)")
            
            # 8. Area classification (urban / suburban / rural) from density
            density = data.get('population_density') or data.get('population_per_sq_mi')
            if density is not None:
                data['area_classification'] = self.classify_area_by_density(density)
                print(f"  Found area classification: {data['area_classification']}")
            else:
                print(f"  Did not find area classification (no density)")
            
            # 10. College Education Rate
            college_text = soup.find(string=re.compile(r"Bachelor's degree or higher:", re.IGNORECASE))
            if college_text:
                parent = college_text.find_parent('li') or college_text.find_parent()
                if parent:
                    # Get percentage from the same line
                    full_text = parent.get_text()
                    match = re.search(r'([0-9.]+)%', full_text)
                    if match:
                        data['college_ed_rate'] = self.extract_number(match.group(1))
                        print(f"  Found college rate: {data['college_ed_rate']}%")
            
            # 11. Average Commute Time
            commute_text = soup.find(string=re.compile(r'Mean travel time to work', re.IGNORECASE))
            if commute_text:
                parent = commute_text.find_parent('li') or commute_text.find_parent()
                if parent:
                    # Extract minutes
                    full_text = parent.get_text()
                    match = re.search(r'([0-9.]+)\s*minutes', full_text)
                    if match:
                        data['avg_commute_time'] = self.extract_number(match.group(1))
                        print(f"  Found commute time: {data['avg_commute_time']} min")
            
            # 12. Homeownership Rate (optional - may not always be available)
            
            # 13. Vacancy Rate (optional - may not always be available)
            
            print(f"[OK] Successfully scraped {city_name}, {state_code}")
            
        except Exception as e:
            print(f"Error parsing data for {city_name}, {state_code}: {e}")
            data['parsing_error'] = str(e)
        
        return data
    
    def scrape_multiple_cities(self, cities: list, delay_range=(2, 5)) -> pd.DataFrame:
        """
        Scrape data for multiple cities with delays between requests.
        
        Args:
            cities: List of tuples [(city_name, state_code), ...]
            delay_range: Tuple of (min_seconds, max_seconds) to wait between requests
        
        Returns:
            DataFrame with scraped data
        """
        all_data = []
        
        for i, (city, state) in enumerate(cities, 1):
            print(f"\nProcessing {i}/{len(cities)}")
            
            city_data = self.scrape_city(city, state)
            all_data.append(city_data)
            
            # Rate limiting - random delay to be polite
            if i < len(cities):
                delay = random.uniform(delay_range[0], delay_range[1])
                print(f"Waiting {delay:.1f} seconds before next request...")
                time.sleep(delay)
        
        df = pd.DataFrame(all_data)
        return df
    
    def validate_data(self, df: pd.DataFrame) -> Dict:
        """
        Validate scraped data and report completeness.
        
        Args:
            df: DataFrame with scraped data
        
        Returns:
            Dictionary with validation statistics
        """
        required_fields = [
            'median_income', 'unemployment_rate', 'cost_of_living_index',
            'population', 'median_age', 'population_density',
            'college_ed_rate', 'avg_commute_time'
        ]
        
        stats = {
            'total_cities': len(df),
            'successful_scrapes': len(df[~df['url'].isna()]),
            'errors': len(df[df.get('error', pd.Series()).notna()]),
            'missing_data': {}
        }
        
        for field in required_fields:
            if field in df.columns:
                missing = df[field].isna().sum()
                if missing > 0:
                    stats['missing_data'][field] = missing
        
        return stats


def test_scraper():
    """Test the scraper on a few cities."""
    print("=" * 60)
    print("TESTING CITYDATA.COM SCRAPER")
    print("=" * 60)
    
    # Test with a few cities including problematic ones
#     test_cities = [
#     ("New York", "NY"),
#     ("Los Angeles", "CA"),
#     ("Chicago", "IL"),
#     ("Houston", "TX"),
#     ("Phoenix", "AZ"),
#     ("Philadelphia", "PA"),
#     ("San Antonio", "TX"),
#     ("San Diego", "CA"),
#     ("Dallas", "TX"),
#     ("Jacksonville", "FL"),
#     ("Fort Worth", "TX"),
#     ("Austin", "TX"),
#     ("San Jose", "CA"),
#     ("Charlotte", "NC"),
#     ("Columbus", "OH"),
#     ("Indianapolis", "IN"),
#     ("San Francisco", "CA"),
#     ("Seattle", "WA"),
#     ("Denver", "CO"),
#     ("Oklahoma City", "OK"),
#     ("Nashville", "TN"),
#     ("Washington", "DC"),
#     ("El Paso", "TX"),
#     ("Las Vegas", "NV"),
#     ("Boston", "MA"),
#     ("Detroit", "MI"),
#     ("Portland", "OR"),
#     ("Louisville", "KY"),
#     ("Memphis", "TN"),
#     ("Baltimore", "MD"),
#     ("Albuquerque", "NM"),
#     ("Milwaukee", "WI"),
#     ("Tucson", "AZ"),
#     ("Fresno", "CA"),
#     ("Sacramento", "CA"),
#     ("Atlanta", "GA"),
#     ("Mesa", "AZ"),
#     ("Kansas City", "MO"),
#     ("Colorado Springs", "CO"),
#     ("Raleigh", "NC"),
#     ("Omaha", "NE"),
#     ("Miami", "FL"),
#     ("Virginia Beach", "VA"),
#     ("Long Beach", "CA"),
#     ("Oakland", "CA"),
#     ("Minneapolis", "MN"),
#     ("Bakersfield", "CA"),
#     ("Tulsa", "OK"),
#     ("Tampa", "FL"),
#     ("Arlington", "TX"),
#     ("Wichita", "KS"),
#     ("Aurora", "CO"),
#     ("New Orleans", "LA"),
#     ("Cleveland", "OH"),
#     ("Honolulu", "HI"),
#     ("Anaheim", "CA"),
#     ("Henderson", "NV"),
#     ("Orlando", "FL"),
#     ("Lexington", "KY"),
#     ("Stockton", "CA"),
#     ("Riverside", "CA"),
#     ("Corpus Christi", "TX"),
#     ("Irvine", "CA"),
#     ("Cincinnati", "OH"),
#     ("Santa Ana", "CA"),
#     ("Newark", "NJ"),
#     ("St. Paul", "MN"),
#     ("Pittsburgh", "PA"),
#     ("Greensboro", "NC"),
#     ("Durham", "NC"),
#     ("Lincoln", "NE"),
#     ("Jersey City", "NJ"),
#     ("Plano", "TX"),
#     ("Anchorage", "AK"),
#     ("North Las Vegas", "NV"),
#     ("St. Louis", "MO"),
#     ("Madison", "WI"),
#     ("Chandler", "AZ"),
#     ("Gilbert", "AZ"),
#     ("Reno", "NV"),
#     ("Buffalo", "NY"),
#     ("Chula Vista", "CA"),
#     ("Fort Wayne", "IN"),
#     ("Lubbock", "TX"),
#     ("Toledo", "OH"),
#     ("St. Petersburg", "FL"),
#     ("Laredo", "TX"),
#     ("Irving", "TX"),
#     ("Chesapeake", "VA"),
#     ("Glendale", "AZ"),
#     ("Winston-Salem", "NC"),
#     ("Port St. Lucie", "FL"),
#     ("Scottsdale", "AZ"),
#     ("Garland", "TX"),
#     ("Boise City", "ID"),
#     ("Norfolk", "VA"),
#     ("Spokane", "WA"),
#     ("Richmond", "VA"),
#     ("Fremont", "CA"),
#     ("Huntsville", "AL"),
#     ("Hialeah", "FL"),
#     ("San Bernardino", "CA"),
#     ("Tacoma", "WA"),
#     ("Moreno Valley", "CA"),
#     ("Fontana", "CA"),
#     ("Des Moines", "IA"),
#     ("Newport News", "VA"),
#     ("Oxnard", "CA"),
#     ("Fayetteville", "NC"),
#     ("Midland", "TX"),
#     ("Yonkers", "NY"),
#     ("Huntington Beach", "CA"),
#     ("Montgomery", "AL"),
#     ("Augusta", "GA"),
#     ("Shreveport", "LA"),
#     ("Akron", "OH"),
#     ("Glendale", "CA"),
#     ("Tempe", "AZ"),
#     ("Grand Rapids", "MI"),
#     ("Cape Coral", "FL"),
#     ("Amarillo", "TX"),
#     ("Salt Lake City", "UT"),
#     ("Pembroke Pines", "FL"),
#     ("Tallahassee", "FL"),
#     ("Galt", "CA"),
#     ("Elk Grove", "CA"),
#     ("Overland Park", "KS"),
#     ("Knoxville", "TN"),
#     ("Mobile", "AL"),
#     ("Worcester", "MA"),
#     ("Brownsville", "TX"),
#     ("Vancouver", "WA"),
#     ("Fort Lauderdale", "FL"),
#     ("Little Rock", "AR"),
#     ("Joliet", "IL"),
#     ("Denton", "TX"),
#     ("New Haven", "CT"),
#     ("Providence", "RI"),
#     ("Gainesville", "FL"),
#     ("Peosta", "IA"),
#     ("Rancho Cucamonga", "CA"),
#     ("Chattanooga", "TN"),
#     ("Santa Clarita", "CA"),
#     ("Springfield", "MO"),
#     ("Carrollton", "TX"),
#     ("Boise", "ID"),
#     ("Palm Bay", "FL"),
#     ("Eagan", "MN"),
#     ("Garden Grove", "CA")
# ]
    # test_cities = [
    #     ("Hartford", "CT"), ("Bridgeport", "CT"), ("New Britain", "CT"), ("Waterbury", "CT"),
    #     ("Holyoke", "MA"), ("Lawrence", "MA"), ("Fall River", "MA"), ("New Bedford", "MA"),
    #     ("Camden", "NJ"), ("Atlantic City", "NJ"), ("Bridgeton", "NJ"), ("Passaic", "NJ"),
    #     ("Paterson", "NJ"), ("Trenton", "NJ"), ("Rochester", "NY"), ("Syracuse", "NY"),
    #     ("Albany", "NY"), ("Binghamton", "NY"), ("Troy", "NY"), ("Schenectady", "NY"),
    #     ("Niagara Falls", "NY"), ("Erie", "PA"), ("Reading", "PA"), ("Scranton", "PA"),
    #     ("Wilkes-Barre", "PA"), ("York", "PA"), ("Harrisburg", "PA"), ("Allentown", "PA"),
    #     ("Harvey", "IL"), ("Kankakee", "IL"), ("Rockford", "IL"), ("Danville", "IL"),
    #     ("Alton", "IL"), ("East St. Louis", "IL"), ("Decatur", "IL"), ("Peoria", "IL"),
    #     ("Gary", "IN"), ("East Chicago", "IN"), ("Muncie", "IN"), ("Terre Haute", "IN"),
    #     ("Marion", "IN"), ("Anderson", "IN"), ("Hammond", "IN"), ("South Bend", "IN"),
    #     ("Flint", "MI"), ("Saginaw", "MI"), ("Pontiac", "MI"), ("Battle Creek", "MI"),
    #     ("Kalamazoo", "MI"), ("Muskegon", "MI"), ("Jackson", "MI"), ("Youngstown", "OH"),
    #     ("Dayton", "OH"), ("Canton", "OH"), ("Lorain", "OH"), ("Mansfield", "OH"),
    #     ("Warren", "OH"), ("Lima", "OH"), ("Racine", "WI"), ("Beloit", "WI"),
    #     ("St. Joseph", "MO"), ("Florissant", "MO"), ("Waterloo", "IA"), ("Topeka", "KS"),
    #     ("Birmingham", "AL"), ("Anniston", "AL"), ("Bessemer", "AL"), ("Gadsden", "AL"),
    #     ("Selma", "AL"), ("Pine Bluff", "AR"), ("West Memphis", "AR"), ("Fort Smith", "AR"),
    #     ("Albany", "GA"), ("East Point", "GA"), ("Griffin", "GA"), ("Macon", "GA"),
    #     ("Monroe", "LA"), ("Alexandria", "LA"), ("New Iberia", "LA"), ("Baton Rouge", "LA"),
    #     ("Jackson", "MS"), ("Greenville", "MS"), ("Meridian", "MS"), ("Vicksburg", "MS"),
    #     ("Hattiesburg", "MS"), ("Gulfport", "MS"), ("Rocky Mount", "NC"), ("High Point", "NC"),
    #     ("Goldsboro", "NC"), ("Spartanburg", "SC"), ("Florence", "SC"), ("Sumter", "SC"),
    #     ("Jackson", "TN"), ("Huntington", "WV"), ("Charleston", "WV"), ("Portsmouth", "VA"),
    #     ("Petersburg", "VA"), ("Danville", "VA"), ("Barstow", "CA"), ("Bell Gardens", "CA"),
    #     ("Selma", "CA"), ("Cudahy", "CA"), ("Las Cruces", "NM"), ("Gallup", "NM"),
    #     ("Roswell", "NM"), ("Beaumont", "TX"), ("Port Arthur", "TX"), ("Tupelo", "MS"),
    #     ("Weirton", "WV"), ("Enid", "OK"), ("McAllen", "TX"), ("Batesville", "TX"),
    #     ("Uniontown", "AL"), ( "Tchula", "MS"), ("Eutaw", "AL"), ("Cairo", "IL"),
    #     ("East Palestine", "OH"), ("Benton Harbor", "MI"), ("Highland Park", "MI"), ("Chester", "PA"),
    #     ("Braddock", "PA"), ("Wilmington", "DE"), ("Johnstown", "PA"), ("Steubenville", "OH"),
    #     ("Port Huron", "MI"), ("Lawton", "OK"), ("Pharr", "TX")
    # ]
    test_cities = [
    ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"), ("Houston", "TX"),
    ("Phoenix", "AZ"), ("Philadelphia", "PA"), ("San Antonio", "TX"), ("San Diego", "CA"),
    ("Dallas", "TX"), ("Jacksonville", "FL"), ("Fort Worth", "TX"), ("Austin", "TX"),
    ("San Jose", "CA"), ("Charlotte", "NC"), ("Columbus", "OH"), ("Indianapolis", "IN"),
    ("San Francisco", "CA"), ("Seattle", "WA"), ("Denver", "CO"), ("Oklahoma City", "OK"),
    ("Nashville", "TN"), ("Washington", "DC"), ("El Paso", "TX"), ("Las Vegas", "NV"),
    ("Boston", "MA"), ("Detroit", "MI"), ("Portland", "OR"), ("Louisville", "KY"),
    ("Memphis", "TN"), ("Baltimore", "MD"), ("Albuquerque", "NM"), ("Milwaukee", "WI"),
    ("Tucson", "AZ"), ("Fresno", "CA"), ("Sacramento", "CA"), ("Atlanta", "GA"),
    ("Mesa", "AZ"), ("Kansas City", "MO"), ("Colorado Springs", "CO"), ("Raleigh", "NC"),
    ("Omaha", "NE"), ("Miami", "FL"), ("Virginia Beach", "VA"), ("Long Beach", "CA"),
    ("Oakland", "CA"), ("Minneapolis", "MN"), ("Bakersfield", "CA"), ("Tulsa", "OK"),
    ("Tampa", "FL"), ("Arlington", "TX"), ("Wichita", "KS"), ("Aurora", "CO"),
    ("New Orleans", "LA"), ("Cleveland", "OH"), ("Honolulu", "HI"), ("Anaheim", "CA"),
    ("Henderson", "NV"), ("Orlando", "FL"), ("Lexington", "KY"), ("Stockton", "CA"),
    ("Riverside", "CA"), ("Corpus Christi", "TX"), ("Irvine", "CA"), ("Cincinnati", "OH"),
    ("Santa Ana", "CA"), ("Newark", "NJ"), ("St. Paul", "MN"), ("Pittsburgh", "PA"),
    ("Greensboro", "NC"), ("Durham", "NC"), ("Lincoln", "NE"), ("Jersey City", "NJ"),
    ("Plano", "TX"), ("Anchorage", "AK"), ("North Las Vegas", "NV"), ("St. Louis", "MO"),
    ("Madison", "WI"), ("Chandler", "AZ"), ("Gilbert", "AZ"), ("Reno", "NV"),
    ("Buffalo", "NY"), ("Chula Vista", "CA"), ("Fort Wayne", "IN"), ("Lubbock", "TX"),
    ("Toledo", "OH"), ("St. Petersburg", "FL"), ("Laredo", "TX"), ("Irving", "TX"),
    ("Chesapeake", "VA"), ("Glendale", "AZ"), ("Winston-Salem", "NC"), ("Port St. Lucie", "FL"),
    ("Scottsdale", "AZ"), ("Garland", "TX"), ("Boise City", "ID"), ("Norfolk", "VA"),
    ("Spokane", "WA"), ("Richmond", "VA"), ("Fremont", "CA"), ("Huntsville", "AL"),
    ("Hialeah", "FL"), ("San Bernardino", "CA"), ("Tacoma", "WA"), ("Moreno Valley", "CA"),
    ("Fontana", "CA"), ("Des Moines", "IA"), ("Newport News", "VA"), ("Oxnard", "CA"),
    ("Fayetteville", "NC"), ("Midland", "TX"), ("Yonkers", "NY"), ("Huntington Beach", "CA"),
    ("Montgomery", "AL"), ("Augusta", "GA"), ("Shreveport", "LA"), ("Akron", "OH"),
    ("Glendale", "CA"), ("Tempe", "AZ"), ("Grand Rapids", "MI"), ("Cape Coral", "FL"),
    ("Amarillo", "TX"), ("Salt Lake City", "UT"), ("Pembroke Pines", "FL"), ("Tallahassee", "FL"),
    ("Galt", "CA"), ("Elk Grove", "CA"), ("Overland Park", "KS"), ("Knoxville", "TN"),
    ("Mobile", "AL"), ("Worcester", "MA"), ("Brownsville", "TX"), ("Vancouver", "WA"),
    ("Fort Lauderdale", "FL"), ("Little Rock", "AR"), ("Joliet", "IL"), ("Denton", "TX"),
    ("New Haven", "CT"), ("Providence", "RI"), ("Gainesville", "FL"), ("Peosta", "IA"),
    ("Rancho Cucamonga", "CA"), ("Chattanooga", "TN"), ("Santa Clarita", "CA"), ("Springfield", "MO"),
    ("Carrollton", "TX"), ("Boise", "ID"), ("Palm Bay", "FL"), ("Eagan", "MN"),
    ("Garden Grove", "CA"), ("Hartford", "CT"), ("Bridgeport", "CT"), ("New Britain", "CT"),
    ("Waterbury", "CT"), ("Holyoke", "MA"), ("Lawrence", "MA"), ("Fall River", "MA"),
    ("New Bedford", "MA"), ("Camden", "NJ"), ("Atlantic City", "NJ"), ("Bridgeton", "NJ"),
    ("Passaic", "NJ"), ("Paterson", "NJ"), ("Trenton", "NJ"), ("Rochester", "NY"),
    ("Syracuse", "NY"), ("Albany", "NY"), ("Binghamton", "NY"), ("Troy", "NY"),
    ("Schenectady", "NY"), ("Niagara Falls", "NY"), ("Erie", "PA"), ("Reading", "PA"),
    ("Scranton", "PA"), ("Wilkes-Barre", "PA"), ("York", "PA"), ("Harrisburg", "PA"),
    ("Allentown", "PA"), ("Harvey", "IL"), ("Kankakee", "IL"), ("Rockford", "IL"),
    ("Danville", "IL"), ("Alton", "IL"), ("East St. Louis", "IL"), ("Decatur", "IL"),
    ("Peoria", "IL"), ("Gary", "IN"), ("East Chicago", "IN"), ("Muncie", "IN"),
    ("Terre Haute", "IN"), ("Marion", "IN"), ("Anderson", "IN"), ("Hammond", "IN"),
    ("South Bend", "IN"), ("Flint", "MI"), ("Saginaw", "MI"), ("Pontiac", "MI"),
    ("Battle Creek", "MI"), ("Kalamazoo", "MI"), ("Muskegon", "MI"), ("Jackson", "MI"),
    ("Youngstown", "OH"), ("Dayton", "OH"), ("Canton", "OH"), ("Lorain", "OH"),
    ("Mansfield", "OH"), ("Warren", "OH"), ("Lima", "OH"), ("Racine", "WI"),
    ("Beloit", "WI"), ("St. Joseph", "MO"), ("Florissant", "MO"), ("Waterloo", "IA"),
    ("Topeka", "KS"), ("Birmingham", "AL"), ("Anniston", "AL"), ("Bessemer", "AL"),
    ("Gadsden", "AL"), ("Selma", "AL"), ("Pine Bluff", "AR"), ("West Memphis", "AR"),
    ("Fort Smith", "AR"), ("Albany", "GA"), ("East Point", "GA"), ("Griffin", "GA"),
    ("Macon", "GA"), ("Monroe", "LA"), ("Alexandria", "LA"), ("New Iberia", "LA"),
    ("Baton Rouge", "LA"), ("Jackson", "MS"), ("Greenville", "MS"), ("Meridian", "MS"),
    ("Vicksburg", "MS"), ("Hattiesburg", "MS"), ("Gulfport", "MS"), ("Rocky Mount", "NC"),
    ("High Point", "NC"), ("Goldsboro", "NC"), ("Spartanburg", "SC"), ("Florence", "SC"),
    ("Sumter", "SC"), ("Jackson", "TN"), ("Huntington", "WV"), ("Charleston", "WV"),
    ("Portsmouth", "VA"), ("Petersburg", "VA"), ("Danville", "VA"), ("Barstow", "CA"),
    ("Bell Gardens", "CA"), ("Selma", "CA"), ("Cudahy", "CA"), ("Las Cruces", "NM"),
    ("Gallup", "NM"), ("Roswell", "NM"), ("Beaumont", "TX"), ("Port Arthur", "TX"),
    ("Tupelo", "MS"), ("Weirton", "WV"), ("Enid", "OK"), ("McAllen", "TX"),
    ("Batesville", "TX"), ("Uniontown", "AL"), ("Tchula", "MS"), ("Eutaw", "AL"),
    ("Cairo", "IL"), ("East Palestine", "OH"), ("Benton Harbor", "MI"), ("Highland Park", "MI"),
    ("Chester", "PA"), ("Braddock", "PA"), ("Wilmington", "DE"), ("Johnstown", "PA"),
    ("Steubenville", "OH"), ("Port Huron", "MI"), ("Lawton", "OK"), ("Pharr", "TX"),
    ("Sugar Land", "TX"), ("Juneau", "AK"), ("Johnson City", "TN"), ("Plantation", "FL"),
    ("Germantown", "TN"), ("Taylor", "MI"), ("Lowell", "MA"), ("Vallejo", "CA"),
    ("Burlington", "VT"), ("Cedar Falls", "IA"), ("Conway", "AR"), ("Boynton Beach", "FL"),
    ("Kearney", "NE"), ("Federal Way", "WA"), ("Mesquite", "TX"), ("Clifton", "NJ"),
    ("Elyria", "OH"), ("Rapid City", "SD"), ("Maple Grove", "MN"), ("Clearwater", "FL"),
    ("Woodbury", "MN"), ("Nashua", "NH"), ("Mount Vernon", "NY"), ("Albany", "OR"),
    ("Bangor", "ME"), ("Malden", "MA"), ("Renton", "WA"), ("Casper", "WY"),
    ("Melbourne", "FL"), ("Springfield", "OH"), ("Mission", "TX"), ("Loveland", "CO"),
    ("Springdale", "AR"), ("Pasadena", "TX"), ("Burlington", "NC"), ("Council Bluffs", "IA"),
    ("Portland", "ME"), ("College Station", "TX"), ("Des Plaines", "IL"), ("Norman", "OK"),
    ("Cary", "NC"), ("Berkeley", "CA"), ("Broken Arrow", "OK"), ("Laramie", "WY"),
    ("Annapolis", "MD"), ("Newton", "MA"), ("Temecula", "CA"), ("West Palm Beach", "FL"),
    ("Miramar", "FL"), ("Carlsbad", "CA"), ("Bentonville", "AR"), ("Coral Springs", "FL"),
    ("Lafayette", "IN"), ("Taunton", "MA"), ("Pasco", "WA"), ("Columbia", "SC"),
    ("Murrieta", "CA"), ("Janesville", "WI"), ("Kennewick", "WA"), ("Evanston", "IL"),
    ("Oshkosh", "WI"), ("West Allis", "WI"), ("Suffolk", "VA"), ("Lake Havasu City", "AZ"),
    ("West Covina", "CA"), ("Meridian", "ID"), ("Woodbridge", "NJ"), ("Bryan", "TX"),
    ("Ames", "IA"), ("Missoula", "MT"), ("Clovis", "NM"), ("Sheboygan", "WI"),
    ("Stamford", "CT"), ("Concord", "NC"), ("Baytown", "TX"), ("Lewisville", "TX"),
    ("The Woodlands", "TX"), ("Valdosta", "GA"), ("Grand Prairie", "TX"), ("Corvallis", "OR"),
    ("Bayonne", "NJ"), ("Great Falls", "MT"), ("Jonesboro", "AR"), ("Sierra Vista", "AZ"),
    ("St. George", "UT"), ("Abilene", "TX"), ("Hoboken", "NJ"), ("Greenville", "NC"),
    ("Asheville", "NC"), ("Covington", "KY"), ("Longmont", "CO"), ("Lee's Summit", "MO"),
    ("Sioux City", "IA"), ("Kissimmee", "FL"), ("Bellingham", "WA"), ("Greenwich", "CT"),
    ("Bethlehem", "PA"), ("Victoria", "TX"), ("Cranston", "RI"), ("Burbank", "CA"),
    ("Bend", "OR"), ("Appleton", "WI"), ("Royal Oak", "MI"), ("Everett", "WA"),
    ("Lancaster", "PA"), ("Farmington", "NM"), ("Hilo", "HI"), ("Daytona Beach", "FL"),
    ("Yuma", "AZ"), ("Ann Arbor", "MI"), ("Eden Prairie", "MN"), ("Wheaton", "IL"),
    ("White Plains", "NY"), ("Dearborn", "MI"), ("Palo Alto", "CA"), ("Lake Charles", "LA"),
    ("Deerfield Beach", "FL"), ("Fairfield", "CA"), ("Norwalk", "CA"), ("Boulder", "CO"),
    ("Skokie", "IL"), ("Alexandria", "VA"), ("Meriden", "CT"), ("Largo", "FL"),
    ("Alameda", "CA"), ("Waukesha", "WI"), ("Milford", "CT"), ("Wichita Falls", "TX"),
    ("Beaverton", "OR"), ("Novi", "MI"), ("Bartlett", "TN"), ("Tyler", "TX"),
    ("Beavercreek", "OH"), ("Alpharetta", "GA"), ("Shoreline", "WA"), ("Concord", "NH"),
    ("San Mateo", "CA"), ("North Miami", "FL"), ("Santa Cruz", "CA"), ("Noblesville", "IN"),
    ("Weymouth", "MA"), ("Sitka", "AK"), ("Prescott", "AZ"), ("Chico", "CA"),
    ("West Des Moines", "IA"), ("Troy", "MI"), ("Owensboro", "KY"), ("Lenexa", "KS"),
    ("Waltham", "MA"), ("Newark", "DE"), ("Hackensack", "NJ"), ("Aberdeen", "SD"),
    ("Kingsport", "TN"), ("Pompano Beach", "FL"), ("Vineland", "NJ"), ("Miami Gardens", "FL"),
    ("Helena", "MT"), ("Middletown", "OH"), ("Marysville", "WA"), ("Taylorsville", "UT"),
    ("Hoffman Estates", "IL"), ("Rochester", "MN"), ("Davie", "FL"), ("Dover", "DE"),
    ("Coon Rapids", "MN"), ("Bossier City", "LA"), ("Lakewood", "OH"), ("Palm Coast", "FL"),
    ("San Rafael", "CA"), ("Costa Mesa", "CA"), ("Greenwood", "IN"), ("Lawrence", "IN"),
    ("Blaine", "MN"), ("Union City", "NJ"), ("East Orange", "NJ"), ("Hamilton", "OH"),
    ("Fairbanks", "AK"), ("Burnsville", "MN"), ("Savannah", "GA"), ("Kenosha", "WI"),
    ("Kokomo", "IN"), ("Lafayette", "LA"), ("Downey", "CA"), ("Provo", "UT"),
    ("Richardson", "TX"), ("Biloxi", "MS"), ("Dothan", "AL"), ("Sioux Falls", "SD"),
    ("Greeley", "CO"), ("Redding", "CA"), ("Palatine", "IL"), ("Gaithersburg", "MD"),
    ("McKinney", "TX"), ("Waukegan", "IL"), ("Frisco", "TX"), ("Schaumburg", "IL"),
    ("Wasilla", "AK"), ("Hillsboro", "OR"), ("Rock Hill", "SC"), ("Hendersonville", "TN"),
    ("O'Fallon", "MO"), ("Moore", "OK"), ("Berwyn", "IL"), ("Mishawaka", "IN"),
    ("Ankeny", "IA"), ("Dearborn Heights", "MI"), ("Iowa City", "IA"), ("Manchester", "CT"),
    ("League City", "TX"), ("Edison", "NJ"), ("Pueblo", "CO"), ("Round Rock", "TX"),
    ("Rogers", "AR"), ("Conroe", "TX"), ("Oak Lawn", "IL"), ("Cuyahoga Falls", "OH"),
    ("Somerville", "MA"), ("Orem", "UT"), ("Independence", "MO"), ("New Rochelle", "NY"),
    ("Oak Park", "IL"), ("Santa Fe", "NM"), ("Lewiston", "ME"), ("Bowling Green", "KY"),
    ("Manchester", "NH"), ("Murfreesboro", "TN"), ("Hobbs", "NM"), ("Kent", "WA"),
    ("Southfield", "MI"), ("Madison", "AL"), ("Elgin", "IL"), ("Logan", "UT"),
    ("Wyoming", "MI"), ("Framingham", "MA"), ("Fort Myers", "FL"), ("Auburn", "AL"),
    ("El Cajon", "CA"), ("Springfield", "OR"), ("Dubuque", "IA"), ("Minot", "ND"),
    ("Wayne", "NJ"), ("Hopkinsville", "KY"), ("West Hartford", "CT"), ("Shawnee", "KS"),
    ("Grand Forks", "ND"), ("St. Clair Shores", "MI"), ("Lynn", "MA"), ("Chicopee", "MA"),
    ("Farmington Hills", "MI"), ("Inglewood", "CA"), ("Mount Prospect", "IL"), ("Idaho Falls", "ID"),
    ("Marietta", "GA"), ("Manhattan", "KS"), ("Stillwater", "OK"), ("Warner Robins", "GA"),
    ("Rockville", "MD"), ("Quincy", "MA"), ("Simi Valley", "CA"), ("Sandy Springs", "GA"),
    ("Columbia", "MO"), ("St. Cloud", "MN"), ("Cambridge", "MA"), ("Fargo", "ND"),
    ("Carson City", "NV"), ("Deltona", "FL"), ("Yakima", "WA"), ("Ketchikan", "AK"),
    ("Kannapolis", "NC"), ("Grand Island", "NE"), ("Caldwell", "ID"), ("Clovis", "CA"),
    ("Arlington Heights", "IL"), ("Tuscaloosa", "AL"), ("Coeur d'Alene", "ID"), ("South Jordan", "UT"),
    ("Elizabeth", "NJ"), ("Centennial", "CO"), ("Brooklyn Park", "MN"), ("Olathe", "KS"),
    ("Plymouth", "MN"), ("Carmel", "IN"), ("La Crosse", "WI"), ("Homestead", "FL"),
    ("Parma", "OH"), ("Whittier", "CA"), ("Wilmington", "NC"), ("Brockton", "MA"),
    ("Sparks", "NV"), ("Nampa", "ID"), ("Arvada", "CO"), ("Norwalk", "CT"),
    ("Franklin", "TN"), ("Sterling Heights", "MI"), ("Miami Beach", "FL"), ("Kailua", "HI"),
    ("Newark", "OH"), ("Cicero", "IL"), ("Cherry Hill", "NJ"), ("Lynchburg", "VA"),
    ("Winston", "NC"), ("Modesto", "CA"), ("Columbus", "GA"), ("Aurora", "IL"),
    ("Oceanside", "CA"), ("Santa Rosa", "CA"), ("Ontario", "CA"), ("Peoria", "AZ"),
    ("Salem", "OR"), ("Lancaster", "CA"), ("Corona", "CA"), ("Eugene", "OR"),
    ("Palmdale", "CA"), ("Salinas", "CA"), ("Springfield", "MA"), ("Fort Collins", "CO"),
    ("Hayward", "CA"), ("Pomona", "CA"), ("Escondido", "CA"), ("Kansas City", "KS"),
    ("Sunnyvale", "CA"), ("Torrance", "CA"), ("Lakewood", "CO"), ("Hollywood", "FL"),
    ("Naperville", "IL"), ("Clarksville", "TN"), ("Orange", "CA"), ("Pasadena", "CA"),
    ("Fullerton", "CA"), ("Killeen", "TX"), ("Hampton", "VA"), ("Warren", "MI"),
    ("Bellevue", "WA"), ("West Valley City", "UT"), ("Waco", "TX"), ("Thousand Oaks", "CA"),
    ("Cedar Rapids", "IA"), ("Charleston", "SC"), ("Visalia", "CA"), ("Thornton", "CO"),
    ("Roseville", "CA"), ("Concord", "CA"), ("Surprise", "AZ"), ("Victorville", "CA"),
    ("Evansville", "IN"), ("Santa Clara", "CA"), ("Athens", "GA"), ("Springfield", "IL"),
    ("El Monte", "CA"), ("Lansing", "MI"), ("Westminster", "CO"), ("Odessa", "TX"),
    ("West Jordan", "UT"), ("Gresham", "OR"), ("Billings", "MT"), ("San Buenaventura (Ventura)", "CA"),
    ("Richmond", "CA"), ("Antioch", "CA"), ("Green Bay", "WI"), ("Daly City", "CA"),
    ("North Charleston", "SC"), ("Santa Maria", "CA"), ("Davenport", "IA"), ("Rialto", "CA"),
    ("Lakeland", "FL"), ("Pearland", "TX"), ("Roanoke", "VA"), ("Jurupa Valley", "CA"),
    ("Compton", "CA"), ("San Angelo", "TX"), ("Vista", "CA"), ("Mission Viejo", "CA"),
    ("South Gate", "CA"), ("Livonia", "MI"), ("Vacaville", "CA"), ("Roswell", "GA"),
    ("Carson", "CA"), ("Santa Monica", "CA"), ("Hesperia", "CA"), ("Allen", "TX"),
    ("Rio Rancho", "NM"), ("Westminster", "CA"), ("Spokane Valley", "WA"), ("Lawrence", "KS"),
    ("Santa Barbara", "CA"), ("Sandy", "UT"), ("Sunrise", "FL"), ("Boca Raton", "FL"),
    ("San Marcos", "CA"), ("San Leandro", "CA"), ("Newport Beach", "CA"), ("Edmond", "OK"),
    ("Bloomington", "MN"), ("Hawthorne", "CA"), ("Duluth", "MN"), ("Citrus Heights", "CA"),
    ("Livermore", "CA"), ("Tracy", "CA"), ("Alhambra", "CA"), ("Kirkland", "WA"),
    ("Ogden", "UT"), ("Hoover", "AL"), ("Fishers", "IN"), ("Danbury", "CT"),
    ("Indio", "CA"), ("Menifee", "CA"), ("Champaign", "IL"), ("Buena Park", "CA"),
    ("Johns Creek", "GA"), ("Westland", "MI"), ("Bloomington", "IN"), ("Warwick", "RI"),
    ("Hemet", "CA"), ("Longview", "TX"), ("Lakewood", "CA"), ("Merced", "CA"),
    ("Chino", "CA"), ("Redwood City", "CA"), ("Edinburg", "TX"), ("Lake Forest", "CA"),
    ("Napa", "CA"), ("Fayetteville", "AR"), ("Bloomington", "IL"), ("Avondale", "AZ"),
    ("Tustin", "CA"), ("Mountain View", "CA"), ("Medford", "OR"), ("Bellflower", "CA"),
    ("Baldwin Park", "CA"), ("Chino Hills", "CA"), ("Upland", "CA"), ("Mount Pleasant", "SC"),
    ("Auburn", "WA"), ("San Ramon", "CA"), ("Pleasanton", "CA"), ("Bolingbrook", "IL"),
    ("Gastonia", "NC"), ("Folsom", "CA"), ("Rochester Hills", "MI"), ("Goodyear", "AZ"),
    ("Union City", "CA"), ("Perris", "CA"), ("Manteca", "CA"), ("Lynwood", "CA"),
    ("Pawtucket", "RI"), ("Apple Valley", "CA"), ("Layton", "UT"), ("Turlock", "CA"),
    ("Temple", "TX"), ("Missouri City", "TX"), ("Redlands", "CA"), ("Lauderhill", "FL"),
    ("Milpitas", "CA"), ("Jacksonville", "NC"), ("Flagstaff", "AZ"), ("Flower Mound", "TX"),
    ("Weston", "FL"), ("Rancho Cordova", "CA"), ("Redondo Beach", "CA"), ("St. Charles", "MO"),
    ("Eau Claire", "WI"), ("North Richland Hills", "TX"), ("Bismarck", "ND"), ("Yorba Linda", "CA"),
    ("Kenner", "LA"), ("Walnut Creek", "CA"), ("Frederick", "MD"), ("Pittsburg", "CA"),
    ("Davis", "CA"), ("South San Francisco", "CA"), ("Camarillo", "CA"), ("North Little Rock", "AR"),
    ("Harlingen", "TX"), ("Yuba City", "CA"), ("San Clemente", "CA"), ("Laguna Niguel", "CA"),
    ("Delray Beach", "FL"), ("Pico Rivera", "CA"), ("Montebello", "CA"), ("Lodi", "CA"),
    ("New Braunfels", "TX"), ("Tamarac", "FL"), ("Madera", "CA"), ("Cheyenne", "WY"),
    ("Haverhill", "MA"), ("Utica", "NY"), ("La Habra", "CA"), ("Encinitas", "CA"),
    ("Greenville", "SC"), ("Cedar Park", "TX"), ("Tulare", "CA"), ("Monterey Park", "CA"),
    ("Mansfield", "TX"), ("Bristol", "CT"), ("Wellington", "FL"), ("Cupertino", "CA"),
    ("Gardena", "CA"), ("National City", "CA"), ("Grand Junction", "CO"), ("Rocklin", "CA"),
    ("Chapel Hill", "NC"), ("Broomfield", "CO"), ("Petaluma", "CA"), ("North Port", "FL"),
    ("Lakewood", "WA"), ("Huntington Park", "CA"), ("La Mesa", "CA"), ("Orland Park", "IL"),
    ("Lakeville", "MN"), ("Jupiter", "FL"), ("Rowlett", "TX"), ("Arcadia", "CA"),
    ("Redmond", "WA"), ("Lake Elsinore", "CA"), ("Ocala", "FL"), ("Tinley Park", "IL"),
    ("Port Orange", "FL"), ("Medford", "MA"), ("Coconut Creek", "FL"), ("Bowie", "MD"),
    ("Midwest City", "OK"), ("Fountain Valley", "CA"), ("Buckeye", "AZ"), ("Woodland", "CA"),
    ("Diamond Bar", "CA"), ("Santee", "CA"), ("Sanford", "FL"), ("Kettering", "OH"),
    ("New Brunswick", "NJ"), ("Decatur", "AL"), ("Margate", "FL"), ("Weymouth Town", "MA"),
    ("Hempstead", "NY"), ("Eastvale", "CA"), ("Porterville", "CA"), ("West Haven", "CT"),
    ("Brentwood", "CA"), ("Paramount", "CA"), ("Georgetown", "TX"), ("St. Peters", "MO"),
    ("Hanford", "CA"), ("Normal", "IL"), ("Rosemead", "CA"), ("Lehi", "UT"),
    ("Pocatello", "ID"), ("Highland", "CA"), ("Novato", "CA"), ("San Marcos", "TX"),
    ("Revere", "MA"), ("Pflugerville", "TX"), ("Bellevue", "NE"), ("Smyrna", "GA"),
    ("Sarasota", "FL"), ("Blue Springs", "MO"), ("Colton", "CA"), ("Euless", "TX"),
    ("Castle Rock", "CO"), ("Cathedral City", "CA"), ("Pensacola", "FL"), ("Yucaipa", "CA"),
    ("Watsonville", "CA"), ("Richland", "WA"), ("Delano", "CA"), ("Placentia", "CA"),
    ("West New York", "NJ"), ("Dublin", "CA"), ("Peabody", "MA"), ("Perth Amboy", "NJ"),
    ("Bradenton", "FL"), ("Gilroy", "CA"), ("DeSoto", "TX"), ("Harrisonburg", "VA"),
    ("Minnetonka", "MN"), ("Elkhart", "IN"), ("Glendora", "CA"), ("Southaven", "MS"),
    ("Joplin", "MO"), ("Palm Beach Gardens", "FL"), ("Brookhaven", "GA"), ("Plainfield", "NJ"),
    ("Palm Desert", "CA"), ("Huntersville", "NC"), ("Tigard", "OR"), ("Kentwood", "MI"),
    ("Doral", "FL"), ("Apple Valley", "MN"), ("Grapevine", "TX"), ("Aliso Viejo", "CA"),
    ("Sammamish", "WA"), ("Casa Grande", "AZ"), ("Pinellas Park", "FL"), ("West Sacramento", "CA"),
    ("Burien", "WA"), ("Commerce City", "CO"), ("Cerritos", "CA"), ("Downers Grove", "IL"),
    ("Coral Gables", "FL"), ("Wilson", "NC"), ("Poway", "CA"), ("Edina", "MN"),
    ("Rancho Santa Margarita", "CA"), ("La Mirada", "CA"), ("Cypress", "CA"), ("Galveston", "TX"),
    ("Murray", "UT"), ("Parker", "CO"), ("Bedford", "TX"), ("East Lansing", "MI"),
    ("Methuen", "MA"), ("Covina", "CA"), ("Olympia", "WA"), ("Euclid", "OH"),
    ("Salina", "KS"), ("Azusa", "CA"), ("Chesterfield", "MO"), ("Leesburg", "VA"),
    ("Dunwoody", "GA"), ("Roseville", "MI"), ("Bonita Springs", "FL"), ("Portage", "MI"),
    ("St. Louis Park", "MN"), ("Collierville", "TN"), ("Middletown", "CT"), ("East Providence", "RI"),
    ("Wauwatosa", "WI"), ("Mentor", "OH"), ("Ceres", "CA"), ("Cedar Hill", "TX"),
    ("San Luis Obispo", "CA"), ("Palm Springs", "CA"), ("Texas City", "TX"), ("Summerville", "SC"),
    ("Twin Falls", "ID"), ("Jeffersonville", "IN"), ("San Jacinto", "CA"), ("Altoona", "PA"),
    ("Columbus", "IN"), ("Apopka", "FL"), ("Elmhurst", "IL"), ("Maricopa", "AZ"),
    ("Glenview", "IL"), ("Cleveland Heights", "OH"), ("Draper", "UT"), ("Lincoln", "CA"),
    ("Lacey", "WA"), ("Strongsville", "OH"), ("Barnstable Town", "MA"), ("Wylie", "TX"),
    ("Sayreville", "NJ"), ("Charlottesville", "VA"), ("Littleton", "CO"), ("Titusville", "FL"),
    ("Newark", "CA"), ("Pittsfield", "MA"), ("Lombard", "IL"), ("Attleboro", "MA"),
    ("DeKalb", "IL"), ("Blacksburg", "VA"), ("Dublin", "OH"), ("Haltom City", "TX"),
    ("Lompoc", "CA"), ("El Centro", "CA"), ("Danville", "CA"), ("Jefferson City", "MO"),
    ("Cutler Bay", "FL"), ("Oakland Park", "FL"), ("North Miami Beach", "FL"), ("Freeport", "NY"),
    ("Moline", "IL"), ("Coachella", "CA"), ("Fort Pierce", "FL"), ("Smyrna", "TN"),
    ("Bountiful", "UT"), ("Fond du Lac", "WI"), ("Everett", "MA"), ("Keller", "TX"),
    ("Belleville", "IL"), ("Cleveland", "TN"), ("North Lauderdale", "FL"), ("Fairfield", "OH"),
    ("Salem", "MA"), ("Rancho Palos Verdes", "CA"), ("San Bruno", "CA"), ("Apex", "NC"),
    ("Midland", "MI"), ("Altamonte Springs", "FL"), ("Hutchinson", "KS"), ("Buffalo Grove", "IL"),
    ("Urbandale", "IA"), ("State College", "PA"), ("Urbana", "IL"), ("Plainfield", "IL"),
    ("Manassas", "VA"), ("Bartlett", "IL"), ("Kearny", "NJ"), ("Oro Valley", "AZ"),
    ("Findlay", "OH"), ("Rohnert Park", "CA"), ("Westfield", "MA"), ("Linden", "NJ"),
    ("Wilkes", "PA"), ("Woonsocket", "RI"), ("Leominster", "MA"), ("Shelton", "CT"),
    ("Brea", "CA"), ("Rockwall", "TX"), ("Riverton", "UT"), ("St. Cloud", "FL"),
    ("Quincy", "IL"), ("Morgan Hill", "CA"), ("Edmonds", "WA"), ("Burleson", "TX"),
    ("Beverly", "MA"), ("Mankato", "MN"), ("Hagerstown", "MD"), ("Campbell", "CA"),
    ("Beaumont", "CA"), ("La Puente", "CA"), ("Crystal Lake", "IL"), ("Fitchburg", "MA"),
    ("Carol Stream", "IL"), ("Hickory", "NC"), ("Streamwood", "IL"), ("Norwich", "CT"),
    ("Coppell", "TX"), ("San Gabriel", "CA"), ("Florence", "AL"), ("Peachtree Corners", "GA"),
    ("Brentwood", "TN"), ("Bozeman", "MT"), ("New Berlin", "WI"), ("Goose Creek", "SC"),
    ("Huntsville", "TX"), ("Prescott Valley", "AZ"), ("Maplewood", "MN"), ("Romeoville", "IL"),
    ("Duncanville", "TX"), ("The Colony", "TX"), ("Culver City", "CA"), ("Marlborough", "MA"),
    ("Hilton Head Island", "SC"), ("Moorhead", "MN"), ("Calexico", "CA"), ("Bullhead City", "AZ"),
    ("La Quinta", "CA"), ("Lancaster", "OH"), ("Wausau", "WI"), ("Sherman", "TX"),
    ("Ocoee", "FL"), ("Shakopee", "MN"), ("Woburn", "MA"), ("Bremerton", "WA"),
    ("Rock Island", "IL"), ("Muskogee", "OK"), ("Cape Girardeau", "MO"), ("Greenacres", "FL"),
    ("Ormond Beach", "FL"), ("Hallandale Beach", "FL"), ("Stanton", "CA"), ("Puyallup", "WA"),
    ("Pacifica", "CA"), ("Hanover Park", "IL"), ("Hurst", "TX"), ("Marana", "AZ"),
    ("Carpentersville", "IL"), ("Oakley", "CA"), ("Huber Heights", "OH"), ("Lancaster", "TX"),
    ("Montclair", "CA"), ("Wheeling", "IL"), ("Brookfield", "WI"), ("Park Ridge", "IL"),
    ("Roy", "UT"), ("Winter Garden", "FL"), ("Chelsea", "MA"), ("Valley Stream", "NY"), 
    ("Lake Oswego", "OR"), ("Friendswood", "TX"), ("Westerville", "OH"), ("Northglenn", "CO"),
    ("Phenix City", "AL"), ("Grove City", "OH"), ("Texarkana", "TX"), ("Addison", "IL"),
    ("Lincoln Park", "MI"), ("Calumet City", "IL"), ("Aventura", "FL"), ("Martinez", "CA"),
    ("Greenfield", "WI"), ("Apache Junction", "AZ"), ("Monrovia", "CA"), ("Weslaco", "TX"),
    ("Keizer", "OR"), ("Spanish Fork", "UT"), ("Panama City", "FL"),
    ("Oak Hill", "AL"), ("Bettles", "AK"), ("Winkelman", "AZ"), ("Victoria", "AR"), ("Kingstree", "SC"),
]



    scraper = CityDataScraper()
    
    print("\nTest 1: URL Construction & Variations")
    print("-" * 60)
    for city, state in test_cities:
        urls = scraper.construct_url(city, state)
        print(f"\n{city}, {state}:")
        for i, url in enumerate(urls, 1):
            print(f"  Option {i}: {url}")
    
    print("\n" + "=" * 60)
    print("Test 2: Scraping Sample Cities")
    print("=" * 60)
    print("\nThis will test actual scraping with delays...")
    
    df = scraper.scrape_multiple_cities(test_cities, delay_range=(2, 4))
    
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"\nScraped {len(df)} cities")
    print("\nData Preview:")
    print(df.to_string())
    
    print("\nData Fields Collected:")
    print(df.columns.tolist())
    
    print("\nSuccess Summary:")
    successful = df[df['url'].notna() & ~df.get('error', pd.Series()).notna()]
    print(f"  Successful: {len(successful)}/{len(df)} cities")
    print(f"  Failed: {len(df) - len(successful)}/{len(df)} cities")
    
    # Show which fields have data
    print("\nData Coverage:")
    data_fields = ['median_income', 'unemployment_rate', 'cost_of_living_index', 
                   'population', 'median_age', 'land_area_sq_mi', 'population_density', 
                   'population_per_sq_mi', 'area_classification',
                   'college_ed_rate', 'avg_commute_time']
    for field in data_fields:
        if field in df.columns:
            count = df[field].notna().sum()
            pct = (count / len(df) * 100)
            print(f"  {field}: {count}/{len(df)} ({pct:.0f}%)")
    
    # Save test results
    output_file = 'citydata_test_results2.csv'
    df.to_csv(output_file, index=False)
    print(f"\n[OK] Test results saved to {output_file}")
    
    return df


if __name__ == "__main__":
    # Run test
    df = test_scraper()
    
    print("\n" + "=" * 60)
    print("TO USE THIS SCRAPER FOR ALL 150 CITIES:")
    print("=" * 60)
    print("""
from citydata_scraper import CityDataScraper
from cities_list import TOP_150_US_CITIES

scraper = CityDataScraper()
df = scraper.scrape_multiple_cities(TOP_150_US_CITIES, delay_range=(3, 6))
df.to_csv('citydata_scraped_data.csv', index=False)

# This will take approximately 7-15 minutes for 150 cities
# (3-6 seconds delay × 150 cities = 450-900 seconds)
    """)
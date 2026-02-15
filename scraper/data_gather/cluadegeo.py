"""
Enhanced City Data Collection Script with Census API Integration
"""

import pandas as pd
import requests
from geopy.distance import geodesic
from geopy.geocoders import Nominatim
import time
import json

# Census API key - Replace with your own
CENSUS_API_KEY = "52fa1dd3e87e1edcbc867dced37da953a7947926"

# State to region mapping (same as before)
STATE_REGIONS = {
    'CT': 'Northeast', 'ME': 'Northeast', 'MA': 'Northeast', 'NH': 'Northeast',
    'RI': 'Northeast', 'VT': 'Northeast', 'NJ': 'Northeast', 'NY': 'Northeast',
    'PA': 'Northeast', 'IL': 'Midwest', 'IN': 'Midwest', 'MI': 'Midwest', 
    'OH': 'Midwest', 'WI': 'Midwest', 'IA': 'Midwest', 'KS': 'Midwest', 
    'MN': 'Midwest', 'MO': 'Midwest', 'NE': 'Midwest', 'ND': 'Midwest', 
    'SD': 'Midwest', 'DE': 'South', 'FL': 'South', 'GA': 'South', 'MD': 'South',
    'NC': 'South', 'SC': 'South', 'VA': 'South', 'WV': 'South', 'AL': 'South', 
    'KY': 'South', 'MS': 'South', 'TN': 'South', 'AR': 'South', 'LA': 'South', 
    'OK': 'South', 'TX': 'South', 'AZ': 'West', 'CO': 'West', 'ID': 'West', 
    'MT': 'West', 'NV': 'West', 'NM': 'West', 'UT': 'West', 'WY': 'West',
    'AK': 'West', 'CA': 'West', 'HI': 'West', 'OR': 'West', 'WA': 'West'
}

STATE_FIPS = {
    'AL': '01', 'AK': '02', 'AZ': '04', 'AR': '05', 'CA': '06', 'CO': '08',
    'CT': '09', 'DE': '10', 'FL': '12', 'GA': '13', 'HI': '15', 'ID': '16',
    'IL': '17', 'IN': '18', 'IA': '19', 'KS': '20', 'KY': '21', 'LA': '22',
    'ME': '23', 'MD': '24', 'MA': '25', 'MI': '26', 'MN': '27', 'MS': '28',
    'MO': '29', 'MT': '30', 'NE': '31', 'NV': '32', 'NH': '33', 'NJ': '34',
    'NM': '35', 'NY': '36', 'NC': '37', 'ND': '38', 'OH': '39', 'OK': '40',
    'OR': '41', 'PA': '42', 'RI': '44', 'SC': '45', 'SD': '46', 'TN': '47',
    'TX': '48', 'UT': '49', 'VT': '50', 'VA': '51', 'WA': '53', 'WV': '54',
    'WI': '55', 'WY': '56', 'DC': '11'
}

# Major Metro Areas (>2M population)
MAJOR_METROS = {
    'New York': (40.7128, -74.0060), 'Los Angeles': (34.0522, -118.2437),
    'Chicago': (41.8781, -87.6298), 'Dallas': (32.7767, -96.7970),
    'Houston': (29.7604, -95.3698), 'Washington': (38.9072, -77.0369),
    'Philadelphia': (39.9526, -75.1652), 'Miami': (25.7617, -80.1918),
    'Atlanta': (33.7490, -84.3880), 'Boston': (42.3601, -71.0589),
    'Phoenix': (33.4484, -112.0740), 'San Francisco': (37.7749, -122.4194),
    'Riverside': (33.9806, -117.3755), 'Detroit': (42.3314, -83.0458),
    'Seattle': (47.6062, -122.3321), 'Minneapolis': (44.9778, -93.2650),
    'San Diego': (32.7157, -117.1611), 'Tampa': (27.9506, -82.4572),
    'Denver': (39.7392, -104.9903), 'St. Louis': (38.6270, -90.1994),
    'Baltimore': (39.2904, -76.6122), 'Charlotte': (35.2271, -80.8431),
    'Orlando': (28.5383, -81.3792), 'San Antonio': (29.4241, -98.4936),
    'Portland': (45.5152, -122.6784), 'Sacramento': (38.5816, -121.4944),
    'Pittsburgh': (40.4406, -79.9959), 'Las Vegas': (36.1699, -115.1398),
    'Cincinnati': (39.1031, -84.5120), 'Kansas City': (39.0997, -94.5786),
    'Columbus': (39.9612, -82.9988), 'Indianapolis': (39.7684, -86.1581),
    'Cleveland': (41.4993, -81.6944), 'Austin': (30.2672, -97.7431)
}

# Large Metro Areas (>500k population)
LARGE_METROS = {
    'Milwaukee': (43.0389, -87.9065), 'Nashville': (36.1627, -86.7816),
    'Memphis': (35.1495, -90.0490), 'Louisville': (38.2527, -85.7585),
    'Richmond': (37.5407, -77.4360), 'Oklahoma City': (35.4676, -97.5164),
    'Raleigh': (35.7796, -78.6382), 'Birmingham': (33.5207, -86.8025),
    'Buffalo': (42.8864, -78.8784), 'Rochester': (43.1566, -77.6088),
    'Grand Rapids': (42.9634, -85.6681), 'Tucson': (32.2226, -110.9747),
    'Fresno': (36.7378, -119.7871), 'Tulsa': (36.1540, -95.9928),
    'Salt Lake City': (40.7608, -111.8910), 'New Orleans': (29.9511, -90.0715),
    'Honolulu': (21.3099, -157.8581), 'El Paso': (31.7619, -106.4850),
    'Albuquerque': (35.0844, -106.6504), 'Omaha': (41.2565, -95.9345),
    'Boise': (43.6150, -116.2023), 'Colorado Springs': (38.8339, -104.8214),
    'Wichita': (37.6872, -97.3301), 'Arlington': (32.7357, -97.1081),
    'Bakersfield': (35.3733, -119.0187), 'Aurora': (39.7294, -104.8319),
    'Anaheim': (33.8366, -117.9143), 'Santa Ana': (33.7455, -117.8677),
    'Corpus Christi': (27.8006, -97.3964), 'Lexington': (38.0406, -84.5037),
    'Stockton': (37.9577, -121.2908), 'Henderson': (36.0395, -114.9817),
    'Saint Paul': (44.9537, -93.0900), 'St. Petersburg': (27.7676, -82.6403),
    'Lincoln': (40.8136, -96.7026), 'Plano': (33.0198, -96.6989),
    'Irvine': (33.6846, -117.8265), 'Chesapeake': (36.7682, -76.2875),
    'Newark': (40.7357, -74.1724), 'Fort Wayne': (41.0793, -85.1394),
    'Durham': (35.9940, -78.8986), 'Jersey City': (40.7178, -74.0431),
    'Chula Vista': (32.6401, -117.0842), 'Toledo': (41.6528, -83.5379),
    'Madison': (43.0731, -89.4012), 'Greensboro': (36.0726, -79.7920),
    'Chandler': (33.3062, -111.8413), 'Laredo': (27.5306, -99.4803),
    'Norfolk': (36.8508, -76.2859), 'Winston-Salem': (36.0999, -80.2442),
    'Glendale': (33.5387, -112.1860), 'Reno': (39.5296, -119.8138),
    'Hialeah': (25.8576, -80.2781), 'Garland': (32.9126, -96.6389),
    'Scottsdale': (33.4942, -111.9261), 'Irving': (32.8140, -96.9489),
    'Lubbock': (33.5779, -101.8552), 'Baton Rouge': (30.4515, -91.1871),
    'Gilbert': (33.3528, -111.7890), 'Spokane': (47.6588, -117.4260),
    'Des Moines': (41.6005, -93.6091), 'Akron': (41.0814, -81.5190),
    'Modesto': (37.6391, -120.9969), 'Fayetteville': (35.0527, -78.8784),
    'Tacoma': (47.2529, -122.4443), 'Oxnard': (34.1975, -119.1771),
    'Fontana': (34.0922, -117.4350), 'Columbus': (32.4609, -84.9877),
    'Montgomery': (32.3668, -86.3000), 'Moreno Valley': (33.9425, -117.2297),
    'Shreveport': (32.5252, -93.7502), 'Aurora': (41.7606, -88.3201),
    'Yonkers': (40.9312, -73.8987), 'Huntington Beach': (33.6603, -117.9992),
    'Little Rock': (34.7465, -92.2896), 'Augusta': (33.4735, -82.0105),
    'Amarillo': (35.2220, -101.8313), 'Glendale': (34.1425, -118.2551),
    'Mobile': (30.6954, -88.0399), 'Grand Prairie': (32.7459, -96.9978),
    'Salt Lake City': (40.7608, -111.8910), 'Tallahassee': (30.4383, -84.2807),
    'Huntsville': (34.7304, -86.5861), 'Overland Park': (38.9822, -94.6708),
    'Knoxville': (35.9606, -83.9207), 'Port St. Lucie': (27.2730, -80.3582),
    'Worcester': (42.2626, -71.8023), 'Brownsville': (25.9017, -97.4975),
    'Tempe': (33.4255, -111.9400), 'Cape Coral': (26.5629, -81.9495),
    'McKinney': (33.1972, -96.6397), 'Vancouver': (45.6387, -122.6615),
    'Sioux Falls': (43.5460, -96.7313), 'Peoria': (40.6936, -89.5890),
    'Ontario': (34.0633, -117.6509), 'Rancho Cucamonga': (34.1064, -117.5931),
    'Oceanside': (33.1959, -117.3795), 'Elk Grove': (38.4088, -121.3716),
    'Corona': (33.8753, -117.5664), 'Eugene': (44.0521, -123.0868),
    'Salem': (44.9429, -123.0351), 'Lancaster': (34.6868, -118.1542),
    'Pembroke Pines': (26.0034, -80.2962), 'Springfield': (37.2090, -93.2923),
    'Hollywood': (26.0112, -80.1495), 'Clarksville': (36.5298, -87.3595),
    'Santa Clarita': (34.3917, -118.5426), 'Garden Grove': (33.7746, -117.9415),
    'Murfreesboro': (35.8456, -86.3903), 'Ann Arbor': (42.2808, -83.7430)
}

class CityDataCollector:
    def __init__(self, api_key=None):
        self.api_key = api_key or CENSUS_API_KEY
        self.geolocator = Nominatim(user_agent="city_data_collector_v2", timeout=10)
        
    def get_city_coordinates(self, city, state):
        """Get latitude and longitude for a city"""
        try:
            location = self.geolocator.geocode(f"{city}, {state}, USA")
            if location:
                return (location.latitude, location.longitude)
        except Exception as e:
            print(f"  Warning: Geocoding error for {city}, {state}: {e}")
        return None
    
    def get_census_population(self, city, state):
        """Get population from Census ACS 5-Year estimate"""
        state_fips = STATE_FIPS.get(state)
        if not state_fips:
            return None, None
        
        url = "https://api.census.gov/data/2022/acs/acs5"
        
        params = {
            'get': 'NAME,B01003_001E',
            'for': 'place:*',
            'in': f'state:{state_fips}',
            'key': self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                # Try exact matches first (prefer "city" designation)
                city_lower = city.lower()
                best_match = None
                best_match_priority = 999
                
                for row in data[1:]:
                    name = row[0].lower()
                    
                    # Priority 1: Exact match with "city"
                    if f"{city_lower} city" in name:
                        if best_match_priority > 1:
                            best_match = row
                            best_match_priority = 1
                            print(f"  DEBUG: Exact city match: '{row[0]}' with pop {row[1]}")
                    
                    # Priority 2: Exact match with "town"
                    elif f"{city_lower} town" in name and best_match_priority > 2:
                        best_match = row
                        best_match_priority = 2
                        print(f"  DEBUG: Exact town match: '{row[0]}' with pop {row[1]}")
                    
                    # Priority 3: Exact match with other designations
                    elif name.startswith(city_lower + " ") and best_match_priority > 3:
                        best_match = row
                        best_match_priority = 3
                        print(f"  DEBUG: Other exact match: '{row[0]}' with pop {row[1]}")
                
                if best_match:
                    population = int(best_match[1]) if best_match[1] and best_match[1] != '-666666666' else None
                    place_fips = best_match[3]
                    return population, place_fips
                return None, None
                
        except Exception as e:
            print(f"  Warning: Census API error for {city}, {state}: {e}")
            return None, None
    
    def calculate_distance_to_metro(self, city_coords, city_name):
        """Calculate distance to nearest metro area"""
        if not city_coords:
            return None, None, None
        
        # Check if city IS a major metro
        for metro_name, metro_coords in MAJOR_METROS.items():
            if self._city_matches_metro(city_name, metro_name):
                return 0, metro_name, "Major Metro (>2M)"
        
        # Check if city IS a large metro
        is_large_metro = False
        for metro_name, metro_coords in LARGE_METROS.items():
            if self._city_matches_metro(city_name, metro_name):
                is_large_metro = True
                break
        
        # Calculate distances
        if is_large_metro:
            # For large metros, only check major metros
            metros_to_check = MAJOR_METROS
            metro_type = "Large Metro (>500k)"
        else:
            # For other cities, check both
            metros_to_check = {**MAJOR_METROS, **LARGE_METROS}
            metro_type = "Other City"
        
        min_distance = float('inf')
        nearest_metro = None
        
        for metro_name, metro_coords in metros_to_check.items():
            # Skip if this is the same city
            if self._city_matches_metro(city_name, metro_name):
                continue
                
            distance = geodesic(city_coords, metro_coords).miles
            if distance < min_distance:
                min_distance = distance
                nearest_metro = metro_name
        
        if is_large_metro:
            return round(min_distance, 2), nearest_metro, metro_type
        else:
            return round(min_distance, 2), nearest_metro, metro_type
    
    def _city_matches_metro(self, city_name, metro_name):
        """Check if city name matches metro area name"""
        city_lower = city_name.lower().replace('.', '')
        metro_lower = metro_name.lower().replace('.', '')
        
        # Check both directions
        return (city_lower in metro_lower or metro_lower in city_lower or
                city_lower.split()[0] == metro_lower.split()[0])
    
    def process_city(self, city_name, state_abbr):
        """Process a single city and collect all data"""
        print(f"Processing: {city_name}, {state_abbr}")
        
        result = {
            'City': city_name,
            'State': state_abbr,
            'Region': STATE_REGIONS.get(state_abbr, 'Unknown'),
            'Population': None,
            'Distance to Nearest Metro (miles)': None,
            'Nearest Metro': None,
            'City Type': None,
            'Latitude': None,
            'Longitude': None
        }
        
        # Get coordinates
        coords = self.get_city_coordinates(city_name, state_abbr)
        if coords:
            result['Latitude'] = round(coords[0], 6)
            result['Longitude'] = round(coords[1], 6)
        
        # Get Census data
        population, _ = self.get_census_population(city_name, state_abbr)
        result['Population'] = population
        
        # Calculate distance to nearest metro
        distance, nearest_metro, city_type = self.calculate_distance_to_metro(coords, city_name)
        result['Distance to Nearest Metro (miles)'] = distance
        result['Nearest Metro'] = nearest_metro
        result['City Type'] = city_type
        
        time.sleep(1)  # Rate limiting
        
        return result
    
    def process_city_list(self, cities_df):
        """Process multiple cities from a DataFrame"""
        results = []
        total = len(cities_df)
        
        for idx, row in cities_df.iterrows():
            print(f"\n[{idx+1}/{total}]", end=" ")
            city = row['City']
            state = row['State']
            result = self.process_city(city, state)
            results.append(result)
        
        return pd.DataFrame(results)

# Convenience function
def collect_city_data(cities_input, api_key=None):
    """
    Collect city data from a DataFrame or file path
    
    Args:
        cities_input: DataFrame with City/State columns, or path to CSV/Excel
        api_key: Census API key (optional if set in script)
    
    Returns:
        DataFrame with collected data
    """
    collector = CityDataCollector(api_key)
    
    # Load data if file path provided
    if isinstance(cities_input, str):
        if cities_input.endswith('.csv'):
            cities_df = pd.read_csv(cities_input)
        elif cities_input.endswith(('.xlsx', '.xls')):
            cities_df = pd.read_excel(cities_input)
        else:
            raise ValueError("File must be CSV or Excel format")
    else:
        cities_df = cities_input
    
    # Validate columns
    if 'City' not in cities_df.columns or 'State' not in cities_df.columns:
        raise ValueError("DataFrame must have 'City' and 'State' columns")
    
    return collector.process_city_list(cities_df)

# Example usage
if __name__ == "__main__":
    # Hardcoded city list
    cities_list = [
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
    
    # Convert to DataFrame
    cities = pd.DataFrame(cities_list, columns=['City', 'State'])
    
    print("=" * 70)
    print("CITY DATA COLLECTION SCRIPT")
    print("=" * 70)
    print(f"\nProcessing {len(cities)} cities...")
    print(f"\nIMPORTANT: Add your Census API key to line 12 of this script!")
    print(f"Get one free at: https://api.census.gov/data/key_signup.html\n")
    
    results = collect_city_data(cities)
    
    # Save to CSV
    output_csv = 'city_data_results.csv'
    results.to_csv(output_csv, index=False)
    print(f"\n\nResults saved to: {output_csv}")
    
    # Also save to Excel
    output_excel = 'city_data_results.xlsx'
    results.to_excel(output_excel, index=False)
    print(f"Results saved to: {output_excel}")
    
    print("\n" + "=" * 70)
    print("SAMPLE OF RESULTS (first 10 cities)")
    print("=" * 70)
    print(results.head(10).to_string(index=False))
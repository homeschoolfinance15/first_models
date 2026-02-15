"""
Process Zillow ZHVI Data - Median Home Price (with optional price/sqft calculation)

Required File:
- City_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv (Median Home Values)

Optional Files (if available):
- City_median_ppsf_uc_sfrcondo_sm_month.csv (Price per Sq Ft)
- redfin_city_market_tracker.csv (Redfin data with price/sqft)

If price/sqft file not available, estimates will be calculated using typical home sizes.
"""

import pandas as pd
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import warnings
warnings.filterwarnings('ignore')

# Full city list (149 cities)
CITIES =  [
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

# CITIES = [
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
#     ("Uniontown", "AL"), ("Tchula", "MS"), ("Eutaw", "AL"), ("Cairo", "IL"),
#     ("East Palestine", "OH"), ("Benton Harbor", "MI"), ("Highland Park", "MI"), ("Chester", "PA"),
#     ("Braddock", "PA"), ("Wilmington", "DE"), ("Johnstown", "PA"), ("Steubenville", "OH"),
#     ("Port Huron", "MI"), ("Lawton", "OK"), ("Pharr", "TX")
# ]
# CITIES = [
#     ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"),
#     ("Houston", "TX"), ("Phoenix", "AZ"), ("Philadelphia", "PA"),
#     ("San Antonio", "TX"), ("San Diego", "CA"), ("Dallas", "TX"),
#     ("Jacksonville", "FL"), ("Fort Worth", "TX"), ("Austin", "TX"),
#     ("San Jose", "CA"), ("Charlotte", "NC"), ("Columbus", "OH"),
#     ("Indianapolis", "IN"), ("San Francisco", "CA"), ("Seattle", "WA"),
#     ("Denver", "CO"), ("Oklahoma City", "OK"), ("Nashville", "TN"),
#     ("Washington", "DC"), ("El Paso", "TX"), ("Las Vegas", "NV"),
#     ("Boston", "MA"), ("Detroit", "MI"), ("Portland", "OR"),
#     ("Louisville", "KY"), ("Memphis", "TN"), ("Baltimore", "MD"),
#     ("Albuquerque", "NM"), ("Milwaukee", "WI"), ("Tucson", "AZ"),
#     ("Fresno", "CA"), ("Sacramento", "CA"), ("Atlanta", "GA"),
#     ("Mesa", "AZ"), ("Kansas City", "MO"), ("Colorado Springs", "CO"),
#     ("Raleigh", "NC"), ("Omaha", "NE"), ("Miami", "FL"),
#     ("Virginia Beach", "VA"), ("Long Beach", "CA"), ("Oakland", "CA"),
#     ("Minneapolis", "MN"), ("Bakersfield", "CA"), ("Tulsa", "OK"),
#     ("Tampa", "FL"), ("Arlington", "TX"), ("Wichita", "KS"),
#     ("Aurora", "CO"), ("New Orleans", "LA"), ("Cleveland", "OH"),
#     ("Honolulu", "HI"), ("Anaheim", "CA"), ("Henderson", "NV"),
#     ("Orlando", "FL"), ("Lexington", "KY"), ("Stockton", "CA"),
#     ("Riverside", "CA"), ("Corpus Christi", "TX"), ("Irvine", "CA"),
#     ("Cincinnati", "OH"), ("Santa Ana", "CA"), ("Newark", "NJ"),
#     ("St. Paul", "MN"), ("Pittsburgh", "PA"), ("Greensboro", "NC"),
#     ("Durham", "NC"), ("Lincoln", "NE"), ("Jersey City", "NJ"),
#     ("Plano", "TX"), ("Anchorage", "AK"), ("North Las Vegas", "NV"),
#     ("St. Louis", "MO"), ("Madison", "WI"), ("Chandler", "AZ"),
#     ("Gilbert", "AZ"), ("Reno", "NV"), ("Buffalo", "NY"),
#     ("Chula Vista", "CA"), ("Fort Wayne", "IN"), ("Lubbock", "TX"),
#     ("Toledo", "OH"), ("St. Petersburg", "FL"), ("Laredo", "TX"),
#     ("Irving", "TX"), ("Chesapeake", "VA"), ("Glendale", "AZ"),
#     ("Winston-Salem", "NC"), ("Port St. Lucie", "FL"), ("Scottsdale", "AZ"),
#     ("Garland", "TX"), ("Boise City", "ID"), ("Norfolk", "VA"),
#     ("Spokane", "WA"), ("Richmond", "VA"), ("Fremont", "CA"),
#     ("Huntsville", "AL"), ("Hialeah", "FL"), ("San Bernardino", "CA"),
#     ("Tacoma", "WA"), ("Moreno Valley", "CA"), ("Fontana", "CA"),
#     ("Des Moines", "IA"), ("Newport News", "VA"), ("Oxnard", "CA"),
#     ("Fayetteville", "NC"), ("Midland", "TX"), ("Yonkers", "NY"),
#     ("Huntington Beach", "CA"), ("Montgomery", "AL"), ("Augusta", "GA"),
#     ("Shreveport", "LA"), ("Akron", "OH"), ("Glendale", "CA"),
#     ("Tempe", "AZ"), ("Grand Rapids", "MI"), ("Cape Coral", "FL"),
#     ("Amarillo", "TX"), ("Salt Lake City", "UT"), ("Pembroke Pines", "FL"),
#     ("Tallahassee", "FL"), ("Galt", "CA"), ("Elk Grove", "CA"),
#     ("Overland Park", "KS"), ("Knoxville", "TN"), ("Mobile", "AL"),
#     ("Worcester", "MA"), ("Brownsville", "TX"), ("Vancouver", "WA"),
#     ("Fort Lauderdale", "FL"), ("Little Rock", "AR"), ("Joliet", "IL"),
#     ("Denton", "TX"), ("New Haven", "CT"), ("Providence", "RI"),
#     ("Gainesville", "FL"), ("Peosta", "IA"), ("Rancho Cucamonga", "CA"),
#     ("Chattanooga", "TN"), ("Santa Clarita", "CA"), ("Springfield", "MO"),
#     ("Carrollton", "TX"), ("Boise", "ID"), ("Palm Bay", "FL"),
#     ("Eagan", "MN"), ("Garden Grove", "CA")
# ]

STATE_ABBR_TO_NAME = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
    'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
    'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
    'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York',
    'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
    'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah',
    'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
    'WI': 'Wisconsin', 'WY': 'Wyoming', 'DC': 'District of Columbia'
}

# Typical home sizes by region (square feet) - national averages
TYPICAL_HOME_SIZES = {
    'Northeast': 1800,  # Smaller, older homes
    'Midwest': 2000,    # Average size
    'South': 2200,      # Larger homes
    'West': 1900,       # Mix of sizes
}

REGION_MAP = {
    'CT': 'Northeast', 'ME': 'Northeast', 'MA': 'Northeast', 'NH': 'Northeast',
    'RI': 'Northeast', 'VT': 'Northeast', 'NJ': 'Northeast', 'NY': 'Northeast', 'PA': 'Northeast',
    'IL': 'Midwest', 'IN': 'Midwest', 'MI': 'Midwest', 'OH': 'Midwest', 'WI': 'Midwest',
    'IA': 'Midwest', 'KS': 'Midwest', 'MN': 'Midwest', 'MO': 'Midwest', 'NE': 'Midwest',
    'ND': 'Midwest', 'SD': 'Midwest',
    'DE': 'South', 'FL': 'South', 'GA': 'South', 'MD': 'South', 'NC': 'South',
    'SC': 'South', 'VA': 'South', 'DC': 'South', 'WV': 'South', 'AL': 'South',
    'KY': 'South', 'MS': 'South', 'TN': 'South', 'AR': 'South', 'LA': 'South',
    'OK': 'South', 'TX': 'South',
    'AZ': 'West', 'CO': 'West', 'ID': 'West', 'MT': 'West', 'NV': 'West',
    'NM': 'West', 'UT': 'West', 'WY': 'West', 'AK': 'West', 'CA': 'West',
    'HI': 'West', 'OR': 'West', 'WA': 'West'
}

def load_zillow_zhvi(filepath):
    """Load Zillow Home Value Index data"""
    print(f"Loading Zillow ZHVI data from: {filepath.name}")
    
    try:
        df = pd.read_csv(filepath)
        date_columns = [col for col in df.columns if '-' in str(col) and col not in ['RegionID', 'SizeRank']]
        
        if not date_columns:
            print("  [FAIL] No date columns found")
            return {}
        
        latest_col = date_columns[-1]
        print(f"  ✓ Latest data: {latest_col}")
        print(f"  ✓ Total cities: {len(df)}")
        
        zhvi_data = {}
        for _, row in df.iterrows():
            city = str(row.get('RegionName', '')).strip()
            state = str(row.get('StateName', '')).strip()
            value = row.get(latest_col, None)
            
            if city and state and pd.notna(value):
                zhvi_data[f"{city}|{state}"] = {
                    'median_home_value': float(value),
                    'data_date': latest_col
                }
        
        print(f"  ✓ Loaded {len(zhvi_data)} cities")
        return zhvi_data
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return {}

def load_optional_ppsf(filepath):
    """Try to load price per sqft data if file exists"""
    if not filepath.exists():
        return {}
    
    print(f"\nFound optional Price/SqFt file: {filepath.name}")
    
    try:
        df = pd.read_csv(filepath)
        date_columns = [col for col in df.columns if '-' in str(col) and col not in ['RegionID', 'SizeRank']]
        
        if not date_columns:
            return {}
        
        latest_col = date_columns[-1]
        print(f"  ✓ Latest data: {latest_col}")
        
        ppsf_data = {}
        for _, row in df.iterrows():
            city = str(row.get('RegionName', '')).strip()
            state = str(row.get('StateName', '')).strip()
            value = row.get(latest_col, None)
            
            if city and state and pd.notna(value):
                ppsf_data[f"{city}|{state}"] = {
                    'price_per_sqft': float(value),
                    'data_date': latest_col
                }
        
        print(f"  ✓ Loaded {len(ppsf_data)} cities")
        return ppsf_data
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return {}

def estimate_price_per_sqft(median_value, state_abbr):
    """Estimate price per sqft from median value and typical home size"""
    region = REGION_MAP.get(state_abbr, 'South')
    typical_size = TYPICAL_HOME_SIZES[region]
    
    # Adjust for expensive markets (smaller homes)
    if median_value > 800000:
        typical_size *= 0.85  # High-cost areas have smaller homes
    elif median_value > 500000:
        typical_size *= 0.95
    
    return median_value / typical_size

def match_city_data(city, state_abbr, zhvi_data, ppsf_data):
    """Match city to data"""
    state_name = STATE_ABBR_TO_NAME.get(state_abbr, state_abbr)
    
    city_variations = [city]
    if city == "St. Paul":
        city_variations.append("Saint Paul")
    elif city == "St. Louis":
        city_variations.append("Saint Louis")
    elif city == "St. Petersburg":
        city_variations.append("Saint Petersburg")
    
    result = {
        'median_home_value': None,
        'price_per_sqft': None,
        'ppsf_source': None,
        'data_date': None
    }
    
    for city_var in city_variations:
        for key in [f"{city_var}|{state_name}", f"{city_var}|{state_abbr}"]:
            if key in zhvi_data:
                result['median_home_value'] = zhvi_data[key]['median_home_value']
                result['data_date'] = zhvi_data[key]['data_date']
            if key in ppsf_data:
                result['price_per_sqft'] = ppsf_data[key]['price_per_sqft']
                result['ppsf_source'] = 'Zillow'
    
    # Estimate price/sqft if not found
    if result['median_home_value'] and not result['price_per_sqft']:
        result['price_per_sqft'] = estimate_price_per_sqft(
            result['median_home_value'], 
            state_abbr
        )
        result['ppsf_source'] = 'Estimated'
    
    return result

def create_excel_output(housing_data, output_path):
    """Create Excel file"""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Housing Prices'
    
    headers = [
        'City', 'State',
        'Median Home Value ($)', 'Price per Sq Ft ($)',
        'Price/SqFt Source', 'Data Date'
    ]
    
    # Style
    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    for row_num, data in enumerate(housing_data, 2):
        ws.cell(row=row_num, column=1, value=data['City']).border = thin_border
        ws.cell(row=row_num, column=2, value=data['State']).border = thin_border
        
        cell = ws.cell(row=row_num, column=3, value=data.get('median_home_value'))
        cell.number_format = '$#,##0'
        cell.border = thin_border
        
        cell = ws.cell(row=row_num, column=4, value=data.get('price_per_sqft'))
        cell.number_format = '$#,##0'
        cell.border = thin_border
        
        ws.cell(row=row_num, column=5, value=data.get('ppsf_source', 'N/A')).border = thin_border
        ws.cell(row=row_num, column=6, value=data.get('data_date', 'N/A')).border = thin_border
    
    ws.column_dimensions['A'].width = 22
    ws.column_dimensions['B'].width = 8
    ws.column_dimensions['C'].width = 22
    ws.column_dimensions['D'].width = 18
    ws.column_dimensions['E'].width = 18
    ws.column_dimensions['F'].width = 15
    
    ws.freeze_panes = 'A2'
    wb.save(output_path)

def main():
    """Main execution"""
    print("=" * 70)
    print("Zillow Housing Data Processor")
    print("=" * 70)
    
    current_dir = Path.cwd()
    
    zhvi_file = current_dir / "City_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"
    ppsf_file = current_dir / "City_median_ppsf_uc_sfrcondo_sm_month.csv"
    
    print(f"\nLooking in: {current_dir}\n")
    
    # Load ZHVI (required)
    zhvi_data = load_zillow_zhvi(zhvi_file)
    
    if not zhvi_data:
        print("\n" + "=" * 70)
        print("ERROR: ZHVI file not found or invalid!")
        print("=" * 70)
        print("\nDownload from: https://www.zillow.com/research/data/")
        print("Look for: 'ZHVI Single-Family Homes Time Series'")
        print(f"Save as: {zhvi_file.name}")
        print(f"In folder: {current_dir}")
        return
    
    # Load price/sqft (optional)
    ppsf_data = load_optional_ppsf(ppsf_file)
    
    if not ppsf_data:
        print("\n" + "!" * 70)
        print("NOTE: Price/SqFt file not found - will use estimates")
        print("!" * 70)
        print("\nFor actual price/sqft data, try:")
        print("1. Redfin: https://www.redfin.com/news/data-center/")
        print("2. Realtor.com: https://www.realtor.com/research/data/")
        print("\nUsing estimated price/sqft based on regional averages...")
    
    # Process cities
    print("\n" + "=" * 70)
    print("Processing cities...")
    print("=" * 70 + "\n")
    
    housing_data = []
    found = 0
    estimated = 0
    
    for city, state in CITIES:
        result = match_city_data(city, state, zhvi_data, ppsf_data)
        
        housing_data.append({
            'City': city,
            'State': state,
            'median_home_value': result['median_home_value'],
            'price_per_sqft': result['price_per_sqft'],
            'ppsf_source': result['ppsf_source'],
            'data_date': result['data_date']
        })
        
        if result['median_home_value']:
            found += 1
            source_icon = "📊" if result['ppsf_source'] == 'Zillow' else "📐"
            print(f"{city:25} {state:3} - ✓ ${result['median_home_value']:>10,.0f} | {source_icon} ${result['price_per_sqft']:>6,.0f}/sqft")
            if result['ppsf_source'] == 'Estimated':
                estimated += 1
        else:
            print(f"{city:25} {state:3} - ✗ Not found")
    
    # Create output
    output_path = current_dir / 'housing_prices.xlsx'
    create_excel_output(housing_data, output_path)
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Total cities: {len(CITIES)}")
    print(f"Found in Zillow: {found} ({found/len(CITIES)*100:.1f}%)")
    if estimated > 0:
        print(f"Price/SqFt estimated: {estimated} (using regional averages)")
    print(f"\n✓ Output saved to: {output_path}")
    print("=" * 70)

if __name__ == '__main__':
    main()
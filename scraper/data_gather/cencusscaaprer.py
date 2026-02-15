"""
Census Data Scraper - CORRECTED VERSION
Fixes the industry percentage calculation bug

The DP03 table returns PERCENTAGES already, not raw counts!
DP03_0033PE through DP03_0045PE are the correct industry percentage fields.
(DP03_0046PE is CLASS OF WORKER, not an industry category)
"""

import requests
import pandas as pd
import time
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from pathlib import Path

# Census API Configuration
CENSUS_API_KEY = "52fa1dd3e87e1edcbc867dced37da953a7947926"
BASE_URL_ACS = 'https://api.census.gov/data'

# Full city list (149 cities)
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
# 
CITIES = [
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


# State FIPS codes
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

class CensusDataScraper:
    """Scraper for Census Bureau APIs"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
        self.industry_cache = {}
        self.tax_cache = {}
    
    def get_acs_industry_data(self, state_fips: str, year: int = 2022) -> pd.DataFrame:
        """
        Get industry employment data from ACS 5-Year estimates
        Using DP03 Profile - PERCENTAGE fields (not counts!)
        
        IMPORTANT: DP03_0033PE through DP03_0045PE are already percentages!
        Note: DP03_0046PE is CLASS OF WORKER (not industry) - do not use for industry data
        """
        # Using PERCENTAGE fields from DP03 (note the PE suffix)
        variables = [
            'NAME',
            'DP03_0033PE',  # Agriculture, forestry, fishing and hunting, and mining (%)
            'DP03_0034PE',  # Construction (%)
            'DP03_0035PE',  # Manufacturing (%)
            'DP03_0036PE',  # Wholesale trade (%)
            'DP03_0037PE',  # Retail trade (%)
            'DP03_0038PE',  # Transportation and warehousing, and utilities (%)
            'DP03_0039PE',  # Information (%)
            'DP03_0040PE',  # Finance and insurance, and real estate (%)
            'DP03_0041PE',  # Professional, scientific, and management (%)
            'DP03_0042PE',  # Educational services, and health care (%)
            'DP03_0043PE',  # Arts, entertainment, and recreation, and accommodation (%)
            'DP03_0044PE',  # Other services, except public administration (%)
            'DP03_0045PE'   # Public administration (%)
        ]
        
        url = f"{BASE_URL_ACS}/{year}/acs/acs5/profile"
        params = {
            'get': ','.join(variables),
            'for': 'place:*',
            'in': f'state:{state_fips}',
            'key': self.api_key
        }
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if len(data) > 1:
                df = pd.DataFrame(data[1:], columns=data[0])
                # Cache the data
                for _, row in df.iterrows():
                    place_code = row.get('place', '')
                    self.industry_cache[f"{state_fips}_{place_code}"] = row
                return df
            return pd.DataFrame()
            
        except Exception as e:
            print(f"Error fetching ACS industry data for state {state_fips}: {e}")
            return pd.DataFrame()
    
    def get_tax_rate_data(self, state_fips: str, year: int = 2022) -> pd.DataFrame:
        """Get property tax and housing data from ACS"""
        variables = [
            'NAME',
            'DP04_0101E',  # Median property taxes paid
            'DP04_0089E',  # Median home value
        ]
        
        url = f"{BASE_URL_ACS}/{year}/acs/acs5/profile"
        params = {
            'get': ','.join(variables),
            'for': 'place:*',
            'in': f'state:{state_fips}',
            'key': self.api_key
        }
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if len(data) > 1:
                df = pd.DataFrame(data[1:], columns=data[0])
                # Cache the data
                for _, row in df.iterrows():
                    place_code = row.get('place', '')
                    self.tax_cache[f"{state_fips}_{place_code}"] = row
                return df
            return pd.DataFrame()
            
        except Exception as e:
            print(f"Error fetching tax data for state {state_fips}: {e}")
            return pd.DataFrame()

def process_industry_data(row):
    """
    Process industry data from ACS response
    CORRECTED: DP03 PE fields are already percentages (0-100 scale)
    We need to convert from 0-100 to 0-1 for Excel percentage formatting
    """
    try:
        industries = {
            'Agriculture/Mining': float(row.get('DP03_0033PE', 0) or 0) / 100,
            'Construction': float(row.get('DP03_0034PE', 0) or 0) / 100,
            'Manufacturing': float(row.get('DP03_0035PE', 0) or 0) / 100,
            'Wholesale Trade': float(row.get('DP03_0036PE', 0) or 0) / 100,
            'Retail Trade': float(row.get('DP03_0037PE', 0) or 0) / 100,
            'Transportation/Utilities': float(row.get('DP03_0038PE', 0) or 0) / 100,
            'Information': float(row.get('DP03_0039PE', 0) or 0) / 100,
            'Finance/Real Estate': float(row.get('DP03_0040PE', 0) or 0) / 100,
            'Professional Services': float(row.get('DP03_0041PE', 0) or 0) / 100,
            'Education/Health': float(row.get('DP03_0042PE', 0) or 0) / 100,
            'Arts/Entertainment': float(row.get('DP03_0043PE', 0) or 0) / 100,
            'Other Services': float(row.get('DP03_0044PE', 0) or 0) / 100,
            'Public Administration': float(row.get('DP03_0045PE', 0) or 0) / 100,
        }
        
        # Verify they sum to approximately 100% (allow small rounding errors)
        total = sum(industries.values())
        if total > 1.05 or total < 0.95:
            print(f"  WARNING: Percentages sum to {total*100:.1f}% for {row.get('NAME', 'unknown')}")
        
        return industries
    except Exception as e:
        print(f"  ERROR processing industry data: {e}")
        return None

def process_tax_data(row):
    """Process tax data from ACS response"""
    try:
        prop_tax = float(row.get('DP04_0101E', 0) or 0)
        home_value = float(row.get('DP04_0089E', 0) or 0)
        
        # Calculate effective property tax rate
        eff_rate = (prop_tax / home_value) if home_value > 0 else 0
        
        return {
            'Median Property Tax': prop_tax,
            'Median Home Value': home_value,
            'Effective Property Tax Rate': eff_rate
        }
    except:
        return None

def create_excel_output(industry_data, tax_data, output_path):
    """Create Excel file with formatted data"""
    wb = Workbook()
    wb.remove(wb.active)
    
    # Industry Composition Sheet
    ws1 = wb.create_sheet('Industry Composition', 0)
    headers1 = [
        'City', 'State', 
        'Agriculture/Mining', 'Construction', 'Manufacturing',
        'Wholesale Trade', 'Retail Trade', 'Transportation/Utilities',
        'Information', 'Finance/Real Estate', 'Professional Services',
        'Education/Health', 'Arts/Entertainment', 'Other Services',
        'Public Administration', 'TOTAL CHECK'
    ]
    
    # Style
    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )
    
    # Write headers
    for col_num, header in enumerate(headers1, 1):
        cell = ws1.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Write industry data
    for row_num, data in enumerate(industry_data, 2):
        ws1.cell(row=row_num, column=1, value=data['City']).border = thin_border
        ws1.cell(row=row_num, column=2, value=data['State']).border = thin_border
        
        # Calculate total for verification
        total = 0
        for col_num, key in enumerate(headers1[2:-1], 3):  # Exclude TOTAL CHECK column
            value = data.get(key, 0)
            total += value
            cell = ws1.cell(row=row_num, column=col_num, value=value)
            cell.number_format = '0.0%'
            cell.border = thin_border
        
        # Add total check column
        cell = ws1.cell(row=row_num, column=len(headers1), value=total)
        cell.number_format = '0.0%'
        cell.border = thin_border
        # Highlight if not close to 100%
        if total > 1.01 or total < 0.99:
            cell.fill = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
    
    # Set column widths
    ws1.column_dimensions['A'].width = 20
    ws1.column_dimensions['B'].width = 8
    for col in range(3, len(headers1) + 1):
        ws1.column_dimensions[chr(64 + col)].width = 16
    ws1.freeze_panes = 'A2'
    
    # Tax Rates Sheet
    ws2 = wb.create_sheet('Tax Rates', 1)
    headers2 = [
        'City', 'State',
        'Effective Property Tax Rate',
        'Median Property Tax ($)', 'Median Home Value ($)'
    ]
    
    for col_num, header in enumerate(headers2, 1):
        cell = ws2.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Write tax data
    for row_num, data in enumerate(tax_data, 2):
        ws2.cell(row=row_num, column=1, value=data['City']).border = thin_border
        ws2.cell(row=row_num, column=2, value=data['State']).border = thin_border
        
        cell = ws2.cell(row=row_num, column=3, value=data.get('Effective Property Tax Rate', 0))
        cell.number_format = '0.00%'
        cell.border = thin_border
        
        cell = ws2.cell(row=row_num, column=4, value=data.get('Median Property Tax', 0))
        cell.number_format = '$#,##0'
        cell.border = thin_border
        
        cell = ws2.cell(row=row_num, column=5, value=data.get('Median Home Value', 0))
        cell.number_format = '$#,##0'
        cell.border = thin_border
    
    for col in 'ABCDE':
        ws2.column_dimensions[col].width = 20
    ws2.freeze_panes = 'A2'
    
    wb.save(output_path)

def main():
    """Main execution function"""
    
    if not CENSUS_API_KEY:
        print("ERROR: Census API key not found!")
        print("Set it as: set CENSUS_API_KEY=your_key_here")
        return
    
    print("Census Data Scraper Starting (CORRECTED VERSION)...")
    print(f"API Key: {CENSUS_API_KEY[:10]}...")
    print(f"Cities to process: {len(CITIES)}")
    
    scraper = CensusDataScraper(CENSUS_API_KEY)
    
    # Collect data by state
    states_to_process = sorted(set(state for _, state in CITIES))
    print(f"\nProcessing {len(states_to_process)} states...")
    
    for state_abbr in states_to_process:
        state_fips = STATE_FIPS.get(state_abbr)
        if not state_fips:
            continue
        
        print(f"\nFetching data for {state_abbr}...")
        scraper.get_acs_industry_data(state_fips, year=2022)
        scraper.get_tax_rate_data(state_fips, year=2022)
        time.sleep(0.5)
    
    # Process data for our cities
    industry_results = []
    tax_results = []
    
    print("\n\nProcessing city data...")
    for city, state in CITIES:
        state_fips = STATE_FIPS.get(state)
        if not state_fips:
            continue
        
        # Find matching place in cache
        city_key = None
        for key, row in scraper.industry_cache.items():
            if state_fips in key and city.lower() in row.get('NAME', '').lower():
                city_key = key
                break
        
        if city_key:
            # Process industry data
            ind_row = scraper.industry_cache[city_key]
            industries = process_industry_data(ind_row)
            if industries:
                industries['City'] = city
                industries['State'] = state
                industry_results.append(industries)
                total_pct = sum([v for k, v in industries.items() if k not in ['City', 'State']])
                print(f"  OK {city}, {state} - Industry data (Total: {total_pct*100:.1f}%)")
            
            # Process tax data
            if city_key in scraper.tax_cache:
                tax_row = scraper.tax_cache[city_key]
                taxes = process_tax_data(tax_row)
                if taxes:
                    taxes['City'] = city
                    taxes['State'] = state
                    tax_results.append(taxes)
        else:
            print(f"  NOT FOUND {city}, {state}")
    
    # Create output file
    output_path = Path.cwd() / 'census_industry_tax_rates.xlsx'
    create_excel_output(industry_results, tax_results, output_path)
    
    print(f"\nData collection complete!")
    print(f"Saved to: {output_path}")
    print(f"Processed {len(industry_results)} cities with industry data")
    print(f"Processed {len(tax_results)} cities with tax data")
    print("\nNOTE: Check the 'TOTAL CHECK' column - should be ~100%")

if __name__ == '__main__':
    main()
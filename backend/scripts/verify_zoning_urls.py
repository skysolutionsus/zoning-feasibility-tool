#!/usr/bin/env python3
"""
Zoning URL Verification & Gap Analysis Script  (v2)
====================================================
Checks city_zoning_urls.json for:
  1. Missing cities (25k+ population) — comprehensive reference list
  2. URL quality tiers (zoning-specific vs generic landing pages)
  3. HTTP reachability (--check-urls)
  4. Content sniffing for zoning relevance (--deep-check)
  5. Metadata consistency

Usage:
  pip install requests
  python verify_zoning_urls.py city_zoning_urls.json
  python verify_zoning_urls.py city_zoning_urls.json --check-urls
  python verify_zoning_urls.py city_zoning_urls.json --check-urls --deep-check
  python verify_zoning_urls.py city_zoning_urls.json --fix-metadata
  python verify_zoning_urls.py city_zoning_urls.json --output results.json

Flags:
  --check-urls     HTTP HEAD every URL to find 404s/timeouts (~20-30 min)
  --deep-check     HTTP GET + scan page text for zoning keywords (slower)
  --timeout N      HTTP timeout in seconds (default: 15)
  --concurrency N  Parallel HTTP workers (default: 10, requires --check-urls)
  --fix-metadata   Rewrite the file with corrected _meta.total_cities
  --output FILE    Write detailed results to JSON
  --quiet          Only print summary counts, not per-city details
"""

import json
import sys
import re
import argparse
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

# ═══════════════════════════════════════════════════════════════════════════════
# REFERENCE DATA — cities 25k+ by state  (2024 Census estimates)
# Update periodically from Census Vintage data.
# ═══════════════════════════════════════════════════════════════════════════════

KNOWN_25K_CITIES = {
    "AR": [
        "Little Rock", "Fayetteville", "Fort Smith", "Springdale", "Jonesboro",
        "Rogers", "Conway", "Bentonville", "North Little Rock", "Pine Bluff",
        "Benton", "Sherwood", "Cabot", "Texarkana", "Russellville",
        "Bella Vista", "Paragould", "Van Buren", "Jacksonville", "Siloam Springs",
    ],
    "LA": [
        "New Orleans", "Baton Rouge", "Shreveport", "Lafayette", "Lake Charles",
        "Kenner", "Bossier City", "Monroe", "Alexandria", "Houma",
        "New Iberia", "Slidell", "Central", "Ruston", "Sulphur",
        "Hammond", "Natchitoches", "Pineville", "Zachary", "Youngsville",
    ],
    "OK": [
        "Oklahoma City", "Tulsa", "Norman", "Broken Arrow", "Edmond",
        "Lawton", "Moore", "Midwest City", "Stillwater", "Enid",
        "Muskogee", "Bartlesville", "Owasso", "Shawnee", "Yukon",
        "Ardmore", "Ponca City", "Duncan", "Del City", "Bixby",
        "Sapulpa", "Bethany", "Mustang", "Sand Springs", "Altus",
        "Claremore", "El Reno", "McAlester", "Ada", "Jenks",
    ],
    "DC": ["Washington"],
    "CA": [
        "Los Angeles", "San Diego", "San Jose", "San Francisco", "Fresno",
        "Sacramento", "Long Beach", "Oakland", "Bakersfield", "Anaheim",
        "Santa Ana", "Riverside", "Stockton", "Irvine", "Chula Vista",
        "Fremont", "San Bernardino", "Modesto", "Fontana", "Moreno Valley",
        "Santa Clarita", "Glendale", "Huntington Beach", "Garden Grove",
        "Oceanside", "Rancho Cucamonga", "Ontario", "Santa Rosa", "Elk Grove",
        "Corona", "Lancaster", "Palmdale", "Salinas", "Pomona", "Hayward",
        "Escondido", "Sunnyvale", "Torrance", "Pasadena", "Orange",
        "Fullerton", "Thousand Oaks", "Roseville", "Concord", "Simi Valley",
        "Santa Clara", "Victorville", "Vallejo", "Berkeley", "El Monte",
        "Downey", "Costa Mesa", "Inglewood", "Carlsbad", "Fairfield",
        "West Covina", "Murrieta", "Richmond", "Norwalk", "Antioch",
        "Temecula", "Burbank", "Daly City", "El Cajon", "San Mateo",
        "Clovis", "Compton", "Vista", "South Gate", "Vacaville",
        "Carson", "Santa Maria", "Westminster", "Santa Monica", "Chico",
        "Newport Beach", "San Leandro", "San Marcos", "Citrus Heights",
        "Tracy", "Livermore", "Buena Park", "Menifee", "Hemet",
        "Lakewood", "Merced", "Chino", "Indio", "Redwood City",
        "Lake Forest", "Napa", "Tustin", "Mountain View", "Chino Hills",
        "Alameda", "Upland", "San Ramon", "Folsom", "Pleasanton",
    ],
    "TX": [
        "Houston", "San Antonio", "Dallas", "Austin", "Fort Worth",
        "El Paso", "Arlington", "Corpus Christi", "Plano", "Lubbock",
        "Laredo", "Irving", "Garland", "Frisco", "McKinney",
        "Amarillo", "Grand Prairie", "Brownsville", "Killeen", "Pasadena",
        "McAllen", "Mesquite", "Midland", "Denton", "Waco",
        "Carrollton", "Round Rock", "Abilene", "Pearland", "Richardson",
        "Odessa", "Sugar Land", "Beaumont", "College Station", "Leander",
        "League City", "Allen", "Tyler", "Edinburg", "San Angelo",
        "Wichita Falls", "New Braunfels", "Conroe", "Bryan", "Temple",
        "Flower Mound", "Pharr", "Missouri City", "Georgetown", "Baytown",
        "North Richland Hills", "Mansfield", "Cedar Park", "Pflugerville",
        "Victoria", "Rowlett", "Wylie", "San Marcos", "Longview",
    ],
    "NY": [
        "New York City", "Buffalo", "Rochester", "Yonkers", "Syracuse",
        "Albany", "New Rochelle", "Mount Vernon", "Schenectady", "Utica",
        "White Plains", "Niagara Falls", "Troy", "Binghamton",
    ],
    "IL": [
        "Chicago", "Aurora", "Naperville", "Joliet", "Rockford",
        "Springfield", "Elgin", "Peoria", "Champaign", "Waukegan",
        "Cicero", "Bloomington", "Arlington Heights", "Evanston",
        "Schaumburg", "Decatur", "Bolingbrook", "Palatine", "Skokie",
        "Des Plaines", "Orland Park", "Tinley Park", "Oak Lawn",
        "Berwyn", "Mount Prospect", "Normal", "Wheaton", "Hoffman Estates",
        "Oak Park", "Downers Grove", "Elmhurst", "Glenview", "DeKalb",
    ],
    "AZ": [
        "Phoenix", "Tucson", "Mesa", "Chandler", "Scottsdale",
        "Gilbert", "Glendale", "Tempe", "Peoria", "Surprise",
        "Yuma", "Avondale", "Goodyear", "Flagstaff", "Buckeye",
        "Casa Grande", "Lake Havasu City", "Maricopa", "Oro Valley",
        "Prescott", "Prescott Valley", "Bullhead City", "Queen Creek",
        "Florence", "San Luis",
    ],
    "FL": [
        "Jacksonville", "Miami", "Tampa", "Orlando", "St. Petersburg",
        "Hialeah", "Tallahassee", "Fort Lauderdale", "Port St. Lucie",
        "Cape Coral", "Pembroke Pines", "Hollywood", "Miramar",
        "Gainesville", "Coral Springs", "Palm Bay", "Clearwater",
        "Lakeland", "Pompano Beach", "West Palm Beach", "Davie",
        "Miami Gardens", "Sunrise", "Boca Raton", "Deltona",
        "Plantation", "Palm Coast", "Deerfield Beach", "Largo",
        "Melbourne", "Kissimmee", "Homestead", "Boynton Beach",
        "Lauderhill", "Doral", "Tamarac", "Weston", "North Miami",
        "Jupiter", "Coconut Creek", "Sarasota", "Ocala", "Margate",
    ],
    "PA": [
        "Philadelphia", "Pittsburgh", "Allentown", "Reading", "Erie",
        "Scranton", "Bethlehem", "Lancaster", "Harrisburg", "York",
    ],
    "CO": [
        "Denver", "Colorado Springs", "Aurora", "Fort Collins", "Lakewood",
        "Thornton", "Arvada", "Westminster", "Pueblo", "Centennial",
        "Boulder", "Greeley", "Longmont", "Loveland", "Broomfield",
        "Castle Rock", "Commerce City", "Parker",
    ],
    "OH": [
        "Columbus", "Cleveland", "Cincinnati", "Toledo", "Akron",
        "Dayton", "Canton", "Youngstown", "Lorain", "Hamilton",
        "Springfield", "Kettering", "Elyria", "Lakewood", "Cuyahoga Falls",
        "Parma", "Euclid", "Dublin", "Findlay", "Mentor",
        "Mansfield", "Newark", "Strongsville", "Lima", "Huber Heights",
        "Beavercreek", "Fairfield", "Westlake", "Warren", "Lancaster",
    ],
    "GA": [
        "Atlanta", "Columbus", "Augusta", "Savannah", "Athens",
        "Sandy Springs", "South Fulton", "Roswell", "Johns Creek",
        "Warner Robins", "Albany", "Alpharetta", "Marietta",
        "Valdosta", "Smyrna", "Brookhaven", "Dunwoody", "Macon",
    ],
    "NC": [
        "Charlotte", "Raleigh", "Greensboro", "Durham", "Winston-Salem",
        "Fayetteville", "Cary", "Wilmington", "High Point", "Concord",
        "Asheville", "Gastonia", "Jacksonville", "Chapel Hill",
        "Huntersville", "Apex", "Wake Forest", "Mooresville",
        "Holly Springs", "Burlington", "Kannapolis", "Hickory",
    ],
    "MI": [
        "Detroit", "Grand Rapids", "Warren", "Sterling Heights", "Ann Arbor",
        "Lansing", "Dearborn", "Livonia", "Troy", "Farmington Hills",
        "Kalamazoo", "Canton", "Flint", "Wyoming", "Westland",
        "Southfield", "Rochester Hills", "Taylor", "Pontiac",
    ],
    "MN": [
        "Minneapolis", "Saint Paul", "Rochester", "Bloomington", "Brooklyn Park",
        "Duluth", "Plymouth", "Woodbury", "Lakeville", "Maple Grove",
        "Eagan", "St. Cloud", "Blaine", "Burnsville", "Eden Prairie",
        "Coon Rapids", "Apple Valley", "Minnetonka", "Edina",
        "St. Louis Park", "Mankato", "Shakopee",
    ],
    "MO": [
        "Kansas City", "Saint Louis", "Springfield", "Columbia",
        "Independence", "Lee's Summit", "O'Fallon", "St. Joseph",
        "St. Charles", "St. Peters", "Blue Springs", "Florissant",
        "Joplin", "Chesterfield", "Jefferson City", "Cape Girardeau",
    ],
    "TN": [
        "Nashville", "Memphis", "Knoxville", "Chattanooga", "Clarksville",
        "Murfreesboro", "Franklin", "Jackson", "Johnson City",
        "Bartlett", "Hendersonville", "Kingsport", "Collierville",
        "Smyrna", "Cleveland", "Brentwood", "Germantown",
    ],
    "IN": [
        "Indianapolis", "Fort Wayne", "Evansville", "South Bend", "Carmel",
        "Fishers", "Bloomington", "Hammond", "Gary", "Lafayette",
        "Muncie", "Terre Haute", "Noblesville", "Columbus", "Greenwood",
        "Kokomo", "Anderson", "Elkhart", "Mishawaka", "Lawrence",
    ],
    "WI": [
        "Milwaukee", "Madison", "Green Bay", "Kenosha", "Racine",
        "Appleton", "Waukesha", "Oshkosh", "Eau Claire", "Janesville",
        "West Allis", "La Crosse", "Sheboygan", "Wauwatosa",
        "Fond du Lac", "New Berlin", "Brookfield", "Wausau",
    ],
    "WA": [
        "Seattle", "Spokane", "Tacoma", "Vancouver", "Bellevue",
        "Kent", "Everett", "Renton", "Federal Way", "Spokane Valley",
        "Kirkland", "Bellingham", "Auburn", "Kennewick", "Redmond",
        "Marysville", "Pasco", "Lakewood", "Sammamish", "Olympia",
    ],
    "OR": [
        "Portland", "Salem", "Eugene", "Gresham", "Hillsboro",
        "Beaverton", "Bend", "Medford", "Springfield", "Corvallis",
        "Albany", "Tigard", "Lake Oswego", "Keizer", "Grants Pass",
    ],
    "NJ": [
        "Newark", "Jersey City", "Paterson", "Elizabeth", "Lakewood",
        "Edison", "Woodbridge", "Toms River", "Hamilton", "Trenton",
        "Clifton", "Camden", "Brick", "Cherry Hill", "Passaic",
        "Middletown", "Union City", "Old Bridge",
    ],
    "MA": [
        "Boston", "Worcester", "Springfield", "Cambridge", "Lowell",
        "Brockton", "New Bedford", "Quincy", "Lynn", "Fall River",
        "Newton", "Lawrence", "Somerville", "Framingham", "Haverhill",
        "Waltham", "Malden", "Brookline", "Plymouth", "Medford",
        "Taunton", "Chicopee", "Weymouth", "Revere", "Peabody",
        "Methuen", "Attleboro", "Everett",
    ],
    "MD": ["Baltimore", "Frederick", "Rockville", "Bowie"],
    "AL": [
        "Huntsville", "Birmingham", "Montgomery", "Mobile", "Tuscaloosa",
        "Hoover", "Auburn", "Decatur", "Madison", "Dothan",
        "Florence", "Vestavia Hills", "Prattville", "Phenix City",
        "Opelika", "Northport", "Enterprise", "Daphne", "Pelham",
        "Alabaster", "Albertville", "Homewood", "Bessemer", "Athens",
        "Mountain Brook", "Trussville", "Gadsden", "Oxford", "Anniston",
        "Tillmans Corner",
    ],
    "SC": [
        "Charleston", "Columbia", "North Charleston", "Mount Pleasant",
        "Rock Hill", "Greenville", "Summerville", "Goose Creek",
        "Sumter", "Hilton Head Island", "Spartanburg", "Florence",
        "Myrtle Beach", "Anderson", "Greer", "Aiken",
        "Beaufort", "Bluffton", "Conway", "North Augusta",
    ],
    "KY": [
        "Louisville", "Lexington", "Bowling Green", "Owensboro",
        "Covington", "Georgetown", "Richmond", "Florence",
        "Hopkinsville", "Nicholasville", "Elizabethtown", "Henderson",
        "Frankfort", "Jeffersontown", "Paducah", "Independence",
        "Radcliff", "Ashland", "Madisonville", "Murray",
    ],
    "MS": [
        "Jackson", "Gulfport", "Southaven", "Hattiesburg", "Biloxi",
        "Meridian", "Tupelo", "Olive Branch", "Greenville", "Horn Lake",
        "Pearl", "Madison", "Clinton", "Starkville", "Brandon",
        "Ridgeland", "Columbus", "Vicksburg", "Pascagoula", "Ocean Springs",
        "Oxford", "Hernando", "Gautier",
    ],
    "IA": [
        "Des Moines", "Cedar Rapids", "Davenport", "Sioux City",
        "Iowa City", "Waterloo", "Ames", "West Des Moines",
        "Council Bluffs", "Ankeny", "Dubuque", "Urbandale",
        "Cedar Falls", "Marion", "Bettendorf", "Mason City",
        "Marshalltown", "Burlington", "Waukee", "Coralville",
        "Johnston", "Clive", "North Liberty", "Fort Dodge", "Clinton",
    ],
    "KS": [
        "Wichita", "Overland Park", "Kansas City", "Olathe", "Topeka",
        "Lawrence", "Shawnee", "Manhattan", "Lenexa", "Salina",
        "Hutchinson", "Leavenworth", "Leawood", "Derby", "Garden City",
        "Dodge City",
    ],
    "NV": [
        "Las Vegas", "Henderson", "Reno", "North Las Vegas", "Sparks",
        "Carson City",
    ],
    "NM": [
        "Albuquerque", "Las Cruces", "Rio Rancho", "Santa Fe",
        "Roswell", "Farmington", "Hobbs", "Clovis", "Alamogordo",
        "Las Vegas",
    ],
    "NE": [
        "Omaha", "Lincoln", "Bellevue", "Grand Island", "Kearney",
        "Fremont", "Hastings", "Papillion", "La Vista", "Norfolk",
        "Columbus",
    ],
    "UT": [
        "Salt Lake City", "West Valley City", "West Jordan", "Provo",
        "Orem", "Sandy", "Ogden", "St. George", "Layton",
        "South Jordan", "Lehi", "Millcreek", "Taylorsville",
        "Logan", "Murray", "Draper", "Bountiful", "Riverton",
        "Spanish Fork", "Eagle Mountain", "Roy",
    ],
    "ID": [
        "Boise", "Meridian", "Nampa", "Idaho Falls", "Caldwell",
        "Pocatello", "Coeur d'Alene", "Twin Falls", "Post Falls",
        "Lewiston", "Eagle",
    ],
    "HI": ["Honolulu", "East Honolulu", "Pearl City", "Hilo", "Kailua"],
    "NH": [
        "Manchester", "Nashua", "Concord", "Derry", "Dover",
        "Rochester", "Salem", "Merrimack", "Hudson", "Londonderry",
        "Keene", "Bedford",
    ],
    "ME": [
        "Portland", "Lewiston", "Bangor", "South Portland",
        "Auburn", "Biddeford", "Sanford", "Saco", "Scarborough",
        "Westbrook",
    ],
    "RI": [
        "Providence", "Cranston", "Warwick", "Pawtucket", "East Providence",
        "Woonsocket", "Coventry", "Cumberland",
    ],
    "CT": [
        "Bridgeport", "New Haven", "Stamford", "Hartford", "Waterbury",
        "Norwalk", "Danbury", "New Britain", "Bristol", "Meriden",
        "West Haven", "Milford", "Middletown", "Shelton", "Norwich",
        "Torrington", "Trumbull", "Hamden", "Glastonbury", "Enfield",
        "Vernon", "Stratford", "Naugatuck", "Mansfield", "Windham",
        "Newington", "Cheshire", "Wallingford", "Southington",
        "East Hartford", "West Hartford",
    ],
    "VT": ["Burlington", "South Burlington", "Rutland", "Essex", "Colchester"],
    "DE": ["Wilmington", "Dover", "Newark"],
    "WV": ["Charleston", "Huntington", "Morgantown", "Parkersburg", "Wheeling"],
    "MT": ["Billings", "Missoula", "Great Falls", "Bozeman", "Butte", "Helena"],
    "WY": ["Cheyenne", "Casper", "Laramie", "Gillette", "Rock Springs", "Sheridan"],
    "ND": [
        "Fargo", "Bismarck", "Grand Forks", "Minot", "West Fargo",
        "Williston", "Dickinson", "Mandan",
    ],
    "SD": ["Sioux Falls", "Rapid City", "Aberdeen"],
    "AK": ["Anchorage", "Juneau", "Fairbanks North Star Borough", "Wasilla"],
    "VA": [
        "Virginia Beach", "Norfolk", "Chesapeake", "Richmond", "Newport News",
        "Alexandria", "Hampton", "Roanoke", "Portsmouth", "Suffolk",
        "Lynchburg", "Harrisonburg", "Charlottesville", "Blacksburg",
        "Manassas", "Leesburg", "Fredericksburg",
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
# URL QUALITY ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

def analyze_url_quality(cities):
    """Categorize URLs into quality tiers."""
    issues = {
        "state_level_municode": [],
        "city_level_no_codes": [],
        "amlegal_overview": [],
        "codepub_root": [],
        "null_zone_hint": [],
        "duplicate_urls": defaultdict(list),
        "has_note_field": [],
    }

    url_map = defaultdict(list)
    for city, info in cities.items():
        url = info.get("url", "")
        url_map[url].append(city)

        if re.match(r'^https://library\.municode\.com/[a-z]{2}$', url):
            issues["state_level_municode"].append((city, url))
        elif 'municode.com' in url and '/codes/' not in url and '/codes' not in url.split('/')[-1]:
            issues["city_level_no_codes"].append((city, url))
        elif 'amlegal' in url and '/overview' in url:
            issues["amlegal_overview"].append((city, url))
        elif 'codepublishing.com' in url:
            parts = url.rstrip('/').split('/')
            if len(parts) <= 6:
                issues["codepub_root"].append((city, url))

        if info.get("zone_hint") is None:
            issues["null_zone_hint"].append(city)
        if "note" in info:
            issues["has_note_field"].append((city, info["note"]))

    for url, city_list in url_map.items():
        if len(city_list) > 1:
            issues["duplicate_urls"][url] = city_list

    return issues


def check_missing_states(cities):
    ALL_STATES = {
        'AL','AK','AZ','AR','CA','CO','CT','DC','DE','FL','GA','HI','ID','IL',
        'IN','IA','KS','KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE',
        'NV','NH','NJ','NM','NY','NC','ND','OH','OK','OR','PA','RI','SC','SD',
        'TN','TX','UT','VT','VA','WA','WV','WI','WY'
    }
    present = set()
    for city in cities:
        parts = city.rsplit(', ', 1)
        if len(parts) == 2:
            present.add(parts[1])
    return sorted(ALL_STATES - present)


def check_missing_cities(cities):
    missing = {}
    for state, city_names in KNOWN_25K_CITIES.items():
        state_missing = []
        for name in city_names:
            key = f"{name}, {state}"
            if key not in cities:
                state_missing.append(name)
        if state_missing:
            missing[state] = state_missing
    return missing


# ═══════════════════════════════════════════════════════════════════════════════
# HTTP VERIFICATION
# ═══════════════════════════════════════════════════════════════════════════════

ZONING_KEYWORDS = [
    "zoning", "zone district", "land use", "residential district",
    "commercial district", "setback", "permitted use", "conditional use",
    "overlay district", "building height", "lot size", "density",
    "development code", "unified development", "planning code",
]


def check_single_url(city, url, timeout, deep):
    import requests
    result = {"city": city, "url": url, "status": None, "error": None, "zoning_relevant": None}
    try:
        if deep:
            resp = requests.get(url, timeout=timeout, allow_redirects=True,
                                headers={"User-Agent": "ZoningURLVerifier/2.0"})
        else:
            resp = requests.head(url, timeout=timeout, allow_redirects=True,
                                 headers={"User-Agent": "ZoningURLVerifier/2.0"})
            if resp.status_code == 405:
                resp = requests.get(url, timeout=timeout, allow_redirects=True,
                                    headers={"User-Agent": "ZoningURLVerifier/2.0"})
        result["status"] = resp.status_code
        result["final_url"] = resp.url
        if deep and resp.status_code == 200:
            text = resp.text.lower()[:50000]
            hits = [kw for kw in ZONING_KEYWORDS if kw in text]
            result["zoning_relevant"] = len(hits) > 0
            result["zoning_keyword_hits"] = len(hits)
    except requests.exceptions.Timeout:
        result["error"] = "timeout"
    except requests.exceptions.ConnectionError as e:
        result["error"] = f"connection_error: {str(e)[:100]}"
    except requests.exceptions.RequestException as e:
        result["error"] = f"request_error: {str(e)[:100]}"
    return result


def check_urls_http(cities, timeout=15, deep=False, concurrency=10):
    try:
        import requests
    except ImportError:
        print("ERROR: Install requests first:  pip install requests")
        sys.exit(1)

    results = {"ok": [], "client_error": [], "server_error": [], "timeout": [],
               "connection_error": [], "not_zoning": []}
    total = len(cities)
    done = 0
    start = time.time()

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {}
        for city, info in cities.items():
            f = executor.submit(check_single_url, city, info["url"], timeout, deep)
            futures[f] = city

        for future in as_completed(futures):
            done += 1
            r = future.result()
            if done % 100 == 0:
                elapsed = time.time() - start
                rate = done / elapsed
                eta = (total - done) / rate if rate > 0 else 0
                print(f"  [{done}/{total}] {rate:.0f} urls/sec, ~{eta:.0f}s remaining...")

            if r["error"]:
                if "timeout" in r["error"]:
                    results["timeout"].append(r)
                else:
                    results["connection_error"].append(r)
            elif r["status"] and 200 <= r["status"] < 300:
                results["ok"].append(r)
                if deep and r.get("zoning_relevant") is False:
                    results["not_zoning"].append(r)
            elif r["status"] and 400 <= r["status"] < 500:
                results["client_error"].append(r)
            elif r["status"] and r["status"] >= 500:
                results["server_error"].append(r)
            else:
                results["client_error"].append(r)

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Verify city zoning URL dataset (v2)")
    parser.add_argument("input_file", help="Path to city_zoning_urls.json")
    parser.add_argument("--check-urls", action="store_true", help="HTTP-check all URLs")
    parser.add_argument("--deep-check", action="store_true", help="GET + scan for zoning keywords")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout seconds")
    parser.add_argument("--concurrency", type=int, default=10, help="Parallel HTTP workers")
    parser.add_argument("--fix-metadata", action="store_true", help="Rewrite file with corrected _meta")
    parser.add_argument("--output", help="Write detailed results to JSON file")
    parser.add_argument("--quiet", action="store_true", help="Summary only")
    args = parser.parse_args()

    with open(args.input_file) as f:
        data = json.load(f)
    cities = data["cities"]

    print(f"\n{'='*65}")
    print(f"  ZONING URL DATASET ANALYSIS  (v2)")
    print(f"{'='*65}")
    print(f"  Total cities in file:  {len(cities)}")

    meta_count = data.get("_meta", {}).get("total_cities", "?")
    if meta_count != len(cities):
        print(f"  Metadata total_cities: {meta_count}  ** should be {len(cities)}")
    else:
        print(f"  Metadata total_cities: {meta_count}  OK")

    state_counts = Counter()
    for city in cities:
        parts = city.rsplit(', ', 1)
        if len(parts) == 2:
            state_counts[parts[1]] += 1
    print(f"  States/territories:    {len(state_counts)}")

    platforms = Counter(v.get("platform", "unknown") for v in cities.values())
    print(f"  Platforms:             {', '.join(f'{p}({c})' for p, c in platforms.most_common())}")
    print()

    # Missing states
    missing_states = check_missing_states(cities)
    if missing_states:
        print(f"  MISSING STATES ({len(missing_states)}): {', '.join(missing_states)}")
    else:
        print(f"  All 50 states + DC represented")

    # Missing cities
    missing_cities = check_missing_cities(cities)
    total_missing = sum(len(v) for v in missing_cities.values())
    if total_missing:
        print(f"\n  MISSING KNOWN 25k+ CITIES: {total_missing} across {len(missing_cities)} states")
        if not args.quiet:
            for state in sorted(missing_cities):
                names = missing_cities[state]
                print(f"    {state} ({len(names)}): {', '.join(names)}")
    else:
        print(f"  All known 25k+ reference cities present")

    # URL quality
    issues = analyze_url_quality(cities)
    n_broken = len(issues["state_level_municode"])
    n_generic = (len(issues["city_level_no_codes"]) +
                 len(issues["amlegal_overview"]) +
                 len(issues["codepub_root"]))
    n_good = len(cities) - n_broken - n_generic

    print(f"\n{'~'*65}")
    print(f"  URL QUALITY BREAKDOWN")
    print(f"{'~'*65}")
    print(f"  Zoning-specific:       {n_good:>5}  ({100*n_good/len(cities):.1f}%)")
    print(f"  Generic landing page:  {n_generic:>5}  ({100*n_generic/len(cities):.1f}%)")
    print(f"  Broken (state-level):  {n_broken:>5}  ({100*n_broken/len(cities):.1f}%)")
    print(f"  Null zone_hint:        {len(issues['null_zone_hint']):>5}")
    print(f"  Duplicate URL groups:  {len(issues['duplicate_urls']):>5}")

    if not args.quiet:
        if issues["state_level_municode"]:
            print(f"\n  BROKEN - state-level Municode URLs:")
            for city, url in issues["state_level_municode"]:
                print(f"    {city}: {url}")

        if issues["has_note_field"]:
            print(f"\n  NOTES on special entries:")
            for city, note in issues["has_note_field"]:
                print(f"    {city}: {note}")

        if n_generic > 0:
            print(f"\n  GENERIC URLs by type:")
            print(f"    Municode city-level (no /codes/):  {len(issues['city_level_no_codes'])}")
            print(f"    Amlegal /overview pages:            {len(issues['amlegal_overview'])}")
            print(f"    CodePublishing root pages:          {len(issues['codepub_root'])}")

    # HTTP checks
    http_results = None
    if args.check_urls:
        deep = args.deep_check
        mode = "deep (GET + content scan)" if deep else "HEAD check"
        print(f"\n{'~'*65}")
        print(f"  HTTP VERIFICATION - {mode}")
        print(f"  {len(cities)} URLs, concurrency={args.concurrency}, timeout={args.timeout}s")
        print(f"{'~'*65}")

        http_results = check_urls_http(cities, timeout=args.timeout,
                                        deep=deep, concurrency=args.concurrency)

        print(f"\n  OK (2xx):             {len(http_results['ok']):>5}")
        print(f"  Client errors (4xx):  {len(http_results['client_error']):>5}")
        print(f"  Server errors (5xx):  {len(http_results['server_error']):>5}")
        print(f"  Timeouts:             {len(http_results['timeout']):>5}")
        print(f"  Connection errors:    {len(http_results['connection_error']):>5}")
        if deep:
            print(f"  No zoning keywords:   {len(http_results['not_zoning']):>5}")

        if not args.quiet:
            for label, key in [("CLIENT ERRORS (4xx)", "client_error"),
                               ("SERVER ERRORS (5xx)", "server_error"),
                               ("TIMEOUTS", "timeout"),
                               ("CONNECTION ERRORS", "connection_error")]:
                items = http_results[key]
                if items:
                    print(f"\n  {label}:")
                    for r in items[:25]:
                        status = r.get("status", r.get("error", "?"))
                        print(f"    {r['city']}: {status} - {r['url']}")
                    if len(items) > 25:
                        print(f"    ... and {len(items)-25} more")

            if deep and http_results["not_zoning"]:
                print(f"\n  PAGES WITH NO ZONING KEYWORDS:")
                for r in http_results["not_zoning"][:15]:
                    print(f"    {r['city']}: {r['url']}")
                if len(http_results["not_zoning"]) > 15:
                    print(f"    ... and {len(http_results['not_zoning'])-15} more")

    # Fix metadata
    if args.fix_metadata:
        data["_meta"]["total_cities"] = len(cities)
        data["_meta"]["generated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(args.input_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n  Metadata updated in {args.input_file}")

    # JSON output
    if args.output:
        output = {
            "summary": {
                "total_cities": len(cities),
                "states_represented": len(state_counts),
                "missing_states": missing_states,
                "missing_known_cities": total_missing,
                "zoning_specific_urls": n_good,
                "generic_urls": n_generic,
                "broken_urls": n_broken,
                "null_zone_hints": len(issues["null_zone_hint"]),
                "duplicate_url_groups": len(issues["duplicate_urls"]),
            },
            "missing_cities_by_state": missing_cities,
            "broken_state_level_municode": [{"city": c, "url": u} for c, u in issues["state_level_municode"]],
            "generic_municode_no_codes": [{"city": c, "url": u} for c, u in issues["city_level_no_codes"]],
            "generic_amlegal_overview": [{"city": c, "url": u} for c, u in issues["amlegal_overview"]],
            "generic_codepub_root": [{"city": c, "url": u} for c, u in issues["codepub_root"]],
            "null_zone_hints": issues["null_zone_hint"],
            "duplicate_urls": dict(issues["duplicate_urls"]),
            "notes": [{"city": c, "note": n} for c, n in issues["has_note_field"]],
        }
        if http_results:
            output["http_results"] = {
                "ok_count": len(http_results["ok"]),
                "client_errors": [{"city": r["city"], "url": r["url"], "status": r["status"]}
                                  for r in http_results["client_error"]],
                "server_errors": [{"city": r["city"], "url": r["url"], "status": r["status"]}
                                  for r in http_results["server_error"]],
                "timeouts": [{"city": r["city"], "url": r["url"]} for r in http_results["timeout"]],
                "connection_errors": [{"city": r["city"], "url": r["url"], "error": r["error"]}
                                      for r in http_results["connection_error"]],
            }
            if args.deep_check:
                output["http_results"]["no_zoning_keywords"] = [
                    {"city": r["city"], "url": r["url"]} for r in http_results["not_zoning"]
                ]
        with open(args.output, 'w') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        print(f"\n  Detailed results written to {args.output}")

    # Summary
    print(f"\n{'='*65}")
    remaining = []
    if missing_states:
        remaining.append(f"Add {len(missing_states)} missing states")
    if total_missing:
        remaining.append(f"Add {total_missing} missing 25k+ cities")
    if n_broken:
        remaining.append(f"Fix {n_broken} broken state-level URLs")
    if n_generic:
        remaining.append(f"Upgrade {n_generic} generic URLs to zoning-specific")
    if issues["null_zone_hint"]:
        remaining.append(f"Fill {len(issues['null_zone_hint'])} null zone_hints")
    if meta_count != len(cities):
        remaining.append(f"Fix _meta.total_cities (run with --fix-metadata)")

    if remaining:
        print(f"  REMAINING ISSUES ({len(remaining)}):")
        for i, issue in enumerate(remaining, 1):
            print(f"    {i}. {issue}")
    else:
        print(f"  No structural issues found!")

    if not args.check_urls:
        print(f"\n  TIP: Run with --check-urls to HTTP-verify all links")
        print(f"       Add --deep-check to also scan page content for zoning terms")

    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()

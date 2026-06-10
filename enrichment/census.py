"""
U.S. Census ACS API enrichment — pulls city-level demographics and housing data.
Free API key available instantly at: https://api.census.gov/data/key_signup.html
Set CENSUS_API_KEY in your .env file.
"""

import os
import requests

CENSUS_BASE = "https://api.census.gov/data/2022/acs/acs5"

# ACS variable codes
VARIABLES = {
    "B01003_001E": "total_population",
    "B19013_001E": "median_household_income",
    "B25001_001E": "total_housing_units",
    "B25002_003E": "vacant_housing_units",
    "B25064_001E": "median_gross_rent",
}

STATE_FIPS = {
    "AL": "01", "AK": "02", "AZ": "04", "AR": "05", "CA": "06", "CO": "08",
    "CT": "09", "DE": "10", "FL": "12", "GA": "13", "HI": "15", "ID": "16",
    "IL": "17", "IN": "18", "IA": "19", "KS": "20", "KY": "21", "LA": "22",
    "ME": "23", "MD": "24", "MA": "25", "MI": "26", "MN": "27", "MS": "28",
    "MO": "29", "MT": "30", "NE": "31", "NV": "32", "NH": "33", "NJ": "34",
    "NM": "35", "NY": "36", "NC": "37", "ND": "38", "OH": "39", "OK": "40",
    "OR": "41", "PA": "42", "RI": "44", "SC": "45", "SD": "46", "TN": "47",
    "TX": "48", "UT": "49", "VT": "50", "VA": "51", "WA": "53", "WV": "54",
    "WI": "55", "WY": "56", "DC": "11",
}


def get_census_data(city: str, state: str) -> dict:
    api_key = os.getenv("CENSUS_API_KEY")
    if not api_key:
        return {"error": "CENSUS_API_KEY not set. Get a free key at https://api.census.gov/data/key_signup.html"}

    state_fips = STATE_FIPS.get(state.upper())
    if not state_fips:
        return {"error": f"Unknown state abbreviation: {state}"}

    vars_param = ",".join(["NAME"] + list(VARIABLES.keys()))
    params = {
        "get": vars_param,
        "for": "place:*",
        "in": f"state:{state_fips}",
        "key": api_key,
    }

    try:
        resp = requests.get(CENSUS_BASE, params=params, timeout=10)
        resp.raise_for_status()
        rows = resp.json()
    except Exception as e:
        return {"error": str(e)}

    headers = rows[0]
    city_lower = city.lower()

    # Find the best matching place
    best_row = None
    for row in rows[1:]:
        place_name = row[0].lower()
        if city_lower in place_name:
            best_row = row
            break

    if not best_row:
        return {"error": f"City '{city}' not found in Census data for {state}"}

    result = {}
    for i, header in enumerate(headers):
        if header in VARIABLES:
            key = VARIABLES[header]
            raw = best_row[i]
            result[key] = int(raw) if raw and raw not in ("-666666666", "-999999999") else None

    result["census_place_name"] = best_row[0]
    return result

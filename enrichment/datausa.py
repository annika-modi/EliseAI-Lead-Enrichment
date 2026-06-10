"""
Open-Meteo Geocoding API enrichment — resolves city to coordinates and returns
population, timezone, elevation, and postal codes. Completely free, no API key required.

Note: Originally planned to use DataUSA but their API changed structure in 2024.
Open-Meteo geocoding returns equivalent city-level context that is relevant for
market sizing and property location assessment.
"""

import requests

OPENMETEO_GEO = "https://geocoding-api.open-meteo.com/v1/search"


def get_datausa_data(city: str, state: str) -> dict:
    """Resolves city/state to geographic and demographic context via Open-Meteo."""
    try:
        resp = requests.get(
            OPENMETEO_GEO,
            params={"name": city, "count": 10, "language": "en", "format": "json"},
            timeout=10,
        )
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except Exception as e:
        return {"error": f"Open-Meteo geocoding failed: {e}"}

    if not results:
        return {"error": f"Open-Meteo could not resolve '{city}, {state}'"}

    # Filter to US results and find the best city match
    state_names = {
        "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
        "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia",
        "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
        "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
        "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
        "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire",
        "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York", "NC": "North Carolina",
        "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
        "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee",
        "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
        "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming", "DC": "District of Columbia",
    }
    state_full = state_names.get(state.upper(), state)
    city_lower = city.lower()
    best = None
    for r in results:
        if (r.get("country_code") == "US"
                and city_lower in r.get("name", "").lower()
                and r.get("admin1", "").lower() == state_full.lower()):
            best = r
            break
    if not best:
        # Fallback: any US result with city name
        for r in results:
            if r.get("country_code") == "US" and city_lower in r.get("name", "").lower():
                best = r
                break
    if not best:
        best = results[0]

    return {
        "source": "Open-Meteo Geocoding",
        "resolved_name": f"{best.get('name')}, {best.get('admin1')}",
        "latitude": best.get("latitude"),
        "longitude": best.get("longitude"),
        "population": best.get("population"),
        "timezone": best.get("timezone"),
        "elevation_m": best.get("elevation"),
        "county": best.get("admin2"),
    }

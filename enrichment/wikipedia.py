"""Wikipedia API enrichment — pulls company summary and industry classification."""

import requests

WIKI_BASE = "https://en.wikipedia.org/api/rest_v1/page/summary"
WIKI_SEARCH = "https://en.wikipedia.org/w/api.php"


def get_company_info(company: str) -> dict:
    # First search for the company page title
    try:
        search_resp = requests.get(
            WIKI_SEARCH,
            params={
                "action": "query",
                "list": "search",
                "srsearch": company,
                "format": "json",
                "srlimit": 3,
            },
            headers={"User-Agent": "EliseAI-LeadEnrichment/1.0 (contact@eliseai.com)"},
            timeout=10,
        )
        search_resp.raise_for_status()
        search_results = search_resp.json().get("query", {}).get("search", [])
    except Exception as e:
        return {"error": f"Wikipedia search failed: {e}"}

    if not search_results:
        return {"found_on_wikipedia": False, "company_summary": None}

    page_title = search_results[0]["title"]

    try:
        summary_resp = requests.get(
            f"{WIKI_BASE}/{requests.utils.quote(page_title)}",
            headers={"User-Agent": "EliseAI-LeadEnrichment/1.0 (contact@eliseai.com)"},
            timeout=10,
        )
        summary_resp.raise_for_status()
        page = summary_resp.json()
    except Exception as e:
        return {"error": f"Wikipedia summary fetch failed: {e}"}

    extract = page.get("extract", "")
    # Limit to first 400 chars to keep context concise
    short_summary = extract[:400].rsplit(". ", 1)[0] + "." if len(extract) > 400 else extract

    return {
        "found_on_wikipedia": bool(extract),
        "wikipedia_title": page.get("title"),
        "company_summary": short_summary,
        "wikipedia_url": page.get("content_urls", {}).get("desktop", {}).get("page"),
    }

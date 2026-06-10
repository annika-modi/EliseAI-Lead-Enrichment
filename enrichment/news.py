"""NewsAPI enrichment — pulls recent news headlines for the company and city market."""

import os
import requests

NEWS_BASE = "https://newsapi.org/v2/everything"


def get_news(company: str, city: str, api_key: str | None = None) -> dict:
    key = api_key or os.getenv("NEWS_API_KEY")
    if not key:
        return {"error": "NEWS_API_KEY not set"}

    results = {}
    for query_type, query in [("company_news", company), ("market_news", f"{city} real estate rental")]:
        try:
            resp = requests.get(
                NEWS_BASE,
                params={
                    "q": query,
                    "sortBy": "publishedAt",
                    "pageSize": 3,
                    "language": "en",
                    "apiKey": key,
                },
                timeout=10,
            )
            resp.raise_for_status()
            articles = resp.json().get("articles", [])
            results[query_type] = [
                {
                    "title": a.get("title"),
                    "source": a.get("source", {}).get("name"),
                    "published_at": a.get("publishedAt", "")[:10],
                    "url": a.get("url"),
                }
                for a in articles
            ]
        except Exception as e:
            results[query_type] = []
            results[f"{query_type}_error"] = str(e)

    return results

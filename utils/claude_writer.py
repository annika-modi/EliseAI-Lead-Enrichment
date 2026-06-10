"""Uses Claude Haiku to generate personalized outreach emails and sales insights."""

import os
import anthropic


def build_context(lead: dict, census: dict, wiki: dict, news: dict) -> str:
    lines = [
        f"Contact: {lead.get('name')} at {lead.get('company')} ({lead.get('email')})",
        f"Property Location: {lead.get('property_address')}, {lead.get('city')}, {lead.get('state')}",
    ]

    if census and not census.get("error"):
        pop = census.get("total_population")
        income = census.get("median_household_income")
        units = census.get("total_housing_units")
        rent = census.get("median_gross_rent")
        if pop:
            lines.append(f"City Population: {pop:,}")
        if income and income > 0:
            lines.append(f"Median Household Income: ${income:,}")
        if units:
            lines.append(f"Total Housing Units: {units:,}")
        if rent and rent > 0:
            lines.append(f"Median Gross Rent: ${rent:,}/month")

    if wiki and wiki.get("company_summary"):
        lines.append(f"Company Info: {wiki.get('company_summary')}")

    if news:
        company_news = news.get("company_news", [])
        market_news = news.get("market_news", [])
        if company_news:
            lines.append(f"Recent Company News: {company_news[0].get('title', '')}")
        if market_news:
            lines.append(f"Recent Market News: {market_news[0].get('title', '')}")

    return "\n".join(lines)


def generate_outreach_email(lead: dict, census: dict, wiki: dict, news: dict, score: int, api_key: str | None = None) -> str:
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return _fallback_email(lead, census, score)

    context = build_context(lead, census, wiki, news)
    client = anthropic.Anthropic(api_key=key)

    prompt = f"""You are an SDR at EliseAI, an AI-powered property management communication platform.
EliseAI helps property managers and multifamily operators automate resident communications (maintenance requests, lease renewals, tours, etc.) using AI.

Write a concise, personalized cold outreach email to this prospect. Use the enriched data to make it feel researched and relevant.
Keep it under 150 words. Do NOT use generic filler phrases like "I hope this finds you well." Be direct and value-focused.

Prospect Context:
{context}

Lead Score: {score}/100

Output only the email body (no subject line, no "From:", no extra commentary).
"""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def generate_sales_insights(lead: dict, census: dict, wiki: dict, news: dict, score: int, api_key: str | None = None) -> list[str]:
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return _fallback_insights(lead, census)

    context = build_context(lead, census, wiki, news)
    client = anthropic.Anthropic(api_key=key)

    prompt = f"""You are a sales intelligence analyst at EliseAI.

Given the following lead context, generate exactly 5 bullet-point insights for the SDR.
Focus on: market opportunity, company fit, conversation hooks, risks, and one suggested next step.
Each bullet should be 1–2 sentences. Be specific — use the data.

Lead Context:
{context}
Lead Score: {score}/100

Output exactly 5 lines, each starting with a bullet (•).
"""

    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = message.content[0].text
    return [line.strip() for line in raw.split("\n") if line.strip().startswith("•")]


def _fallback_email(lead: dict, census: dict, score: int) -> str:
    city = lead.get("city", "your city")
    company = lead.get("company", "your company")
    name = lead.get("name", "there")
    pop = census.get("total_population") if census else None
    pop_line = f" With {pop:,} residents in {city}," if pop else f" In a market like {city},"

    return f"""Hi {name},

I came across {company} and wanted to reach out.{pop_line} there's a real opportunity to streamline resident communications at scale.

EliseAI automates leasing, maintenance, and renewal conversations so your team focuses on what matters. We've helped similar property managers cut response time by 60%.

Would you be open to a 20-minute call this week?

Best,
[Your Name]
EliseAI"""


def _fallback_insights(lead: dict, census: dict) -> list[str]:
    insights = []
    city = lead.get("city", "N/A")
    pop = census.get("total_population") if census else None
    income = census.get("median_household_income") if census else None
    units = census.get("total_housing_units") if census else None

    if pop:
        insights.append(f"• {city} has a population of {pop:,} — {"large metro" if pop > 500000 else "mid-sized market"} with meaningful multifamily inventory.")
    if income and income > 0:
        insights.append(f"• Median household income of ${income:,} suggests {"premium" if income > 80000 else "mid-market"} tenant profiles.")
    if units:
        insights.append(f"• {units:,} housing units in the city — sizable portfolio management opportunity.")
    insights.append(f"• Lead from {lead.get('company', 'unknown company')} — verify company size and unit count before call.")
    insights.append("• Suggested next step: Send outreach email and follow up with a LinkedIn connection request.")

    return insights[:5]

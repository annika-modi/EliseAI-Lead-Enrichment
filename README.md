# EliseAI Inbound Lead Enrichment Tool

A Streamlit dashboard that enriches inbound sales leads with public API data, scores them, generates personalized outreach emails, and surfaces key sales insights — automating the top-of-funnel SDR research process.

## What it does

1. **Takes lead inputs** — name, email, company, property address, city, state
2. **Enriches each lead** using 4 data sources:
   - U.S. Census ACS — city population, median income, housing unit count, median rent
   - DataUSA — economic indicators by city
   - Wikipedia — company profile and industry classification
   - NewsAPI — recent company and market news
3. **Scores each lead** (0–100) based on documented signals (market size, income, housing density, company credibility, email quality)
4. **Generates with Claude AI:**
   - Personalized outreach email draft
   - 5-bullet sales insights for the SDR
5. **Exports** enriched + scored leads as CSV

## Quick Start

```bash
# 1. Clone and install
git clone <repo-url>
cd EliseAI_Take_Home_Assessment
pip install -r requirements.txt

# 2. Set up API keys
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY and NEWS_API_KEY

# 3. Run the app
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Input Format

CSV with these columns:

| Column | Example |
|---|---|
| name | Jane Smith |
| email | jane@acmerealty.com |
| company | Acme Realty Group |
| property_address | 123 Oak Street |
| city | Austin |
| state | TX |
| country | US |

A sample file is at `data/sample_leads.csv`.

## APIs Used

| API | Purpose | Key Required |
|---|---|---|
| U.S. Census ACS | Demographics, housing, income | No |
| DataUSA | Economic indicators | No |
| Wikipedia | Company lookup | No |
| NewsAPI | Recent news | Yes (free tier) |
| Anthropic Claude | Email generation, insights | Yes |

## Lead Scoring Logic

See `scoring/scorer.py` and `PROJECT_PLAN.md` for full documentation of scoring signals and assumptions.

## Project Plan

See `PROJECT_PLAN.md` for the full rollout plan including pilot phases, stakeholder map, and success criteria.

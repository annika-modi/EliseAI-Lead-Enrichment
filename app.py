"""EliseAI Inbound Lead Enrichment Dashboard"""

import io
import os
import time
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from enrichment.census import get_census_data
from enrichment.datausa import get_datausa_data
from enrichment.wikipedia import get_company_info
from enrichment.news import get_news
from scoring.scorer import score_lead
from utils.claude_writer import generate_outreach_email, generate_sales_insights

load_dotenv()

TIER_COLORS = {"High": "#22c55e", "Medium": "#f59e0b", "Low": "#ef4444"}
TIER_ICONS = {"High": "🟢", "Medium": "🟡", "Low": "🔴"}

st.set_page_config(
    page_title="EliseAI Lead Enrichment",
    page_icon="🏢",
    layout="wide",
)


def render_header():
    st.markdown(
        """
        <h1 style='font-size:2rem; margin-bottom:0'>🏢 EliseAI Lead Enrichment Dashboard</h1>
        <p style='color:#6b7280; margin-top:4px'>Automate research, scoring, and outreach for inbound leads</p>
        """,
        unsafe_allow_html=True,
    )
    st.divider()


def enrich_lead(lead: dict, news_key: str, anthropic_key: str) -> dict:
    name = lead.get("name", "")
    company = lead.get("company", "")
    city = lead.get("city", "")
    state = lead.get("state", "")

    census = get_census_data(city, state)
    datausa = get_datausa_data(city, state)
    wiki = get_company_info(company)
    news = get_news(company, city, api_key=news_key)

    score_result = score_lead(lead, census, wiki, geo=datausa)

    email_draft = generate_outreach_email(
        lead, census, wiki, news, score_result.total, api_key=anthropic_key
    )
    insights = generate_sales_insights(
        lead, census, wiki, news, score_result.total, api_key=anthropic_key
    )

    return {
        "lead": lead,
        "census": census,
        "datausa": datausa,
        "wiki": wiki,
        "news": news,
        "score": score_result,
        "email_draft": email_draft,
        "insights": insights,
    }


def render_lead_card(result: dict, index: int):
    lead = result["lead"]
    score = result["score"]
    census = result["census"]
    wiki = result["wiki"]
    news = result["news"]

    tier_color = TIER_COLORS[score.tier]
    tier_icon = TIER_ICONS[score.tier]

    with st.container(border=True):
        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            st.markdown(f"### {lead.get('name')}")
            st.markdown(f"**{lead.get('company')}** · {lead.get('email')}")
            st.markdown(
                f"📍 {lead.get('property_address')}, {lead.get('city')}, {lead.get('state')}"
            )

        with col2:
            st.markdown(
                f"""
                <div style='text-align:center; padding:12px; background:{tier_color}22; border-radius:8px; border:1px solid {tier_color}'>
                    <div style='font-size:2rem; font-weight:700; color:{tier_color}'>{score.total}</div>
                    <div style='font-size:0.85rem; color:{tier_color}'>{tier_icon} {score.tier} Priority</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col3:
            pop = census.get("total_population") if census and not census.get("error") else None
            income = census.get("median_household_income") if census and not census.get("error") else None
            st.metric("City Population", f"{pop:,}" if pop else "N/A")
            st.metric("Median Income", f"${income:,}" if income and income > 0 else "N/A")

        tabs = st.tabs(["📊 Score Breakdown", "💡 Sales Insights", "✉️ Outreach Email", "🔍 Raw Enrichment"])

        with tabs[0]:
            if score.signals:
                for sig in score.signals:
                    pts = sig["points"]
                    color = "#22c55e" if pts >= 15 else "#f59e0b" if pts >= 8 else "#9ca3af"
                    st.markdown(
                        f"<span style='color:{color}'>**+{pts} pts**</span> &nbsp; **{sig['label']}** — {sig['reason']}",
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No scoring signals available.")

        with tabs[1]:
            for insight in result.get("insights", []):
                st.markdown(insight)

            if news and not news.get("error"):
                company_news = news.get("company_news", [])
                market_news = news.get("market_news", [])
                if company_news or market_news:
                    st.markdown("**Recent News**")
                    for article in (company_news + market_news)[:4]:
                        title = article.get("title", "")
                        source = article.get("source", "")
                        pub = article.get("published_at", "")
                        url = article.get("url", "")
                        if title:
                            st.markdown(f"- [{title}]({url}) _{source}, {pub}_" if url else f"- {title} _{source}, {pub}_")

        with tabs[2]:
            email = result.get("email_draft", "")
            st.code(email, language=None)
            st.download_button(
                "Download Email",
                data=email,
                file_name=f"outreach_{lead.get('name', 'lead').replace(' ', '_').lower()}.txt",
                mime="text/plain",
                key=f"dl_{index}",
            )

        with tabs[3]:
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Census Data**")
                if census and not census.get("error"):
                    st.json({k: v for k, v in census.items() if v is not None})
                else:
                    st.warning(census.get("error", "No data") if census else "No data")

                st.markdown("**Geographic Data (Open-Meteo)**")
                if result["datausa"] and not result["datausa"].get("error"):
                    st.json(result["datausa"])
                else:
                    st.warning(result["datausa"].get("error", "No data") if result["datausa"] else "No data")

            with col_b:
                st.markdown("**Wikipedia**")
                if wiki:
                    st.json({k: v for k, v in wiki.items() if k != "company_summary"})
                    if wiki.get("company_summary"):
                        st.markdown(f"_{wiki['company_summary']}_")


def export_results_csv(results: list[dict]) -> str:
    rows = []
    for r in results:
        lead = r["lead"]
        census = r["census"] or {}
        score = r["score"]
        rows.append({
            "Name": lead.get("name"),
            "Email": lead.get("email"),
            "Company": lead.get("company"),
            "City": lead.get("city"),
            "State": lead.get("state"),
            "Lead Score": score.total,
            "Priority Tier": score.tier,
            "City Population": census.get("total_population"),
            "Median Income": census.get("median_household_income"),
            "Housing Units": census.get("total_housing_units"),
            "Company on Wikipedia": r["wiki"].get("found_on_wikipedia"),
            "Outreach Email Draft": r.get("email_draft", ""),
        })
    df = pd.DataFrame(rows)
    return df.to_csv(index=False)


def main():
    render_header()

    # Sidebar — API keys
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        anthropic_key = st.text_input(
            "Anthropic API Key",
            value=os.getenv("ANTHROPIC_API_KEY", ""),
            type="password",
            help="Used to generate outreach emails and sales insights",
        )
        news_key = st.text_input(
            "NewsAPI Key",
            value=os.getenv("NEWS_API_KEY", ""),
            type="password",
            help="Used to pull recent company and market news",
        )
        st.divider()
        st.markdown("### 📥 Input")
        input_mode = st.radio("Input method", ["Upload CSV", "Manual Entry", "Use Sample Data"])

    leads = []

    if input_mode == "Upload CSV":
        uploaded = st.file_uploader(
            "Upload lead list (CSV)",
            type=["csv"],
            help="Required columns: name, email, company, property_address, city, state, country",
        )
        if uploaded:
            df = pd.read_csv(uploaded)
            leads = df.to_dict(orient="records")
            st.success(f"Loaded {len(leads)} lead(s)")

    elif input_mode == "Manual Entry":
        with st.form("manual_lead"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Name")
                email = st.text_input("Email")
                company = st.text_input("Company")
            with col2:
                address = st.text_input("Property Address")
                city = st.text_input("City")
                state = st.text_input("State (2-letter, e.g. TX)")
                country = st.text_input("Country", value="US")
            submitted = st.form_submit_button("Add Lead")
            if submitted and name and city and state:
                leads = [{"name": name, "email": email, "company": company,
                          "property_address": address, "city": city, "state": state, "country": country}]

    else:  # Sample data
        df = pd.read_csv("data/sample_leads.csv")
        leads = df.to_dict(orient="records")
        st.info(f"Using {len(leads)} sample leads from `data/sample_leads.csv`")

    if not leads:
        st.markdown(
            """
            <div style='text-align:center; padding:60px; color:#9ca3af'>
                <div style='font-size:3rem'>📋</div>
                <div>Upload a CSV, enter a lead manually, or load sample data to get started.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(f"**{len(leads)} lead(s) ready to enrich**")
    run_btn = st.button("🚀 Enrich & Score All Leads", type="primary", use_container_width=True)

    if run_btn:
        results = []
        progress = st.progress(0, text="Starting enrichment...")

        for i, lead in enumerate(leads):
            progress.progress((i) / len(leads), text=f"Enriching {lead.get('name', 'lead')}...")
            result = enrich_lead(lead, news_key=news_key, anthropic_key=anthropic_key)
            results.append(result)
            time.sleep(0.3)  # Avoid rate-limiting Census API

        progress.progress(1.0, text="Done!")
        st.session_state["results"] = results

    if "results" in st.session_state:
        results = st.session_state["results"]

        # Summary metrics
        scores = [r["score"].total for r in results]
        tiers = [r["score"].tier for r in results]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Leads", len(results))
        col2.metric("High Priority", tiers.count("High"))
        col3.metric("Medium Priority", tiers.count("Medium"))
        col4.metric("Avg Score", f"{sum(scores) // len(scores)}" if scores else "—")

        st.divider()

        # Sort toggle
        sort_by = st.selectbox("Sort by", ["Lead Score (High → Low)", "Lead Score (Low → High)", "Name"])
        if sort_by == "Lead Score (High → Low)":
            results = sorted(results, key=lambda r: r["score"].total, reverse=True)
        elif sort_by == "Lead Score (Low → High)":
            results = sorted(results, key=lambda r: r["score"].total)
        else:
            results = sorted(results, key=lambda r: r["lead"].get("name", ""))

        for i, result in enumerate(results):
            render_lead_card(result, i)
            st.markdown("")

        # Export
        st.divider()
        csv_data = export_results_csv(results)
        st.download_button(
            "⬇️ Export All Results as CSV",
            data=csv_data,
            file_name="enriched_leads.csv",
            mime="text/csv",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()

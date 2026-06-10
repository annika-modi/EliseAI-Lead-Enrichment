# EliseAI Lead Enrichment — Project Plan for Sales Org Rollout

## Overview

This tool automates the top-of-funnel SDR research process. When a new inbound lead arrives (name, email, company, property address), the tool enriches it with market demographics, company context, and recent news — then outputs a lead score, sales insights, and a personalized draft outreach email.

---

## Assumptions Behind Lead Scoring

| Signal | Points | Assumption |
|---|---|---|
| City population ≥ 1M | 25 | Large metros have dense multifamily inventory and more property managers to sell to |
| City population 500k–1M | 20 | Mid-large markets are still strong addressable markets for EliseAI |
| Median HHI ≥ $80k | 20 | High-income markets tend to have premium properties with higher ACVs |
| Housing units ≥ 200k | 20 | Dense housing stock = active rental operations = real need for automation |
| Company on Wikipedia | 15 | Established, named firms are more likely to be real buyers vs. solo landlords |
| Professional email domain | 20 | Non-free-tier email (not gmail/yahoo) correlates with business-level intent |

**Score tiers:** High (71–100), Medium (41–70), Low (0–40)

---

## Phase 1 — MVP Validation (Weeks 1–2)

**Goal:** Confirm the tool works and scoring logic is directionally correct before touching the live sales process.

**Steps:**
1. Run the tool against 20–30 historical inbound leads with known conversion outcomes (closed vs. churned vs. no-response).
2. Check whether High-score leads correlate with better pipeline outcomes. Adjust signal weights if needed.
3. Have 1–2 SDRs review 10 AI-generated email drafts and rate quality (1–5). Tune the prompt.

**Stakeholders:** GTM Eng, 1 SDR lead, Sales Manager

**Success criteria:** ≥70% of closed deals scored as High or Medium in retrospective test.

---

## Phase 2 — Pilot with SDR Team (Weeks 3–4)

**Goal:** Real-world validation. SDRs use the tool for all new inbound leads but can override/ignore recommendations.

**Steps:**
1. Onboard 3 SDRs — share Streamlit URL, 30-min demo session.
2. SDRs process every new inbound through the tool alongside their normal workflow.
3. Weekly 15-min sync: what's working, what's wrong, what's missing.
4. Track: time-to-first-outreach (before vs. after), email reply rate, SDR satisfaction score.

**Stakeholders:** GTM Eng, SDR team, Sales Manager

**Success criteria:** SDRs report >30% time saved on research; no significant drop in reply rates.

---

## Phase 3 — Full Rollout (Weeks 5–6)

**Goal:** Replace the manual research step entirely. All new inbound leads flow through enrichment automatically.

**Steps:**
1. Integrate CSV export from CRM (HubSpot/Salesforce) as the daily trigger — tool runs at 9am on new rows.
2. Write enriched fields + score + email draft back to CRM via API.
3. Train full SDR team (45-min session + written runbook).
4. Set up Slack alert: "X new leads scored today — Y are High priority" → #sales-alerts.

**Stakeholders:** GTM Eng, RevOps, CRM Admin, all SDRs, Sales Manager

**Success criteria:** 100% of new inbound leads enriched within 24 hours; SDR adoption rate >80%.

---

## Phase 4 — Iteration & Scale (Ongoing)

- Monthly scoring model review against actual conversion rates — retune weights quarterly.
- Explore additional enrichment sources: LinkedIn Sales Navigator, Clearbit, ZoomInfo (paid tiers).
- A/B test email prompt variants to optimize reply rates.
- Consider a feedback loop: when an SDR closes a deal, that data flows back to retrain the scoring logic.

---

## Stakeholder Map

| Stakeholder | Role in rollout |
|---|---|
| SDR Team | Primary users — daily operators of the tool |
| Sales Manager | Validates scoring logic; approves go/no-go at each phase |
| RevOps | Owns CRM integration and data governance |
| CRM Admin | Configures field mappings and write-back integrations |
| GTM Eng | Builds and maintains the tool; runs weekly feedback syncs |

---

## Risk & Mitigation

| Risk | Mitigation |
|---|---|
| Census API rate limits | Add 300ms delay between calls; cache results by city/state |
| SDR distrust of AI scores | Show score breakdown transparently; make it an input, not a mandate |
| AI email drafts feel generic | Continuously tune prompt with real SDR feedback; keep human edit step |
| Data staleness (Census lags 1–2 years) | Note data vintage on dashboard; supplement with DataUSA for more recent figures |

---

## Timeline Summary

| Week | Milestone |
|---|---|
| 1 | Tool built, retrospective validation run |
| 2 | Scoring logic tuned, email prompts refined |
| 3 | Pilot with 3 SDRs launched |
| 4 | Pilot feedback incorporated, metrics reviewed |
| 5 | CRM integration built, training materials ready |
| 6 | Full rollout complete, Slack alerts live |
| Ongoing | Monthly scoring review, prompt iteration |

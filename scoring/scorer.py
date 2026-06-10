"""Lead scoring logic. Each signal is documented with its assumption."""

from dataclasses import dataclass, field


@dataclass
class ScoreBreakdown:
    total: int = 0
    signals: list[dict] = field(default_factory=list)
    tier: str = "Low"

    def add(self, label: str, points: int, reason: str):
        self.signals.append({"label": label, "points": points, "reason": reason})
        self.total = min(100, self.total + points)

    def finalize(self):
        if self.total >= 71:
            self.tier = "High"
        elif self.total >= 41:
            self.tier = "Medium"
        else:
            self.tier = "Low"


def score_lead(lead: dict, census: dict, wiki: dict, geo: dict = None) -> ScoreBreakdown:
    """
    Scoring assumptions:
    - EliseAI targets property management companies in mid-to-large US markets.
    - Larger cities have more multifamily properties = bigger addressable market.
    - Higher income markets tend to have premium properties and higher ACVs.
    - Dense housing stock means an active rental market.
    - A company with a Wikipedia page is established (not a one-person LLC).
    - Professional email domain (not gmail/yahoo) signals a real business.
    """
    score = ScoreBreakdown()

    # Signal 1: City population (max 25 pts)
    # Prefer Census data; fall back to Open-Meteo geocoding population
    census_ok = census and not census.get("error")
    population = census.get("total_population") if census_ok else None
    if population is None and geo and not geo.get("error"):
        population = geo.get("population")
    if population:
        if population >= 1_000_000:
            score.add("Large Market", 25, f"City pop {population:,} — major metro, high property density")
        elif population >= 500_000:
            score.add("Mid-Large Market", 20, f"City pop {population:,} — strong rental market")
        elif population >= 200_000:
            score.add("Mid Market", 12, f"City pop {population:,} — viable but smaller market")
        elif population >= 50_000:
            score.add("Small Market", 5, f"City pop {population:,} — limited addressable market")

    # Signal 2: Median household income (max 20 pts)
    income = census.get("median_household_income") if census_ok else None
    if income and income > 0:
        if income >= 80_000:
            score.add("High Income Market", 20, f"Median HHI ${income:,} — premium property segment")
        elif income >= 55_000:
            score.add("Mid Income Market", 15, f"Median HHI ${income:,} — solid mid-market segment")
        elif income >= 35_000:
            score.add("Lower Income Market", 8, f"Median HHI ${income:,} — price-sensitive market")

    # Signal 3: Housing unit density (max 20 pts)
    housing_units = census.get("total_housing_units") if census_ok else None
    if housing_units:
        if housing_units >= 200_000:
            score.add("Dense Housing Market", 20, f"{housing_units:,} housing units — active rental inventory")
        elif housing_units >= 75_000:
            score.add("Moderate Housing Market", 12, f"{housing_units:,} housing units")
        elif housing_units >= 20_000:
            score.add("Smaller Housing Market", 6, f"{housing_units:,} housing units")

    # Signal 4: Company established (Wikipedia presence) (max 15 pts)
    if wiki and wiki.get("found_on_wikipedia"):
        score.add("Established Company", 15, f"Found on Wikipedia as '{wiki.get('wikipedia_title')}' — named, established firm")
    else:
        score.add("Unknown Company", 0, "No Wikipedia presence — likely small or new firm")

    # Signal 5: Professional email domain (max 20 pts)
    email = lead.get("email", "")
    free_domains = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "icloud.com"}
    domain = email.split("@")[-1].lower() if "@" in email else ""
    if domain and domain not in free_domains:
        score.add("Professional Email", 20, f"Email domain @{domain} matches a business — real company contact")
    else:
        score.add("Personal Email", 0, "Free email domain — possibly individual landlord or low intent")

    score.finalize()
    return score

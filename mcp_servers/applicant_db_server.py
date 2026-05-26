"""MCP Server: ApplicantDB — port 8001"""

import hashlib
from fastmcp import FastMCP

mcp = FastMCP("ApplicantDB")


def _seed_value(applicant_id: str, offset: int = 0) -> float:
    """Deterministic 0–1 float derived from applicant_id."""
    digest = hashlib.md5(f"{applicant_id}{offset}".encode()).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


@mcp.tool()
def get_applicant_profile(
    applicant_id: str,
    age: int,
    income: float,
    employment_type: str,
    credit_score: int,
) -> dict:
    """Evaluate applicant profile and return stability scores."""
    seed = _seed_value(applicant_id)

    # Income stability score (0–100)
    base_income_score = min(100, (income / 100_000) * 60 + seed * 20)
    if employment_type.lower() in ("salaried", "government"):
        base_income_score = min(100, base_income_score + 15)
    elif employment_type.lower() == "self-employed":
        base_income_score = max(0, base_income_score - 10)
    income_stability_score = round(base_income_score, 1)

    # Employment risk
    risk_map = {
        "salaried": "Low",
        "government": "Very Low",
        "self-employed": "Medium",
        "contract": "Medium-High",
        "unemployed": "Very High",
    }
    employment_risk = risk_map.get(employment_type.lower(), "Medium")

    # Credit history summary
    if credit_score >= 750:
        credit_history_summary = "Excellent — long positive credit history with no defaults."
    elif credit_score >= 700:
        credit_history_summary = "Good — minor late payments, no major derogatory marks."
    elif credit_score >= 650:
        credit_history_summary = "Fair — a few delinquencies; manageable credit utilisation."
    elif credit_score >= 600:
        credit_history_summary = "Poor — multiple late payments; elevated default risk."
    else:
        credit_history_summary = "Very Poor — significant derogatory history; high default risk."

    # Completeness flags
    completeness_flags = []
    if age < 18:
        completeness_flags.append("Applicant under minimum age (18).")
    if income <= 0:
        completeness_flags.append("Income not provided or zero.")
    if credit_score < 300 or credit_score > 850:
        completeness_flags.append("Credit score out of valid range (300–850).")

    return {
        "income_stability_score": income_stability_score,
        "employment_risk": employment_risk,
        "credit_history_summary": credit_history_summary,
        "completeness_flags": completeness_flags,
    }


if __name__ == "__main__":
    mcp.run(transport="sse", host="localhost", port=8001)

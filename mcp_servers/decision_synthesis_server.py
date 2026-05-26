"""MCP Server: DecisionSynthesis — port 8003"""

import json
from fastmcp import FastMCP

mcp = FastMCP("DecisionSynthesis")


@mcp.tool()
def synthesize_decision(
    income_stability_score: float,
    employment_risk: str,
    credit_history_summary: str,
    completeness_flags: str,   # JSON-encoded list
    debt_to_income_ratio: float,
    credit_risk_level: str,
    loan_amount_risk: str,
    anomaly_flags: str,        # JSON-encoded list
    credit_score: int,
    loan_amount: float,
    income: float,
) -> dict:
    """Synthesise agent outputs into a preliminary classification, risk score, and confidence."""

    flags = json.loads(completeness_flags) if isinstance(completeness_flags, str) else completeness_flags
    anomalies = json.loads(anomaly_flags) if isinstance(anomaly_flags, str) else anomaly_flags

    # --- Risk score (0–100, higher = riskier) ---
    risk_score = 0

    # Credit score component (0–40 pts)
    if credit_score >= 750:
        risk_score += 5
    elif credit_score >= 700:
        risk_score += 12
    elif credit_score >= 650:
        risk_score += 22
    elif credit_score >= 600:
        risk_score += 33
    else:
        risk_score += 40

    # DTI component (0–30 pts)
    if debt_to_income_ratio <= 30:
        risk_score += 5
    elif debt_to_income_ratio <= 45:
        risk_score += 15
    elif debt_to_income_ratio <= 60:
        risk_score += 25
    else:
        risk_score += 30

    # Loan amount risk (0–15 pts)
    lr_map = {"Low": 3, "Medium": 8, "High": 12, "Very High": 15}
    risk_score += lr_map.get(loan_amount_risk, 8)

    # Employment risk (0–10 pts)
    er_map = {"Very Low": 1, "Low": 3, "Medium": 6, "Medium-High": 8, "Very High": 10}
    risk_score += er_map.get(employment_risk, 5)

    # Anomalies (0–5 pts each, max 15)
    risk_score += min(len(anomalies) * 5, 15)

    risk_score = min(100, round(risk_score, 1))

    # --- Classification ---
    has_completeness_issues = len(flags) > 0

    if has_completeness_issues:
        classification = "Requires Manual Review"
        confidence = "Medium"
        key_factors = flags + ["Incomplete application data detected."]
    elif risk_score <= 30:
        classification = "Approved"
        confidence = "High" if risk_score <= 20 else "Medium-High"
        key_factors = [
            f"Strong credit profile (score {credit_score}).",
            f"Healthy DTI ratio ({debt_to_income_ratio}%).",
            f"Loan amount risk: {loan_amount_risk}.",
        ]
    elif risk_score <= 55:
        classification = "Requires Manual Review"
        confidence = "Medium"
        key_factors = [
            f"Moderate risk score ({risk_score}).",
            f"Credit risk level: {credit_risk_level}.",
            f"DTI ratio: {debt_to_income_ratio}%.",
        ] + anomalies
    else:
        classification = "Rejected"
        confidence = "High" if risk_score >= 70 else "Medium-High"
        key_factors = [
            f"High risk score ({risk_score}).",
            f"Credit risk: {credit_risk_level}.",
            f"Loan amount risk: {loan_amount_risk}.",
        ] + anomalies

    return {
        "classification": classification,
        "risk_score": risk_score,
        "confidence": confidence,
        "key_factors": key_factors,
    }


if __name__ == "__main__":
    mcp.run(transport="sse", host="localhost", port=8003)

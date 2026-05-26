"""MCP Server: RiskRulesDB — port 8002"""

from fastmcp import FastMCP

mcp = FastMCP("RiskRulesDB")


@mcp.tool()
def analyze_financial_risk(
    income: float,
    loan_amount: float,
    tenure_months: int,
    credit_score: int,
    existing_liabilities: float,
) -> dict:
    """Apply financial risk rules and return risk classification."""

    # Debt-to-income ratio (existing liabilities vs income)
    monthly_income = income / 12
    monthly_loan_payment = loan_amount / max(tenure_months, 1)
    total_monthly_obligations = existing_liabilities + monthly_loan_payment
    dti_ratio = round(total_monthly_obligations / monthly_income * 100, 2) if monthly_income > 0 else 999

    # Credit score risk level
    if credit_score >= 750:
        credit_risk_level = "Low"
    elif credit_score >= 700:
        credit_risk_level = "Low-Medium"
    elif credit_score >= 650:
        credit_risk_level = "Medium"
    elif credit_score >= 600:
        credit_risk_level = "High"
    else:
        credit_risk_level = "Very High"

    # Loan amount risk relative to annual income
    loan_to_income = loan_amount / max(income, 1)
    if loan_to_income <= 2:
        loan_amount_risk = "Low"
    elif loan_to_income <= 4:
        loan_amount_risk = "Medium"
    elif loan_to_income <= 6:
        loan_amount_risk = "High"
    else:
        loan_amount_risk = "Very High"

    # Anomaly detection
    anomaly_flags = []
    if dti_ratio > 60:
        anomaly_flags.append(f"DTI ratio {dti_ratio}% exceeds 60% threshold.")
    if loan_to_income > 8:
        anomaly_flags.append("Loan amount exceeds 8× annual income.")
    if credit_score < 550:
        anomaly_flags.append("Credit score critically low (<550).")
    if existing_liabilities > income * 0.5:
        anomaly_flags.append("Existing liabilities exceed 50% of annual income.")

    # Reasoning narrative
    reasoning = (
        f"DTI ratio is {dti_ratio}%. "
        f"Credit score risk is {credit_risk_level}. "
        f"Loan-to-income multiple is {loan_to_income:.1f}×. "
    )
    if anomaly_flags:
        reasoning += "Anomalies detected: " + " ".join(anomaly_flags)
    else:
        reasoning += "No anomalies detected."

    return {
        "debt_to_income_ratio": dti_ratio,
        "credit_risk_level": credit_risk_level,
        "loan_amount_risk": loan_amount_risk,
        "anomaly_flags": anomaly_flags,
        "reasoning": reasoning,
    }


if __name__ == "__main__":
    mcp.run(transport="sse", host="localhost", port=8002)

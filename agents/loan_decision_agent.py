"""Agent: Loan Decision — calls MCP DecisionSynthesis (port 8003) + Claude LLM"""

import json
import os
import anthropic
from mcp import ClientSession
from mcp.client.sse import sse_client

MCP_URL = "http://localhost:8003/sse"


async def run(application: dict, applicant_result: dict, risk_result: dict) -> dict:
    """Synthesise a loan decision and generate an LLM explanation."""

    # Step 1: Get preliminary classification from DecisionSynthesis MCP
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "synthesize_decision",
                arguments={
                    "income_stability_score": applicant_result.get("income_stability_score", 50),
                    "employment_risk": applicant_result.get("employment_risk", "Medium"),
                    "credit_history_summary": applicant_result.get("credit_history_summary", ""),
                    "completeness_flags": json.dumps(applicant_result.get("completeness_flags", [])),
                    "debt_to_income_ratio": risk_result.get("debt_to_income_ratio", 50),
                    "credit_risk_level": risk_result.get("credit_risk_level", "Medium"),
                    "loan_amount_risk": risk_result.get("loan_amount_risk", "Medium"),
                    "anomaly_flags": json.dumps(risk_result.get("anomaly_flags", [])),
                    "credit_score": application["credit_score"],
                    "loan_amount": application["loan_amount"],
                    "income": application["income"],
                },
            )
            content = result.content[0].text if result.content else "{}"
            synthesis = json.loads(content) if isinstance(content, str) else content

    # Step 2: Call Claude to generate explainable natural-language decision
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    prompt = f"""You are an expert loan underwriter AI. Based on the analysis below, write a clear,
professional, and empathetic explanation of the loan decision in 3-5 sentences.

Applicant ID: {application['applicant_id']}
Loan Amount Requested: ${application['loan_amount']:,.0f}
Tenure: {application['tenure_months']} months

Profile Analysis:
- Income Stability Score: {applicant_result.get('income_stability_score')}/100
- Employment Risk: {applicant_result.get('employment_risk')}
- Credit History: {applicant_result.get('credit_history_summary')}

Financial Risk Analysis:
- Debt-to-Income Ratio: {risk_result.get('debt_to_income_ratio')}%
- Credit Risk Level: {risk_result.get('credit_risk_level')}
- Loan Amount Risk: {risk_result.get('loan_amount_risk')}
- Reasoning: {risk_result.get('reasoning')}

Decision: {synthesis.get('classification')}
Risk Score: {synthesis.get('risk_score')}/100
Confidence: {synthesis.get('confidence')}
Key Factors: {', '.join(synthesis.get('key_factors', []))}

Write the explanation from the bank's perspective, addressing the applicant directly.
Be specific about the key factors that drove the decision."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )
    explanation = message.content[0].text

    return {
        "classification": synthesis.get("classification"),
        "risk_score": synthesis.get("risk_score"),
        "confidence": synthesis.get("confidence"),
        "key_factors": synthesis.get("key_factors", []),
        "explanation": explanation,
    }

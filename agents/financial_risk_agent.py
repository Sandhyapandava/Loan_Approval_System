"""Agent: Financial Risk Analysis — calls MCP RiskRulesDB (port 8002)"""

import json
from mcp import ClientSession
from mcp.client.sse import sse_client

MCP_URL = "http://localhost:8002/sse"


async def run(application: dict) -> dict:
    """Perform financial risk analysis via the RiskRulesDB MCP server."""
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "analyze_financial_risk",
                arguments={
                    "income": application["income"],
                    "loan_amount": application["loan_amount"],
                    "tenure_months": application["tenure_months"],
                    "credit_score": application["credit_score"],
                    "existing_liabilities": application["existing_liabilities"],
                },
            )
            content = result.content[0].text if result.content else "{}"
            return json.loads(content) if isinstance(content, str) else content

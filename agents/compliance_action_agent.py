"""Agent: Compliance & Action Orchestrator — calls MCP NotificationSystem (port 8004)"""

import json
from mcp import ClientSession
from mcp.client.sse import sse_client

MCP_URL = "http://localhost:8004/sse"


async def run(application: dict, decision_result: dict) -> dict:
    """Record the decision and trigger notifications via the NotificationSystem MCP."""
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "send_notification",
                arguments={
                    "applicant_id": application["applicant_id"],
                    "decision": decision_result.get("classification", "Unknown"),
                    "explanation": decision_result.get("explanation", ""),
                },
            )
            content = result.content[0].text if result.content else "{}"
            return json.loads(content) if isinstance(content, str) else content

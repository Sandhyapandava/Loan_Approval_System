"""Agent: Applicant Profile — calls MCP ApplicantDB (port 8001)"""

import json
from mcp import ClientSession
from mcp.client.sse import sse_client

MCP_URL = "http://localhost:8001/sse"


async def run(application: dict) -> dict:
    """Fetch applicant profile analysis from the ApplicantDB MCP server."""
    async with sse_client(MCP_URL) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(
                "get_applicant_profile",
                arguments={
                    "applicant_id": application["applicant_id"],
                    "age": application["age"],
                    "income": application["income"],
                    "employment_type": application["employment_type"],
                    "credit_score": application["credit_score"],
                },
            )
            content = result.content[0].text if result.content else "{}"
            return json.loads(content) if isinstance(content, str) else content

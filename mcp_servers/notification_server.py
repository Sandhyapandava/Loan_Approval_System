"""MCP Server: NotificationSystem — port 8004"""

import uuid
from datetime import datetime, timezone
from fastmcp import FastMCP

mcp = FastMCP("NotificationSystem")


@mcp.tool()
def send_notification(
    applicant_id: str,
    decision: str,
    explanation: str,
) -> dict:
    """Log the loan decision and simulate sending a notification to the applicant."""

    case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now(timezone.utc).isoformat()

    decision_upper = decision.upper()

    if "APPROVED" in decision_upper:
        action_taken = "Loan application approved. Disbursement workflow initiated."
        notification_sent = (
            f"Dear Applicant {applicant_id}, congratulations! "
            f"Your loan application has been APPROVED. "
            f"Our team will contact you within 2 business days with next steps."
        )
    elif "REJECTED" in decision_upper or "REJECT" in decision_upper:
        action_taken = "Loan application rejected. Adverse action notice prepared."
        notification_sent = (
            f"Dear Applicant {applicant_id}, we regret to inform you that "
            f"your loan application has been DECLINED at this time. "
            f"You may request a detailed explanation or re-apply after 90 days."
        )
    else:
        action_taken = "Application flagged for manual underwriter review."
        notification_sent = (
            f"Dear Applicant {applicant_id}, your loan application is under "
            f"MANUAL REVIEW. An underwriter will contact you within 3-5 business days."
        )

    summary = (
        f"Case {case_id} | Decision: {decision} | "
        f"Applicant: {applicant_id} | {timestamp} | "
        f"Action: {action_taken}"
    )

    return {
        "action_taken": action_taken,
        "notification_sent": notification_sent,
        "case_id": case_id,
        "timestamp": timestamp,
        "summary": summary,
    }


if __name__ == "__main__":
    mcp.run(transport="sse", host="localhost", port=8004)

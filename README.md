# Agentic AI Loan Approval System

A multi-agent loan approval pipeline built on **LangGraph**, **MCP** (Model Context Protocol), **FastAPI**, and **Streamlit**, powered by **Claude**.

A loan application flows through four specialized agents — each agent talks to its own MCP server — and the final decision (Approve / Review / Reject) is returned with an LLM-generated explanation.

## Architecture

```
            ┌─────────────────────────┐
            │   Streamlit UI (8501)   │
            └───────────┬─────────────┘
                        │ HTTP
            ┌───────────▼─────────────┐
            │   FastAPI API (8000)    │
            └───────────┬─────────────┘
                        │
            ┌───────────▼─────────────┐
            │  LangGraph Orchestrator │
            └───────────┬─────────────┘
                        │
   ┌────────────────────┼────────────────────┬───────────────────┐
   ▼                    ▼                    ▼                   ▼
Applicant         Financial Risk        Loan Decision        Compliance
Profile Agent  →  Agent              →  Agent (+ Claude)  →  & Action Agent
   │                    │                    │                   │
   ▼                    ▼                    ▼                   ▼
MCP ApplicantDB   MCP RiskRulesDB     MCP DecisionSynthesis  MCP Notifications
   (8001)             (8002)               (8003)                (8004)
```

## Components

### Agents ([agents/](agents/))
| Agent | File | Role |
|---|---|---|
| Applicant Profile | [applicant_profile_agent.py](agents/applicant_profile_agent.py) | Income stability, employment risk, credit history summary |
| Financial Risk | [financial_risk_agent.py](agents/financial_risk_agent.py) | DTI ratio, credit risk level, anomaly detection |
| Loan Decision | [loan_decision_agent.py](agents/loan_decision_agent.py) | Synthesizes prior signals + uses Claude for explanation |
| Compliance & Action | [compliance_action_agent.py](agents/compliance_action_agent.py) | Records the decision and dispatches notifications |

### MCP Servers ([mcp_servers/](mcp_servers/))
| Server | Port | File |
|---|---|---|
| ApplicantDB | 8001 | [applicant_db_server.py](mcp_servers/applicant_db_server.py) |
| RiskRulesDB | 8002 | [risk_rules_server.py](mcp_servers/risk_rules_server.py) |
| DecisionSynthesis | 8003 | [decision_synthesis_server.py](mcp_servers/decision_synthesis_server.py) |
| NotificationSystem | 8004 | [notification_server.py](mcp_servers/notification_server.py) |

### Orchestration & API
- [orchestration/engine.py](orchestration/engine.py) — LangGraph state machine wiring the four agents sequentially.
- [api/main.py](api/main.py) — FastAPI service exposing `POST /loan/apply` and `GET /health`.
- [ui/app.py](ui/app.py) — Streamlit chatbot for submitting applications and viewing results.

## Requirements

- Python 3.12+
- An Anthropic API key
- Linux/macOS (the launcher uses `bash` and `lsof`)

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...
```

## Running

The [start.sh](start.sh) script boots all MCP servers, the FastAPI service, and the Streamlit UI:

```bash
./start.sh
```

Once running:
- Streamlit UI — http://localhost:8501
- FastAPI docs — http://localhost:8000/docs
- MCP servers — `http://localhost:8001..8004`

Press `Ctrl+C` to shut everything down cleanly.

## API Usage

```bash
curl -X POST http://localhost:8000/loan/apply \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP-001",
    "age": 32,
    "income": 85000,
    "employment_type": "salaried",
    "credit_score": 720,
    "loan_amount": 250000,
    "tenure_months": 60,
    "existing_liabilities": 800,
    "location": "Austin"
  }'
```

Response includes `applicant_profile`, `financial_risk`, `loan_decision` (with Claude-generated explanation), and `compliance_action` blocks.

### Application schema

| Field | Type | Constraints |
|---|---|---|
| `applicant_id` | string | required |
| `age` | int | 18–100 |
| `income` | float | > 0 |
| `employment_type` | string | salaried / self-employed / government / contract / unemployed |
| `credit_score` | int | 300–850 |
| `loan_amount` | float | > 0 |
| `tenure_months` | int | 1–360 |
| `existing_liabilities` | float | ≥ 0 (default 0) |
| `location` | string | optional |

## Project Structure

```
Loan_Approval_System/
├── agents/              # Four LangGraph agents (MCP clients)
├── mcp_servers/         # Four MCP servers exposing tools
├── orchestration/       # LangGraph workflow definition
├── api/                 # FastAPI service
├── ui/                  # Streamlit chatbot
├── requirements.txt
├── start.sh             # Boots the whole stack
└── README.md
```

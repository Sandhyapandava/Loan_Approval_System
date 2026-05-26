#!/usr/bin/env bash
# Starts all services for the Agentic AI Loan Approval System

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo "=== Agentic AI Loan Approval System ==="
echo ""

# Check for API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
  echo "[ERROR] ANTHROPIC_API_KEY environment variable is not set."
  echo "        Export it before running: export ANTHROPIC_API_KEY=sk-ant-..."
  exit 1
fi

# Kill any existing processes on our ports
for PORT in 8000 8001 8002 8003 8004; do
  PID=$(lsof -ti tcp:$PORT 2>/dev/null || true)
  if [ -n "$PID" ]; then
    echo "[INFO] Killing existing process on port $PORT (PID $PID)"
    kill -9 $PID 2>/dev/null || true
  fi
done

echo "[1/5] Starting MCP ApplicantDB server (port 8001)..."
python3 mcp_servers/applicant_db_server.py &
MCP1_PID=$!

echo "[2/5] Starting MCP RiskRulesDB server (port 8002)..."
python3 mcp_servers/risk_rules_server.py &
MCP2_PID=$!

echo "[3/5] Starting MCP DecisionSynthesis server (port 8003)..."
python3 mcp_servers/decision_synthesis_server.py &
MCP3_PID=$!

echo "[4/5] Starting MCP NotificationSystem server (port 8004)..."
python3 mcp_servers/notification_server.py &
MCP4_PID=$!

echo "      Waiting for MCP servers to bind..."
sleep 3

echo "[5/5] Starting FastAPI microservice (port 8000)..."
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload &
API_PID=$!

echo "      Waiting for FastAPI to start..."
sleep 3

echo ""
echo "=== All backend services running ==="
echo "  MCP ApplicantDB    : http://localhost:8001"
echo "  MCP RiskRulesDB    : http://localhost:8002"
echo "  MCP DecisionSynth  : http://localhost:8003"
echo "  MCP Notifications  : http://localhost:8004"
echo "  FastAPI API        : http://localhost:8000"
echo "  API Docs           : http://localhost:8000/docs"
echo ""
echo "[UI] Launching Streamlit chatbot at http://localhost:8501 ..."
echo "     (Press Ctrl+C to stop everything)"
echo ""

# Trap Ctrl+C to cleanly kill all background processes
cleanup() {
  echo ""
  echo "[INFO] Shutting down all services..."
  kill $MCP1_PID $MCP2_PID $MCP3_PID $MCP4_PID $API_PID 2>/dev/null || true
  exit 0
}
trap cleanup SIGINT SIGTERM

streamlit run ui/app.py --server.port 8501 --server.headless true

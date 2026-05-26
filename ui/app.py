"""Streamlit Chatbot UI — Loan Application Submission & Decision Display"""

import requests
import streamlit as st

API_URL = "http://localhost:8000/loan/apply"

st.set_page_config(
    page_title="AI Loan Approval System",
    page_icon="🏦",
    layout="wide",
)

# ── Dark theme CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Base */
  html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: #0f1117 !important;
    color: #e2e8f0 !important;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background-color: #1a1d2e !important;
    border-right: 1px solid #2d3148;
  }
  [data-testid="stSidebar"] * { color: #cbd5e1 !important; }
  [data-testid="stSidebar"] h1,
  [data-testid="stSidebar"] h2,
  [data-testid="stSidebar"] h3 {
    color: #a78bfa !important;
    font-weight: 700;
    letter-spacing: 0.02em;
  }

  /* Inputs */
  input, textarea, select,
  [data-testid="stTextInput"] input,
  [data-testid="stNumberInput"] input,
  [data-baseweb="select"] div {
    background-color: #1e2130 !important;
    color: #e2e8f0 !important;
    border: 1px solid #3b3f5c !important;
    border-radius: 8px !important;
  }
  input:focus, textarea:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,0.25) !important;
  }
  [data-baseweb="select"] * { color: #e2e8f0 !important; }

  /* Labels */
  label, .stSelectbox label, .stNumberInput label, .stTextInput label {
    color: #94a3b8 !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
  }

  /* Submit button */
  [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 1.2rem !important;
    transition: opacity 0.2s;
    width: 100% !important;
  }
  [data-testid="stFormSubmitButton"] button:hover { opacity: 0.88 !important; }

  /* Chat messages */
  [data-testid="stChatMessage"] {
    background-color: #1a1d2e !important;
    border: 1px solid #2d3148 !important;
    border-radius: 12px !important;
    padding: 1rem 1.2rem !important;
    margin-bottom: 0.75rem !important;
  }

  /* Headings */
  h1 { color: #a78bfa !important; font-weight: 800 !important; }
  h2, h3 { color: #818cf8 !important; font-weight: 700 !important; }

  /* Tables */
  table { width: 100%; border-collapse: collapse; }
  th {
    background-color: #1e2130 !important;
    color: #a78bfa !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.5rem 0.75rem;
    border-bottom: 1px solid #2d3148;
  }
  td {
    color: #cbd5e1 !important;
    padding: 0.45rem 0.75rem;
    border-bottom: 1px solid #1e2130;
    font-size: 0.9rem;
  }

  /* Spinner */
  [data-testid="stSpinner"] { color: #a78bfa !important; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: #0f1117; }
  ::-webkit-scrollbar-thumb { background: #3b3f5c; border-radius: 4px; }

  /* Divider */
  hr { border-color: #2d3148 !important; }

  /* Caption / small text */
  small, .stCaption, [data-testid="stCaptionContainer"] {
    color: #64748b !important;
  }

  /* Error */
  [data-testid="stAlert"] {
    background-color: #2d1a1a !important;
    border: 1px solid #7f1d1d !important;
    border-radius: 8px !important;
    color: #fca5a5 !important;
  }

  /* Main area padding */
  .main .block-container { padding: 2rem 2.5rem 2rem 2.5rem !important; }
</style>
""", unsafe_allow_html=True)

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="
  background: linear-gradient(135deg, #1a1d2e 0%, #16182b 100%);
  border: 1px solid #2d3148;
  border-radius: 14px;
  padding: 1.4rem 2rem;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 1rem;
">
  <div style="font-size: 2.4rem; line-height:1;">🏦</div>
  <div>
    <div style="font-size: 1.55rem; font-weight: 800; color: #a78bfa; letter-spacing: -0.01em;">
      AI Loan Approval System
    </div>
    <div style="font-size: 0.8rem; color: #64748b; margin-top: 2px; letter-spacing: 0.04em;">
      MULTI-AGENT · LANGGRAPH · CLAUDE SONNET 4.6 · FASTMCP
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"], unsafe_allow_html=True)

if not st.session_state.chat_history:
    st.markdown("""
<div style="
  text-align: center;
  padding: 3rem 1rem;
  color: #475569;
">
  <div style="font-size: 3rem; margin-bottom: 0.75rem;">💬</div>
  <div style="font-size: 1rem; font-weight: 600; color: #64748b;">
    Submit a loan application from the sidebar to begin.
  </div>
  <div style="font-size: 0.8rem; margin-top: 0.4rem; color: #334155;">
    The AI pipeline will evaluate profile, risk, and compliance — and explain the decision.
  </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar form ──────────────────────────────────────────────────────────────
st.sidebar.markdown("""
<div style="
  background: linear-gradient(135deg, #1e2130 0%, #16182b 100%);
  border: 1px solid #2d3148;
  border-radius: 10px;
  padding: 0.85rem 1rem 0.5rem 1rem;
  margin-bottom: 1rem;
">
  <div style="font-size: 1.05rem; font-weight: 700; color: #a78bfa;">Loan Application</div>
  <div style="font-size: 0.73rem; color: #475569; margin-top: 2px;">Fill in all fields and submit</div>
</div>
""", unsafe_allow_html=True)

with st.sidebar.form("loan_form"):
    applicant_id    = st.text_input("Applicant ID", value="APP001")
    col1, col2      = st.columns(2)
    age             = col1.number_input("Age", min_value=18, max_value=100, value=35)
    credit_score    = col2.number_input("Credit Score", min_value=300, max_value=850, value=720)
    income          = st.number_input("Annual Income ($)", min_value=1000.0, value=75000.0, step=1000.0)
    employment_type = st.selectbox("Employment Type",
                        ["salaried", "self-employed", "government", "contract", "unemployed"])
    loan_amount     = st.number_input("Loan Amount ($)", min_value=1000.0, value=50000.0, step=1000.0)
    col3, col4      = st.columns(2)
    tenure_months   = col3.selectbox("Tenure (mo)", [12,24,36,48,60,84,120,180,240,360], index=4)
    existing_liabilities = col4.number_input("Monthly Liabilities ($)", min_value=0.0, value=500.0, step=100.0)
    location        = st.text_input("Location", value="New York")
    submitted       = st.form_submit_button("Analyze Application", use_container_width=True)

# ── On submit ─────────────────────────────────────────────────────────────────
if submitted:
    payload = {
        "applicant_id": applicant_id,
        "age": age,
        "income": income,
        "employment_type": employment_type,
        "credit_score": credit_score,
        "loan_amount": loan_amount,
        "tenure_months": tenure_months,
        "existing_liabilities": existing_liabilities,
        "location": location,
    }

    user_msg = (
        f"**Loan Application — `{applicant_id}`**\n\n"
        f"| | |\n|---|---|\n"
        f"| Age | {age} |\n"
        f"| Income | ${income:,.0f} / yr |\n"
        f"| Employment | {employment_type.title()} |\n"
        f"| Credit Score | {credit_score} |\n"
        f"| Loan Amount | ${loan_amount:,.0f} |\n"
        f"| Tenure | {tenure_months} months |\n"
        f"| Monthly Liabilities | ${existing_liabilities:,.0f} |\n"
        f"| Location | {location} |"
    )
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    with st.chat_message("user"):
        st.markdown(user_msg)

    with st.chat_message("assistant"):
        with st.spinner("Running multi-agent analysis..."):
            try:
                response = requests.post(API_URL, json=payload, timeout=120)
                response.raise_for_status()
                data     = response.json()
                result   = data.get("result", {})

                decision   = result.get("loan_decision", {})
                profile    = result.get("applicant_profile", {})
                risk       = result.get("financial_risk", {})
                compliance = result.get("compliance_action", {})

                classification = decision.get("classification", "Unknown")
                risk_score     = decision.get("risk_score", "N/A")
                confidence     = decision.get("confidence", "N/A")
                explanation    = decision.get("explanation", "")
                key_factors    = decision.get("key_factors", [])

                if classification == "Approved":
                    badge_emoji = "✅"
                    accent      = "#22c55e"
                    bg          = "#052e16"
                    border      = "#166534"
                elif classification == "Rejected":
                    badge_emoji = "❌"
                    accent      = "#ef4444"
                    bg          = "#2d0a0a"
                    border      = "#7f1d1d"
                else:
                    badge_emoji = "🔍"
                    accent      = "#f59e0b"
                    bg          = "#1c1400"
                    border      = "#92400e"

                factors_html = "".join(
                    f'<div style="display:flex;align-items:flex-start;gap:0.5rem;margin-bottom:0.35rem;">'
                    f'<span style="color:{accent};margin-top:2px;">▸</span>'
                    f'<span style="color:#cbd5e1;font-size:0.88rem;">{f}</span></div>'
                    for f in key_factors
                )

                assistant_msg = f"""
<div style="
  background:{bg};
  border:1px solid {border};
  border-radius:14px;
  padding:1.2rem 1.5rem;
  margin-bottom:1rem;
">
  <div style="display:flex;align-items:center;gap:0.75rem;margin-bottom:0.9rem;">
    <span style="font-size:1.8rem;">{badge_emoji}</span>
    <div>
      <div style="font-size:1.25rem;font-weight:800;color:{accent};">
        {classification}
      </div>
      <div style="font-size:0.75rem;color:#64748b;letter-spacing:0.05em;">LOAN DECISION</div>
    </div>
    <div style="margin-left:auto;text-align:right;">
      <div style="font-size:1.6rem;font-weight:800;color:{accent};">{risk_score}<span style="font-size:0.9rem;color:#64748b;">/100</span></div>
      <div style="font-size:0.7rem;color:#64748b;letter-spacing:0.05em;">RISK SCORE</div>
    </div>
  </div>
  <div style="display:flex;gap:1.5rem;font-size:0.82rem;color:#94a3b8;border-top:1px solid {border};padding-top:0.75rem;">
    <span>Confidence: <strong style="color:#e2e8f0;">{confidence}</strong></span>
    <span>Case: <strong style="color:#e2e8f0;">{compliance.get('case_id','N/A')}</strong></span>
    <span>Applicant: <strong style="color:#e2e8f0;">{applicant_id}</strong></span>
  </div>
</div>

<div style="margin-bottom:1rem;">
  <div style="font-size:0.7rem;color:#64748b;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.4rem;">
    AI Explanation
  </div>
  <div style="background:#1a1d2e;border:1px solid #2d3148;border-radius:10px;padding:1rem 1.2rem;
              color:#cbd5e1;font-size:0.9rem;line-height:1.65;">
    {explanation}
  </div>
</div>

<div style="margin-bottom:1rem;">
  <div style="font-size:0.7rem;color:#64748b;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.5rem;">
    Key Decision Factors
  </div>
  {factors_html}
</div>

<div style="display:grid;grid-template-columns:1fr 1fr;gap:0.75rem;margin-bottom:1rem;">

  <div style="background:#1a1d2e;border:1px solid #2d3148;border-radius:10px;padding:0.9rem 1rem;">
    <div style="font-size:0.68rem;color:#7c3aed;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.6rem;">
      Applicant Profile
    </div>
    <div style="font-size:0.83rem;color:#94a3b8;margin-bottom:0.3rem;">
      Income Stability: <strong style="color:#e2e8f0;">{profile.get('income_stability_score','N/A')}/100</strong>
    </div>
    <div style="font-size:0.83rem;color:#94a3b8;margin-bottom:0.3rem;">
      Employment Risk: <strong style="color:#e2e8f0;">{profile.get('employment_risk','N/A')}</strong>
    </div>
    <div style="font-size:0.8rem;color:#64748b;margin-top:0.4rem;line-height:1.4;">
      {profile.get('credit_history_summary','N/A')}
    </div>
  </div>

  <div style="background:#1a1d2e;border:1px solid #2d3148;border-radius:10px;padding:0.9rem 1rem;">
    <div style="font-size:0.68rem;color:#4f46e5;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.6rem;">
      Financial Risk
    </div>
    <div style="font-size:0.83rem;color:#94a3b8;margin-bottom:0.3rem;">
      DTI Ratio: <strong style="color:#e2e8f0;">{risk.get('debt_to_income_ratio','N/A')}%</strong>
    </div>
    <div style="font-size:0.83rem;color:#94a3b8;margin-bottom:0.3rem;">
      Credit Risk: <strong style="color:#e2e8f0;">{risk.get('credit_risk_level','N/A')}</strong>
    </div>
    <div style="font-size:0.83rem;color:#94a3b8;">
      Loan Amount Risk: <strong style="color:#e2e8f0;">{risk.get('loan_amount_risk','N/A')}</strong>
    </div>
  </div>

</div>

<div style="background:#1a1d2e;border:1px solid #2d3148;border-radius:10px;padding:0.9rem 1rem;">
  <div style="font-size:0.68rem;color:#0ea5e9;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:0.5rem;">
    Compliance & Notification
  </div>
  <div style="font-size:0.83rem;color:#94a3b8;margin-bottom:0.3rem;">
    {compliance.get('action_taken','N/A')}
  </div>
  <div style="font-size:0.8rem;color:#64748b;font-style:italic;line-height:1.45;">
    {compliance.get('notification_sent','')}
  </div>
</div>
"""
                st.markdown(assistant_msg, unsafe_allow_html=True)
                st.session_state.chat_history.append({"role": "assistant", "content": assistant_msg})

            except requests.exceptions.ConnectionError:
                err = "**Error:** Cannot connect to the API server. Make sure all services are running."
                st.error(err)
                st.session_state.chat_history.append({"role": "assistant", "content": err})
            except Exception as e:
                err = f"**Error:** {e}"
                st.error(err)
                st.session_state.chat_history.append({"role": "assistant", "content": err})

# ── Sidebar footer ────────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:0.72rem;color:#475569;text-align:center;line-height:1.7;">
  Anthropic Claude Sonnet 4.6<br>
  LangGraph · FastMCP · FastAPI · Streamlit
</div>
""", unsafe_allow_html=True)

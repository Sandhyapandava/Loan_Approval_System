"""FastAPI Microservice — loan application REST endpoint (port 8000)"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from orchestration.engine import process_loan_application

app = FastAPI(
    title="Loan Approval API",
    description="Agentic AI Loan Approval System — Multi-Agent Pipeline",
    version="1.0.0",
)


class LoanApplication(BaseModel):
    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age (18–100)")
    income: float = Field(..., gt=0, description="Annual income in USD")
    employment_type: str = Field(..., description="salaried / self-employed / government / contract / unemployed")
    credit_score: int = Field(..., ge=300, le=850, description="FICO credit score (300–850)")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount in USD")
    tenure_months: int = Field(..., ge=1, le=360, description="Loan tenure in months")
    existing_liabilities: float = Field(default=0.0, ge=0, description="Monthly existing liability payments")
    location: str = Field(default="Unknown", description="Applicant location / city")


@app.get("/health")
def health():
    return {"status": "ok", "service": "Loan Approval API"}


@app.post("/loan/apply")
def apply_for_loan(application: LoanApplication):
    """Submit a loan application for AI-powered evaluation."""
    try:
        app_dict = application.model_dump()
        result = process_loan_application(app_dict)
        return {
            "status": "success",
            "applicant_id": application.applicant_id,
            "result": result,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

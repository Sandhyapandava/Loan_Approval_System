"""LangGraph Orchestration Engine — coordinates the 4 loan evaluation agents."""

import asyncio
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

from agents import applicant_profile_agent, financial_risk_agent, loan_decision_agent, compliance_action_agent


class LoanState(TypedDict):
    application: dict[str, Any]
    applicant_result: dict[str, Any]
    risk_result: dict[str, Any]
    decision_result: dict[str, Any]
    compliance_result: dict[str, Any]


# --- Node functions (sync wrappers around async agents) ---

def applicant_profile_node(state: LoanState) -> LoanState:
    result = asyncio.run(applicant_profile_agent.run(state["application"]))
    return {**state, "applicant_result": result}


def financial_risk_node(state: LoanState) -> LoanState:
    result = asyncio.run(financial_risk_agent.run(state["application"]))
    return {**state, "risk_result": result}


def loan_decision_node(state: LoanState) -> LoanState:
    result = asyncio.run(
        loan_decision_agent.run(
            state["application"],
            state["applicant_result"],
            state["risk_result"],
        )
    )
    return {**state, "decision_result": result}


def compliance_action_node(state: LoanState) -> LoanState:
    result = asyncio.run(
        compliance_action_agent.run(state["application"], state["decision_result"])
    )
    return {**state, "compliance_result": result}


# --- Build the graph ---

def build_graph():
    workflow = StateGraph(LoanState)

    workflow.add_node("applicant_profile", applicant_profile_node)
    workflow.add_node("financial_risk", financial_risk_node)
    workflow.add_node("loan_decision", loan_decision_node)
    workflow.add_node("compliance_action", compliance_action_node)

    workflow.set_entry_point("applicant_profile")
    workflow.add_edge("applicant_profile", "financial_risk")
    workflow.add_edge("financial_risk", "loan_decision")
    workflow.add_edge("loan_decision", "compliance_action")
    workflow.add_edge("compliance_action", END)

    return workflow.compile()


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def process_loan_application(application: dict) -> dict:
    """Entry point: run the full agent pipeline and return the final state."""
    graph = get_graph()
    initial_state: LoanState = {
        "application": application,
        "applicant_result": {},
        "risk_result": {},
        "decision_result": {},
        "compliance_result": {},
    }
    final_state = graph.invoke(initial_state)
    return {
        "applicant_profile": final_state["applicant_result"],
        "financial_risk": final_state["risk_result"],
        "loan_decision": final_state["decision_result"],
        "compliance_action": final_state["compliance_result"],
    }

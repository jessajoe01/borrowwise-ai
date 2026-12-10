from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.modules.assessments.policy import evaluate_policy
from app.modules.loans.affordability import calculate_affordability
from app.modules.loans.finance_engine import calculate_loan, compare_scenarios
from app.modules.loans.service import get_repayment_summary
from app.shared.schemas.contracts import ProfileSnapshot


class AssessmentState(TypedDict, total=False):
    db: Session
    user_id: int
    proposal: dict
    profile: dict
    repayment_summary: dict
    loan_calculation: dict
    affordability: dict
    findings: list[dict]
    scenarios: list[dict]
    audit_events: list[dict]
    overall_assessment: str


def add_event(state: AssessmentState, actor: str, details: dict) -> list[dict]:
    return state.get("audit_events", []) + [{
        "event_type": "agent_completed",
        "actor": actor,
        "details": details,
    }]


# Agent 1: Financial health
def financial_health_agent(state: AssessmentState) -> dict:
    # Import at runtime because Member 1's implementation is being developed
    # independently. This is the shared function agreed in API_CONTRACT.md.
    from app.modules.profile.service import get_profile_snapshot

    profile = get_profile_snapshot(state["db"], state["user_id"])
    profile_data = profile.model_dump(mode="json")

    surplus = (
        profile.monthly_income
        - profile.monthly_expenses
        - profile.monthly_existing_emi
    )

    findings = [{
        "category": "financial_health",
        "severity": "info",
        "description": "Calculated monthly surplus from the saved profile.",
        "metric_name": "monthly_surplus_before",
        "metric_value": str(round(surplus, 2)),
        "threshold": None,
        "source_ref": "profile_snapshot",
        "suggested_action": (
            "Check that income, living expenses and existing EMIs are up to date."
        ),
    }]

    if profile.monthly_income <= 0:
        findings.append({
            "category": "data_quality",
            "severity": "warning",
            "description": (
                "Recorded monthly income is zero. Income-based ratios "
                "cannot be interpreted reliably."
            ),
            "metric_name": "monthly_income",
            "metric_value": str(profile.monthly_income),
            "threshold": "Greater than 0 INR for income-based ratios",
            "source_ref": "profile_snapshot.monthly_income",
            "suggested_action": "Check the recorded monthly income.",
        })

    return {
        "profile": profile_data,
        "findings": state.get("findings", []) + findings,
        "audit_events": add_event(
            state, "financial_health_agent",
            {"profile_snapshot_loaded": True},
        ),
    }


# Agent 2: Borrowing behaviour
def borrowing_behaviour_agent(state: AssessmentState) -> dict:
    summary = get_repayment_summary(state["db"], state["user_id"])
    data = summary.model_dump(mode="json")
    findings = list(state.get("findings", []))

    if data["history_status"] == "none_recorded":
        findings.append({
            "category": "repayment_history",
            "severity": "info",
            "description": (
                "There are no judged repayment installments in the recorded "
                "history. This is unknown, not evidence of good or bad behaviour."
            ),
            "metric_name": "on_time_percentage",
            "metric_value": None,
            "threshold": None,
            "source_ref": "repayment_summary.history_status",
            "suggested_action": (
                "Add repayment records if you want this part of the assessment "
                "to reflect your borrowing history."
            ),
        })
    else:
        findings.append({
            "category": "repayment_history",
            "severity": "info",
            "description": (
                "The report includes the recorded repayment history. "
                "It should be interpreted alongside the full financial picture."
            ),
            "metric_name": "on_time_percentage",
            "metric_value": str(data.get("on_time_percentage")),
            "threshold": None,
            "source_ref": "repayment_summary",
            "suggested_action": (
                "Check that recorded installments and outstanding balances "
                "are complete and accurate."
            ),
        })

    if data.get("loans_with_unknown_balance", 0) > 0:
        findings.append({
            "category": "data_quality",
            "severity": "info",
            "description": (
                "At least one active or defaulted loan has an unknown "
                "outstanding balance."
            ),
            "metric_name": "loans_with_unknown_balance",
            "metric_value": str(data["loans_with_unknown_balance"]),
            "threshold": "0 unknown balances for a complete balance total",
            "source_ref": "repayment_summary.loans_with_unknown_balance",
            "suggested_action": "Update the balance if you know the current amount.",
        })

    return {
        "repayment_summary": data,
        "findings": findings,
        "audit_events": add_event(
            state, "borrowing_behaviour_agent",
            {"history_status": data["history_status"]},
        ),
    }


# Agent 3: Affordability
def affordability_agent(state: AssessmentState) -> dict:
    profile = ProfileSnapshot.model_validate(state["profile"])
    proposal = state["proposal"]

    loan = calculate_loan(
        principal=proposal["principal"],
        annual_interest_rate=proposal["annual_interest_rate"],
        tenure_months=proposal["tenure_months"],
        processing_fee=proposal.get("processing_fee", 0),
    )
    impact = calculate_affordability(profile, loan.monthly_emi)

    loan_data = loan.model_dump(mode="json")
    impact_data = impact.model_dump(mode="json")
    findings = list(state.get("findings", []))

    findings.append({
        "category": "proposed_loan",
        "severity": "info",
        "description": (
            "The proposed loan's repayment figures were calculated by "
            "the deterministic finance engine."
        ),
        "metric_name": "monthly_emi",
        "metric_value": str(loan.monthly_emi),
        "threshold": None,
        "source_ref": "loans.finance_engine.calculate_loan",
        "suggested_action": (
            "Review total repayment and interest, not only the monthly EMI."
        ),
    })

    return {
        "loan_calculation": loan_data,
        "affordability": impact_data,
        "findings": findings,
        "audit_events": add_event(
            state, "affordability_agent",
            {
                "finance_engine": "calculate_loan",
                "affordability_function": "calculate_affordability",
                "monthly_emi": loan.monthly_emi,
            },
        ),
    }


# Agent 4: Scenario planning
def scenario_planning_agent(state: AssessmentState) -> dict:
    proposal = state["proposal"]
    profile = ProfileSnapshot.model_validate(state["profile"])

    lower_amount = round(proposal["principal"] * 0.8, 2)
    scenarios_to_calculate = [{
        "principal": lower_amount,
        "annual_interest_rate": proposal["annual_interest_rate"],
        "tenure_months": proposal["tenure_months"],
        "processing_fee": proposal.get("processing_fee", 0),
    }]

    # Offer a longer-tenure alternative where the input allows it.
    longer_tenure = min(proposal["tenure_months"] + 12, 480)
    if longer_tenure > proposal["tenure_months"]:
        scenarios_to_calculate.append({
            "principal": proposal["principal"],
            "annual_interest_rate": proposal["annual_interest_rate"],
            "tenure_months": longer_tenure,
            "processing_fee": proposal.get("processing_fee", 0),
        })

    calculations = compare_scenarios(scenarios_to_calculate)
    alternatives = []

    for index, calculation in enumerate(calculations):
        impact = calculate_affordability(profile, calculation.monthly_emi)
        alternatives.append({
            "label": (
                "20% lower principal"
                if index == 0 else "12 months longer tenure"
            ),
            "loan": calculation.model_dump(mode="json"),
            "affordability": impact.model_dump(mode="json"),
        })

    findings = list(state.get("findings", []))
    findings.append({
        "category": "scenario_planning",
        "severity": "info",
        "description": (
            "Alternative borrowing scenarios were calculated for comparison. "
            "A lower EMI may increase total interest when tenure is extended."
        ),
        "metric_name": "alternative_scenarios",
        "metric_value": str(len(alternatives)),
        "threshold": None,
        "source_ref": "loans.finance_engine.compare_scenarios",
        "suggested_action": (
            "Compare monthly affordability, total interest and total repayment "
            "together."
        ),
    })

    return {
        "scenarios": alternatives,
        "findings": findings,
        "audit_events": add_event(
            state, "scenario_planning_agent",
            {"alternatives_calculated": len(alternatives)},
        ),
    }


# Apply explicit policy checks only after metrics have been calculated.
def policy_agent(state: AssessmentState) -> dict:
    policy_findings = evaluate_policy(state["affordability"])
    return {
        "findings": list(state.get("findings", [])) + policy_findings,
        "audit_events": add_event(
            state, "assessment_policy",
            {"policy_version": "1.0", "policy_findings": len(policy_findings)},
        ),
    }


# Agent 5: Explainability and audit
def explainability_audit_agent(state: AssessmentState) -> dict:
    impact = state["affordability"]
    repayment = state["repayment_summary"]
    proposal = state["loan_calculation"]

    surplus = impact.get("monthly_surplus_after")
    uncertainty = list(impact.get("missing_information", []))

    if repayment["history_status"] == "none_recorded":
        uncertainty.append(
            "No judged repayment history was available; behaviour is unknown."
        )

    if surplus is not None and surplus < 0:
        summary = (
            "Review recommended: the estimated monthly budget becomes negative "
            "with the proposed EMI. Compare a smaller loan or postpone borrowing."
        )
    elif uncertainty:
        summary = (
            "Review recommended: some information is missing or unknown. "
            "Read the evidence and limitations before making a decision."
        )
    else:
        summary = (
            "Assessment completed. Review the monthly budget, total repayment, "
            "recorded history and alternative scenarios before deciding."
        )

    return {
        "overall_assessment": summary,
        "findings": state.get("findings", []),
        "audit_events": add_event(
            state,
            "explainability_audit_agent",
            {
                "finding_count": len(state.get("findings", [])),
                "uncertainty": uncertainty,
                "monthly_emi": proposal["monthly_emi"],
            },
        ),
    }


def build_assessment_graph():
    graph = StateGraph(AssessmentState)

    graph.add_node("financial_health", financial_health_agent)
    graph.add_node("borrowing_behaviour", borrowing_behaviour_agent)
    graph.add_node("affordability", affordability_agent)
    graph.add_node("scenario_planning", scenario_planning_agent)
    graph.add_node("policy", policy_agent)
    graph.add_node("explainability_audit", explainability_audit_agent)

    graph.add_edge(START, "financial_health")
    graph.add_edge("financial_health", "borrowing_behaviour")
    graph.add_edge("borrowing_behaviour", "affordability")
    graph.add_edge("affordability", "scenario_planning")
    graph.add_edge("scenario_planning", "policy")
    graph.add_edge("policy", "explainability_audit")
    graph.add_edge("explainability_audit", END)

    return graph.compile()


assessment_graph = build_assessment_graph()
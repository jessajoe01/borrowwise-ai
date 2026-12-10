import hashlib
import json
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.assessments.graph import assessment_graph
from app.modules.assessments.models import Assessment, AssessmentFinding, AuditLog
from app.modules.assessments.policy import POLICY_VERSION
from app.modules.assessments.schemas import AssessmentCreate, ScenarioRequest
from app.modules.loans.finance_engine import compare_scenarios


def _json_safe(value):
    return json.loads(json.dumps(value, default=str, sort_keys=True))


def _audit(
    db: Session,
    assessment_id: int,
    event_type: str,
    actor: str,
    details: dict,
):
    db.add(AuditLog(
        assessment_id=assessment_id,
        event_type=event_type,
        actor=actor,
        details=_json_safe(details),
    ))


def get_owned_assessment(
    db: Session, user_id: int, assessment_id: int
) -> Assessment:
    assessment = db.scalar(
        select(Assessment).where(
            Assessment.id == assessment_id,
            Assessment.user_id == user_id,
        )
    )
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    return assessment


def create_assessment(
    db: Session,
    user_id: int,
    request: AssessmentCreate,
) -> Assessment:
    proposal = request.proposal.model_dump()

    assessment = Assessment(
        user_id=user_id,
        status="running",
        policy_version=POLICY_VERSION,
        input_snapshot={"proposal": proposal},
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    _audit(
        db, assessment.id, "assessment_started", "system",
        {"policy_version": POLICY_VERSION},
    )
    db.commit()

    try:
        result = assessment_graph.invoke({
            "db": db,
            "user_id": user_id,
            "proposal": proposal,
            "findings": [],
            "audit_events": [],
        })

        snapshot = {
            "proposal": proposal,
            "profile": result["profile"],
            "repayment_summary": result["repayment_summary"],
            "loan_calculation": result["loan_calculation"],
            "affordability": result["affordability"],
            "alternative_scenarios": result["scenarios"],
            "missing_information": result["affordability"].get(
                "missing_information", []
            ),
        }

        stable_json = json.dumps(
            snapshot, sort_keys=True, separators=(",", ":"), default=str
        )
        assessment.input_snapshot = _json_safe(snapshot)
        assessment.snapshot_hash = hashlib.sha256(
            stable_json.encode("utf-8")
        ).hexdigest()
        assessment.overall_assessment = result["overall_assessment"]
        assessment.status = "completed"
        assessment.completed_at = datetime.now(timezone.utc)

        for finding in result["findings"]:
            db.add(AssessmentFinding(
                assessment_id=assessment.id,
                category=finding["category"],
                severity=finding["severity"],
                description=finding["description"],
                metric_name=finding.get("metric_name"),
                metric_value=finding.get("metric_value"),
                threshold=finding.get("threshold"),
                source_ref=finding.get("source_ref"),
                suggested_action=finding.get("suggested_action"),
            ))

        for event in result["audit_events"]:
            _audit(
                db,
                assessment.id,
                event["event_type"],
                event["actor"],
                event["details"],
            )

        _audit(
            db, assessment.id, "assessment_completed", "system",
            {
                "finding_count": len(result["findings"]),
                "snapshot_hash": assessment.snapshot_hash,
                "policy_version": POLICY_VERSION,
            },
        )

        db.commit()
        db.refresh(assessment)
        return assessment

    except Exception as exc:
        db.rollback()

        failed = db.get(Assessment, assessment.id)
        if failed is not None:
            failed.status = "failed"
            failed.completed_at = datetime.now(timezone.utc)
            _audit(
                db, failed.id, "assessment_failed", "system",
                {"error_type": type(exc).__name__},
            )
            db.commit()

        if isinstance(exc, HTTPException):
            raise

        # Keep unexpected internal exception details out of the API response.
        raise HTTPException(
            status_code=503,
            detail=(
                "Assessment could not run. Check that the profile module "
                "and required loan services are implemented and available."
            ),
        ) from exc


def list_assessments(db: Session, user_id: int) -> list[Assessment]:
    return list(db.scalars(
        select(Assessment)
        .where(Assessment.user_id == user_id)
        .order_by(Assessment.created_at.desc())
    ))


def get_findings(
    db: Session, user_id: int, assessment_id: int
) -> list[AssessmentFinding]:
    assessment = get_owned_assessment(db, user_id, assessment_id)
    return list(db.scalars(
        select(AssessmentFinding)
        .where(AssessmentFinding.assessment_id == assessment.id)
        .order_by(AssessmentFinding.id)
    ))


def get_audit_events(
    db: Session, user_id: int, assessment_id: int
) -> list[AuditLog]:
    assessment = get_owned_assessment(db, user_id, assessment_id)
    return list(db.scalars(
        select(AuditLog)
        .where(AuditLog.assessment_id == assessment.id)
        .order_by(AuditLog.id)
    ))


def add_scenarios(
    db: Session,
    user_id: int,
    assessment_id: int,
    request: ScenarioRequest,
) -> dict:
    assessment = get_owned_assessment(db, user_id, assessment_id)

    if assessment.status != "completed":
        raise HTTPException(
            status_code=409,
            detail="Scenarios can only be added to a completed assessment.",
        )

    scenario_inputs = [
        scenario.model_dump(exclude={"label"})
        for scenario in request.scenarios
    ]

    try:
        calculations = compare_scenarios(scenario_inputs)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    profile_data = assessment.input_snapshot.get("profile")
    if not profile_data:
        raise HTTPException(
            status_code=409,
            detail="The saved assessment has no profile snapshot.",
        )

    from app.modules.loans.affordability import calculate_affordability
    from app.shared.schemas.contracts import ProfileSnapshot

    profile = ProfileSnapshot.model_validate(profile_data)
    results = []

    for item, calculation in zip(request.scenarios, calculations):
        impact = calculate_affordability(profile, calculation.monthly_emi)
        results.append({
            "label": item.label,
            "loan": calculation.model_dump(mode="json"),
            "affordability": impact.model_dump(mode="json"),
        })

    # Scenario results are persisted as an append-only audit event.
    _audit(
        db, assessment.id, "additional_scenarios_calculated", "user",
        {"scenarios": results},
    )
    db.commit()

    return {"assessment_id": assessment.id, "scenarios": results}

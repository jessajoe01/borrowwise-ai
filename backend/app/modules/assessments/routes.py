from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.connection import get_db
from app.modules.assessments import service
from app.modules.assessments.schemas import (
    AssessmentCreate,
    AssessmentOut,
    AuditEventOut,
    FindingOut,
    ScenarioRequest,
)
from app.modules.profile.models import User

router = APIRouter(prefix="/assessments", tags=["Assessments"])


@router.get("/ping")
def ping():
    return {"module": "assessments", "status": "ready"}


@router.post("", response_model=AssessmentOut, status_code=201)
def create_assessment(
    request: AssessmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.create_assessment(db, current_user.id, request)


@router.get("", response_model=list[AssessmentOut])
def list_assessments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.list_assessments(db, current_user.id)


@router.get("/{assessment_id}", response_model=AssessmentOut)
def get_assessment(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.get_owned_assessment(db, current_user.id, assessment_id)


@router.get("/{assessment_id}/findings", response_model=list[FindingOut])
def get_findings(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.get_findings(db, current_user.id, assessment_id)


@router.get("/{assessment_id}/audit", response_model=list[AuditEventOut])
def get_audit(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.get_audit_events(db, current_user.id, assessment_id)


@router.post("/{assessment_id}/scenarios")
def create_scenarios(
    assessment_id: int,
    request: ScenarioRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return service.add_scenarios(db, current_user.id, assessment_id, request)


@router.get("/{assessment_id}/status")
def get_status(
    assessment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    assessment = service.get_owned_assessment(db, current_user.id, assessment_id)
    return {
        "assessment_id": assessment.id,
        "status": assessment.status,
        "created_at": assessment.created_at,
        "completed_at": assessment.completed_at,
    }


from pydantic import BaseModel, Field
from datetime import datetime

from app.modules.loans.schemas import LoanProposal, ScenarioInput


class AssessmentCreate(BaseModel):
    proposal: LoanProposal


class ScenarioRequest(BaseModel):
    scenarios: list[ScenarioInput] = Field(min_length=1, max_length=5)
class AssessmentOut(BaseModel):
    id: int
    status: str
    input_snapshot: dict
    snapshot_hash: str
    policy_version: str
    overall_assessment: str | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
class AuditEventOut(BaseModel):
    id: int
    event_type: str
    actor: str
    details: dict
    created_at: datetime

    model_config = {"from_attributes": True}


class FindingOut(BaseModel):
    id: int
    category: str
    severity: str
    description: str
    metric_name: str | None
    metric_value: str | None
    threshold: str | None
    source_ref: str | None
    suggested_action: str | None

    model_config = {"from_attributes": True}
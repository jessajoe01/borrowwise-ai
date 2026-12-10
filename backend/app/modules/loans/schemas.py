from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field
from app.shared.schemas.contracts import ProfileSnapshot

class LoanProposal(BaseModel):
    principal: float = Field(gt=0, le=100_000_000)
    annual_interest_rate: float = Field(ge=0, le=100)
    tenure_months: int = Field(ge=1, le=480)
    processing_fee: float = Field(default=0, ge=0, le=10_000_000)


class AssessmentCreate(BaseModel):
    proposal: LoanProposal


class ScenarioInput(LoanProposal):
    label: str = Field(default="Alternative", max_length=80)


class ScenarioRequest(BaseModel):
    scenarios: list[ScenarioInput] = Field(min_length=1, max_length=5)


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
class LoanInput(LoanProposal):
    label: str = Field(default="Alternative", max_length=80)     
    processing_fee: float | None = Field(default=None, ge=0, le=10_000_000)
class SimulateRequest(LoanInput):
    financial_context: ProfileSnapshot | None = None

class CompareRequest(BaseModel):
    scenarios: list[LoanInput] = Field(min_length=1, max_length=5)
    financial_context: ProfileSnapshot | None = None

class SimulationResult(BaseModel):
    label: str
    loan: object
    total_borrowing_cost: float
    affordability: object
    notes: list[str]


class ComparisonResult(BaseModel):
    results: list[SimulationResult]
    lowest_emi_index: int
    lowest_total_cost_index: int
    highest_surplus_index: int | None

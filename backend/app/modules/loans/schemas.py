from pydantic import BaseModel, Field

from app.modules.loans.finance_engine import MAX_ANNUAL_RATE, MAX_TENURE_MONTHS
from app.shared.schemas.contracts import (
    AffordabilityImpact,
    LoanCalculation,
    ProfileSnapshot,
)


class LoanInput(BaseModel):
    label: str | None = Field(default=None, max_length=60)
    principal: float = Field(gt=0)
    annual_interest_rate: float = Field(ge=0, le=MAX_ANNUAL_RATE)
    tenure_months: int = Field(gt=0, le=MAX_TENURE_MONTHS)
    # None means "not entered". 0 means "the user says there is no fee".
    processing_fee: float | None = Field(default=None, ge=0)


class SimulateRequest(LoanInput):
    financial_context: ProfileSnapshot | None = None


class CompareRequest(BaseModel):
    scenarios: list[LoanInput] = Field(min_length=1, max_length=5)
    financial_context: ProfileSnapshot | None = None


class SimulationResult(BaseModel):
    label: str | None = None
    loan: LoanCalculation
    # total_interest + processing_fee
    total_borrowing_cost: float
    affordability: AffordabilityImpact | None = None
    notes: list[str] = Field(default_factory=list)


class ComparisonResult(BaseModel):
    results: list[SimulationResult]
    lowest_emi_index: int
    lowest_total_cost_index: int
    # None when no financial context was given
    highest_surplus_index: int | None = None
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.loans.finance_engine import MAX_ANNUAL_RATE, MAX_TENURE_MONTHS

LoanStatus = Literal["active", "closed", "defaulted"]
BalanceSource = Literal["entered", "estimated", "closed", "unknown"]


class LoanIn(BaseModel):
    """What the user sends to add a loan or to replace one (PUT)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    purpose: str | None = Field(default=None, max_length=200)
    principal: float = Field(gt=0)
    annual_interest_rate: float = Field(ge=0, le=MAX_ANNUAL_RATE)
    tenure_months: int = Field(gt=0, le=MAX_TENURE_MONTHS)
    # Leave blank and we calculate it (and mark it as calculated)
    emi_amount: float | None = Field(default=None, gt=0)
    start_date: date
    # Leave blank and we work it out from the start date and tenure
    end_date: date | None = None
    # Leave blank if unknown. Closed loans are stored as 0.
    outstanding_balance: float | None = Field(default=None, ge=0)
    status: LoanStatus = "active"

    @model_validator(mode="after")
    def check_consistency(self):
        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("The end date cannot be before the start date.")
        if self.status == "closed" and self.outstanding_balance not in (None, 0):
            raise ValueError("A closed loan cannot have an outstanding balance.")
        return self


class LoanOut(BaseModel):
    """What the API returns for a saved loan."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    purpose: str | None
    principal: float
    annual_interest_rate: float
    tenure_months: int
    emi_amount: float
    start_date: date
    end_date: date | None
    # Only what the user entered (None if they did not)
    outstanding_balance: float | None
    status: LoanStatus
    emi_is_calculated: bool
    end_date_is_calculated: bool
    created_at: datetime

    # What to SHOW as "still owed", and where it came from
    effective_outstanding_balance: float | None
    balance_source: BalanceSource
    # Installments with money paid, and the total paid, behind an estimate
    recorded_payments_count: int
    recorded_payments_total: float
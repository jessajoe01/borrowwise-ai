"""
Shared data contracts (schema version 1.0).

These shapes cross module boundaries, so they live here and nowhere else:
  - ProfileSnapshot   -> produced by Member 1 (profile module)
  - LoanCalculation   -> produced by Member 2 (loans / finance engine)
  - RepaymentSummary  -> produced by Member 2 (loans module)
Member 3 (assessments) consumes all three.

Money: INR, plain numbers rounded to 2 decimals.
Rates: percentages (12 means 12% a year).
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0"


class ProfileSnapshot(BaseModel):
    monthly_income: float = Field(ge=0)
    # Living costs only. Loan EMIs are NOT included here.
    monthly_expenses: float = Field(ge=0)
    monthly_existing_emi: float = Field(ge=0)
    total_savings: float = Field(ge=0)
    # None means "the user has not told us". Never guess it.
    essential_monthly_expenses: float | None = Field(default=None, ge=0)
    as_of: date | None = None


class LoanCalculation(BaseModel):
    principal: float = Field(gt=0)
    annual_interest_rate: float = Field(ge=0)
    tenure_months: int = Field(gt=0)
    processing_fee: float = Field(default=0, ge=0)
    monthly_emi: float
    total_repayment: float
    total_interest: float


class RepaymentSummary(BaseModel):
    # "none_recorded" means unknown. It is NOT good or bad behaviour.
    history_status: Literal["none_recorded", "available"]
    total_loans: int = 0
    active_loans: int = 0
    closed_loans: int = 0
    defaulted_loans: int = 0
    total_installments_recorded: int = 0
    on_time_installments: int = 0
    delayed_installments: int = 0
    # None when there are no installments to measure
    on_time_percentage: float | None = None
    total_overdue_amount: float = 0
    total_outstanding_balance: float = 0
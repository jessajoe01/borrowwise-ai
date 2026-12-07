"""
Shared data contracts (schema version 1.0).

These shapes cross module boundaries, so they live here and nowhere else:
  - ProfileSnapshot    -> produced by Member 1 (profile module)
  - LoanCalculation    -> produced by Member 2 (loans / finance engine)
  - RepaymentSummary   -> produced by Member 2 (loans module)
  - AffordabilityImpact-> produced by Member 2 (loans module)
Member 3 (assessments) consumes all of them.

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


class AffordabilityImpact(BaseModel):
    """
    How a proposed EMI changes a user's monthly position.
    Numbers only. It never says "approved" or "risky".
    """

    monthly_surplus_before: float
    monthly_surplus_after: float
    # Percentages are None when they cannot be calculated (e.g. income is zero)
    emi_to_income_percent: float | None = None
    debt_to_income_before_percent: float | None = None
    debt_to_income_after_percent: float | None = None
    emergency_fund_months: float | None = None
    # Plain-language list of what could not be calculated, and why
    missing_information: list[str] = Field(default_factory=list)


class RepaymentSummary(BaseModel):
    # "none_recorded" means there are no judged installments yet. That is
    # UNKNOWN, not good and not bad behaviour.
    history_status: Literal["none_recorded", "available"]
    total_loans: int = 0
    active_loans: int = 0
    closed_loans: int = 0
    defaulted_loans: int = 0
    # Every installment row recorded, including ones not yet due
    total_installments_recorded: int = 0
    on_time_installments: int = 0
    # Paid late + partly paid + missed (installments not yet due are excluded)
    delayed_installments: int = 0
    # None when there are no judged installments to measure
    on_time_percentage: float | None = None
    total_overdue_amount: float = 0
    # Active and defaulted loans only. Includes balances the user entered AND
    # balances estimated from paid installments (see loans_with_estimated_balance).
    # Loans whose balance is unknown are excluded and counted separately.
    total_outstanding_balance: float = 0
    loans_with_unknown_balance: int = 0
    # How many loans in the total above are estimates rather than entered values
    loans_with_estimated_balance: int = 0
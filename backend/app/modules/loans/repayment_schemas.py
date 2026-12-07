from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.modules.loans.finance_engine import MAX_TENURE_MONTHS

RepaymentStatus = Literal["paid_on_time", "paid_late", "pending", "partial", "missed"]


class RepaymentIn(BaseModel):
    """What the user sends: facts only."""

    installment_number: int = Field(ge=1, le=MAX_TENURE_MONTHS)
    due_date: date
    amount_due: float = Field(gt=0)
    paid_date: date | None = None
    amount_paid: float = Field(default=0, ge=0)

    @model_validator(mode="after")
    def check_payment_details(self):
        if self.paid_date is not None and self.paid_date > date.today():
            raise ValueError("The payment date cannot be in the future.")
        if self.paid_date is not None and self.amount_paid <= 0:
            raise ValueError("Enter the amount paid, or remove the payment date.")
        if self.amount_paid > 0 and self.paid_date is None:
            raise ValueError("Enter the date the payment was made.")
        return self


class RepaymentOut(BaseModel):
    """What the API returns: the facts plus the calculated status."""

    id: int
    loan_id: int
    installment_number: int
    due_date: date
    paid_date: date | None
    amount_due: float
    amount_paid: float
    status: RepaymentStatus
    days_delayed: int
    overdue_amount: float
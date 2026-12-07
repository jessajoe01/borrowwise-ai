"""
Decides what an installment's status is (owned by Member 2).

Pure logic: no database, no clock. `today` is passed in so results are
reproducible and easy to test.
"""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class InstallmentState:
    status: str  # paid_on_time | paid_late | pending | partial | missed
    days_delayed: int
    overdue_amount: float


def derive_installment_state(
    due_date: date,
    paid_date: date | None,
    amount_due: float,
    amount_paid: float,
    today: date,
) -> InstallmentState:
    amount_due = round(amount_due, 2)
    amount_paid = round(amount_paid, 2)

    # Fully paid: lateness is measured up to the day it was paid
    if amount_paid >= amount_due:
        days_late = max(0, (paid_date - due_date).days) if paid_date else 0
        status = "paid_late" if days_late > 0 else "paid_on_time"
        return InstallmentState(status, days_late, 0.0)

    # Not fully paid but not due yet: nothing to judge
    if due_date >= today:
        return InstallmentState("pending", 0, 0.0)

    # Due date has passed and the amount is not fully paid
    status = "partial" if amount_paid > 0 else "missed"
    return InstallmentState(
        status=status,
        days_delayed=(today - due_date).days,
        overdue_amount=round(amount_due - amount_paid, 2),
    )
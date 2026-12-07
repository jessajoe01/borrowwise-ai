from datetime import date, datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.modules.loans.balance import estimate_outstanding_balance

LOAN_STATUSES = ("active", "closed", "defaulted")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Loan(Base):
    """A previous or current loan the user has recorded (Member 2)."""

    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    # TODO: add ForeignKey("users.id") once Member 1's users table exists
    user_id: Mapped[int] = mapped_column(Integer, index=True)

    name: Mapped[str] = mapped_column(String(100))
    purpose: Mapped[str | None] = mapped_column(String(200), default=None)

    principal: Mapped[float]
    annual_interest_rate: Mapped[float]
    tenure_months: Mapped[int]
    emi_amount: Mapped[float]

    start_date: Mapped[date]
    end_date: Mapped[date | None]

    # Only what the user ENTERED. None means "not entered".
    # The balance we show comes from effective_outstanding_balance below.
    outstanding_balance: Mapped[float | None] = mapped_column(default=None)
    status: Mapped[str] = mapped_column(String(20), default="active")

    # True when we calculated the value instead of the user entering it
    emi_is_calculated: Mapped[bool] = mapped_column(default=False)
    end_date_is_calculated: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now
    )

    # Deleting a loan deletes its installment records as well
    repayments: Mapped[list["Repayment"]] = relationship(
        back_populates="loan", cascade="all, delete-orphan"
    )

    # ---------- Calculated on read, never stored ----------

    @property
    def recorded_payments_count(self) -> int:
        """Installments where some money was paid (full, part or extra)."""
        return sum(1 for repayment in self.repayments if repayment.amount_paid > 0)

    @property
    def recorded_payments_total(self) -> float:
        """All money recorded as paid on this loan."""
        return round(sum(repayment.amount_paid for repayment in self.repayments), 2)

    def _payments_in_order(self) -> list[float]:
        """
        Amount paid for each installment that has happened, oldest first.
        An installment counts if money was paid on it, or its due date has
        passed (then it contributes 0 if unpaid). Upcoming unpaid ones are skipped.
        """
        today = date.today()
        ordered = sorted(self.repayments, key=lambda r: r.installment_number)
        return [
            repayment.amount_paid
            for repayment in ordered
            if repayment.amount_paid > 0 or repayment.due_date < today
        ]

    @property
    def balance_source(self) -> str:
        """Where the 'still owed' figure comes from: closed, entered, estimated or unknown."""
        if self.status == "closed":
            return "closed"
        if self.outstanding_balance is not None:
            return "entered"
        if self.recorded_payments_count > 0:
            return "estimated"
        return "unknown"

    @property
    def effective_outstanding_balance(self) -> float | None:
        source = self.balance_source
        if source == "closed":
            return 0.0
        if source == "entered":
            return self.outstanding_balance
        if source == "estimated":
            return estimate_outstanding_balance(
                self.principal,
                self.annual_interest_rate,
                self._payments_in_order(),
            )
        return None


class Repayment(Base):
    """One installment of a loan. Only facts are stored.

    Status and days of delay are calculated when read (see repayment_logic.py),
    because they change as time passes.
    """

    __tablename__ = "repayments"
    __table_args__ = (
        UniqueConstraint("loan_id", "installment_number", name="uq_repayment_installment"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    loan_id: Mapped[int] = mapped_column(
        ForeignKey("loans.id", ondelete="CASCADE"), index=True
    )
    installment_number: Mapped[int]
    due_date: Mapped[date]
    paid_date: Mapped[date | None]
    amount_due: Mapped[float]
    amount_paid: Mapped[float] = mapped_column(default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now
    )

    loan: Mapped["Loan"] = relationship(back_populates="repayments")
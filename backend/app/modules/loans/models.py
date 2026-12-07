from datetime import date, datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base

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

    # None means "unknown". Closed loans are always 0.
    outstanding_balance: Mapped[float | None] = mapped_column(default=None)
    status: Mapped[str] = mapped_column(String(20), default="active")

    # True when we calculated the value instead of the user entering it
    emi_is_calculated: Mapped[bool] = mapped_column(default=False)
    end_date_is_calculated: Mapped[bool] = mapped_column(default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now
    )
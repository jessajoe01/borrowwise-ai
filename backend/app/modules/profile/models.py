from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database.base import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    financial_profiles = relationship(
        "FinancialProfile", back_populates="user", cascade="all, delete-orphan"
    )
    expense_categories = relationship(
        "ExpenseCategory", back_populates="user", cascade="all, delete-orphan"
    )


class FinancialProfile(Base):
    """
    Stores versioned financial profile snapshots over time per Blueprint Section 6:
    'One user can have multiple financial profile versions over time.'
    """
    __tablename__ = "financial_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    monthly_income = Column(Float, nullable=False, default=0.0)
    monthly_expenses = Column(Float, nullable=False, default=0.0)
    monthly_existing_emi = Column(Float, nullable=False, default=0.0)
    total_savings = Column(Float, nullable=False, default=0.0)
    essential_monthly_expenses = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="financial_profiles")


class ExpenseCategory(Base):
    __tablename__ = "expense_categories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False, default=0.0)
    period = Column(String(20), nullable=False, default="monthly")
    is_essential = Column(Boolean, nullable=False, default=True)
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    user = relationship("User", back_populates="expense_categories")# Database models for the profile module (Member 1).
# Define tables here by inheriting from app.database.base.Base.
# See docs/DATABASE_SCHEMA.md for the agreed tables.
import calendar
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.loans.finance_engine import calculate_emi
from app.modules.loans.models import Loan
from app.modules.loans.record_schemas import LoanIn


def add_months(start: date, months: int) -> date:
    """start + N calendar months. Jan 31 + 1 month is the last day of February."""
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _build_fields(data: LoanIn) -> dict:
    """Turn user input into database values, filling in what we can calculate."""
    emi_is_calculated = data.emi_amount is None
    if emi_is_calculated:
        emi_amount = calculate_emi(
            data.principal, data.annual_interest_rate, data.tenure_months
        )
    else:
        emi_amount = round(data.emi_amount, 2)

    end_date_is_calculated = data.end_date is None
    if end_date_is_calculated:
        end_date = add_months(data.start_date, data.tenure_months)
    else:
        end_date = data.end_date

    outstanding_balance = data.outstanding_balance
    if data.status == "closed":
        outstanding_balance = 0.0  # nothing is owed on a closed loan

    return {
        "name": data.name,
        "purpose": data.purpose,
        "principal": round(data.principal, 2),
        "annual_interest_rate": data.annual_interest_rate,
        "tenure_months": data.tenure_months,
        "emi_amount": emi_amount,
        "start_date": data.start_date,
        "end_date": end_date,
        "outstanding_balance": outstanding_balance,
        "status": data.status,
        "emi_is_calculated": emi_is_calculated,
        "end_date_is_calculated": end_date_is_calculated,
    }


def list_loans(db: Session, user_id: int) -> list[Loan]:
    query = (
        select(Loan)
        .where(Loan.user_id == user_id)
        .order_by(Loan.start_date.desc(), Loan.id.desc())
    )
    return list(db.scalars(query))


def get_loan(db: Session, user_id: int, loan_id: int) -> Loan | None:
    """Returns the loan only if it belongs to this user."""
    query = select(Loan).where(Loan.id == loan_id, Loan.user_id == user_id)
    return db.scalar(query)


def create_loan(db: Session, user_id: int, data: LoanIn) -> Loan:
    loan = Loan(user_id=user_id, **_build_fields(data))
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


def update_loan(db: Session, loan: Loan, data: LoanIn) -> Loan:
    for field, value in _build_fields(data).items():
        setattr(loan, field, value)
    db.commit()
    db.refresh(loan)
    return loan


def delete_loan(db: Session, loan: Loan) -> None:
    db.delete(loan)
    db.commit()
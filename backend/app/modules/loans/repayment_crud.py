from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.loans.models import Loan, Repayment
from app.modules.loans.repayment_schemas import RepaymentIn


def _fields(data: RepaymentIn) -> dict:
    return {
        "installment_number": data.installment_number,
        "due_date": data.due_date,
        "paid_date": data.paid_date,
        "amount_due": round(data.amount_due, 2),
        "amount_paid": round(data.amount_paid, 2),
    }


def list_for_loan(db: Session, loan_id: int) -> list[Repayment]:
    query = (
        select(Repayment)
        .where(Repayment.loan_id == loan_id)
        .order_by(Repayment.installment_number)
    )
    return list(db.scalars(query))


def list_for_user(db: Session, user_id: int) -> list[Repayment]:
    """Every installment of every loan that belongs to this user."""
    query = (
        select(Repayment)
        .join(Loan, Loan.id == Repayment.loan_id)
        .where(Loan.user_id == user_id)
    )
    return list(db.scalars(query))


def get_repayment(db: Session, loan_id: int, repayment_id: int) -> Repayment | None:
    query = select(Repayment).where(
        Repayment.id == repayment_id, Repayment.loan_id == loan_id
    )
    return db.scalar(query)


def installment_exists(
    db: Session, loan_id: int, installment_number: int, exclude_id: int | None = None
) -> bool:
    query = select(Repayment.id).where(
        Repayment.loan_id == loan_id,
        Repayment.installment_number == installment_number,
    )
    if exclude_id is not None:
        query = query.where(Repayment.id != exclude_id)
    return db.scalar(query) is not None


def create_repayment(db: Session, loan: Loan, data: RepaymentIn) -> Repayment:
    repayment = Repayment(loan_id=loan.id, **_fields(data))
    db.add(repayment)
    db.commit()
    db.refresh(repayment)
    return repayment


def update_repayment(db: Session, repayment: Repayment, data: RepaymentIn) -> Repayment:
    for field, value in _fields(data).items():
        setattr(repayment, field, value)
    db.commit()
    db.refresh(repayment)
    return repayment


def delete_repayment(db: Session, repayment: Repayment) -> None:
    db.delete(repayment)
    db.commit()
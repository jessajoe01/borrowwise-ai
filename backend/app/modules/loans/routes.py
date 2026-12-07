from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.modules.loans import crud, repayment_crud, service
from app.modules.loans.dependencies import get_current_user_id
from app.modules.loans.models import Loan, Repayment
from app.modules.loans.record_schemas import LoanIn, LoanOut
from app.modules.loans.repayment_schemas import RepaymentIn, RepaymentOut
from app.modules.loans.schemas import (
    CompareRequest,
    ComparisonResult,
    SimulateRequest,
    SimulationResult,
)
from app.shared.schemas.contracts import RepaymentSummary

router = APIRouter(prefix="/loans", tags=["Loans"])


def _owned_loan_or_404(db: Session, user_id: int, loan_id: int) -> Loan:
    loan = crud.get_loan(db, user_id, loan_id)
    if loan is None:
        # Same answer whether it does not exist or belongs to someone else
        raise HTTPException(status_code=404, detail="Loan not found.")
    return loan


def _repayment_or_404(db: Session, loan: Loan, repayment_id: int) -> Repayment:
    repayment = repayment_crud.get_repayment(db, loan.id, repayment_id)
    if repayment is None:
        raise HTTPException(status_code=404, detail="Repayment not found.")
    return repayment


def _check_installment(
    db: Session, loan: Loan, data: RepaymentIn, exclude_id: int | None = None
) -> None:
    if data.installment_number > loan.tenure_months:
        raise HTTPException(
            status_code=422,
            detail=(
                f"This loan has {loan.tenure_months} installments, so "
                f"installment {data.installment_number} does not exist."
            ),
        )
    if repayment_crud.installment_exists(
        db, loan.id, data.installment_number, exclude_id
    ):
        raise HTTPException(
            status_code=409,
            detail=f"Installment {data.installment_number} is already recorded for this loan.",
        )


@router.get("/ping")
def ping():
    """Kept because the shared health tests call it."""
    return {"module": "loans", "status": "ready"}


# ---------- Simulator ----------


@router.post("/simulate", response_model=SimulationResult)
def simulate(request: SimulateRequest):
    """Calculate one proposed loan, optionally with its effect on monthly finances."""
    try:
        return service.simulate_loan(request, request.financial_context)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@router.post("/compare", response_model=ComparisonResult)
def compare(request: CompareRequest):
    """Compare 1 to 5 proposed loans side by side."""
    try:
        return service.compare_loans(request.scenarios, request.financial_context)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


# ---------- Loan records ----------


@router.post("", response_model=LoanOut, status_code=201)
def create_loan(
    data: LoanIn,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return crud.create_loan(db, user_id, data)


@router.get("", response_model=list[LoanOut])
def list_loans(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return crud.list_loans(db, user_id)


# This must stay ABOVE "/{loan_id}", or "repayment-summary" is read as a loan id
@router.get("/repayment-summary", response_model=RepaymentSummary)
def repayment_summary(
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    """Borrowing history across all of the user's loans."""
    return service.get_repayment_summary(db, user_id)


@router.get("/{loan_id}", response_model=LoanOut)
def get_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return _owned_loan_or_404(db, user_id, loan_id)


@router.put("/{loan_id}", response_model=LoanOut)
def update_loan(
    loan_id: int,
    data: LoanIn,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    return crud.update_loan(db, loan, data)


@router.delete("/{loan_id}", status_code=204)
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    crud.delete_loan(db, loan)


# ---------- Repayments ----------


@router.post("/{loan_id}/repayments", response_model=RepaymentOut, status_code=201)
def add_repayment(
    loan_id: int,
    data: RepaymentIn,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    _check_installment(db, loan, data)
    repayment = repayment_crud.create_repayment(db, loan, data)
    return service.describe_repayment(repayment)


@router.get("/{loan_id}/repayments", response_model=list[RepaymentOut])
def list_repayments(
    loan_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    today = date.today()
    return [
        service.describe_repayment(repayment, today)
        for repayment in repayment_crud.list_for_loan(db, loan.id)
    ]


@router.put("/{loan_id}/repayments/{repayment_id}", response_model=RepaymentOut)
def update_repayment(
    loan_id: int,
    repayment_id: int,
    data: RepaymentIn,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    repayment = _repayment_or_404(db, loan, repayment_id)
    _check_installment(db, loan, data, exclude_id=repayment.id)
    repayment = repayment_crud.update_repayment(db, repayment, data)
    return service.describe_repayment(repayment)


@router.delete("/{loan_id}/repayments/{repayment_id}", status_code=204)
def delete_repayment(
    loan_id: int,
    repayment_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    loan = _owned_loan_or_404(db, user_id, loan_id)
    repayment = _repayment_or_404(db, loan, repayment_id)
    repayment_crud.delete_repayment(db, repayment)
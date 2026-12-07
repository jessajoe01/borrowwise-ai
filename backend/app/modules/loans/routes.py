from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.modules.loans import crud, service
from app.modules.loans.dependencies import get_current_user_id
from app.modules.loans.models import Loan
from app.modules.loans.record_schemas import LoanIn, LoanOut
from app.modules.loans.schemas import (
    CompareRequest,
    ComparisonResult,
    SimulateRequest,
    SimulationResult,
)

router = APIRouter(prefix="/loans", tags=["Loans"])


def _owned_loan_or_404(db: Session, user_id: int, loan_id: int) -> Loan:
    loan = crud.get_loan(db, user_id, loan_id)
    if loan is None:
        # Same answer whether it does not exist or belongs to someone else
        raise HTTPException(status_code=404, detail="Loan not found.")
    return loan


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
from fastapi import APIRouter, HTTPException

from app.modules.loans import service
from app.modules.loans.schemas import (
    CompareRequest,
    ComparisonResult,
    SimulateRequest,
    SimulationResult,
)

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.get("/ping")
def ping():
    """Placeholder from the skeleton. Remove once the loan CRUD routes exist."""
    return {"module": "loans", "status": "ready"}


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
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database.connection import get_db
from app.modules.profile import service
from app.modules.profile.models import User
from app.modules.profile.schemas import (
    DashboardResponse,
    ExpenseCreateRequest,
    ExpenseResponse,
    ExpenseUpdateRequest,
    FinancialProfileResponse,
    FinancialProfileUpdateRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)

router = APIRouter(tags=["Profile & Authentication"])



@router.get("/profile/ping")
def ping():
    return {"module": "profile", "status": "ready"}

# --- Authentication Endpoints ---
@router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    return service.register_user(db, payload)


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    return service.authenticate_user(db, payload)


# --- Financial Profile Endpoints ---
@router.get("/profile", response_model=FinancialProfileResponse)
def read_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.get_latest_profile(db, current_user.id)


@router.put("/profile", response_model=FinancialProfileResponse)
def update_profile(
    payload: FinancialProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.upsert_financial_profile(db, current_user.id, payload)


# --- Dashboard Endpoint ---
@router.get("/dashboard", response_model=DashboardResponse)
def read_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.compute_dashboard_metrics(db, current_user.id)


# --- Expense Endpoints ---
@router.post("/expenses", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
def create_expense(
    payload: ExpenseCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.create_expense(db, current_user.id, payload)


@router.get("/expenses", response_model=List[ExpenseResponse])
def get_expenses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.list_expenses(db, current_user.id)


@router.put("/expenses/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    payload: ExpenseUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return service.update_expense(db, current_user.id, expense_id, payload)


@router.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service.delete_expense(db, current_user.id, expense_id)
    return None

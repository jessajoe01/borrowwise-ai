from typing import List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.modules.profile.models import ExpenseCategory, FinancialProfile, User
from app.modules.profile.schemas import (
    DashboardResponse,
    ExpenseCreateRequest,
    ExpenseUpdateRequest,
    FinancialProfileUpdateRequest,
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)


def register_user(db: Session, payload: UserRegisterRequest) -> User:
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: UserLoginRequest) -> TokenResponse:
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    token = create_access_token(user_id=user.id)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


def get_latest_profile(db: Session, user_id: int) -> FinancialProfile:
    profile = (
        db.query(FinancialProfile)
        .filter(FinancialProfile.user_id == user_id)
        .order_by(FinancialProfile.id.desc())
        .first()
    )
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial profile not found. Please create your profile first.",
        )
    return profile


def upsert_financial_profile(
    db: Session, user_id: int, payload: FinancialProfileUpdateRequest
) -> FinancialProfile:
    """
    Creates a new versioned FinancialProfile row so historical assessment snapshots
    remain immutable (Blueprint Section 6).
    """
    profile_version = FinancialProfile(
        user_id=user_id,
        monthly_income=payload.monthly_income,
        monthly_expenses=payload.monthly_expenses,
        monthly_existing_emi=payload.monthly_existing_emi,
        total_savings=payload.total_savings,
        essential_monthly_expenses=payload.essential_monthly_expenses,
    )
    db.add(profile_version)
    db.commit()
    db.refresh(profile_version)
    return profile_version


def list_expenses(db: Session, user_id: int) -> List[ExpenseCategory]:
    return (
        db.query(ExpenseCategory)
        .filter(ExpenseCategory.user_id == user_id)
        .order_by(ExpenseCategory.id.desc())
        .all()
    )


def create_expense(db: Session, user_id: int, payload: ExpenseCreateRequest) -> ExpenseCategory:
    expense = ExpenseCategory(
        user_id=user_id,
        category=payload.category.strip(),
        amount=payload.amount,
        period=payload.period,
        is_essential=payload.is_essential,
        notes=payload.notes.strip() if payload.notes else None,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def update_expense(
    db: Session, user_id: int, expense_id: int, payload: ExpenseUpdateRequest
) -> ExpenseCategory:
    expense = (
        db.query(ExpenseCategory)
        .filter(ExpenseCategory.id == expense_id, ExpenseCategory.user_id == user_id)
        .first()
    )
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense item not found.",
        )

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(expense, field, value)

    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, user_id: int, expense_id: int) -> None:
    expense = (
        db.query(ExpenseCategory)
        .filter(ExpenseCategory.id == expense_id, ExpenseCategory.user_id == user_id)
        .first()
    )
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense item not found.",
        )

    db.delete(expense)
    db.commit()


def compute_dashboard_metrics(db: Session, user_id: int) -> DashboardResponse:
    """
    Deterministic financial health calculations strictly following Blueprint Section 5:
    - Monthly surplus = Monthly income - monthly expenses - existing monthly debt obligations
    - Savings rate = (Monthly savings / monthly income) * 100
    - Existing DTI = (Existing monthly debt obligations / monthly income) * 100
    - Emergency-fund coverage = Liquid savings / essential monthly expenses (in months)
    """
    profile = (
        db.query(FinancialProfile)
        .filter(FinancialProfile.user_id == user_id)
        .order_by(FinancialProfile.id.desc())
        .first()
    )
    expenses = list_expenses(db, user_id)
    expense_breakdown_total = round(sum(item.amount for item in expenses), 2)

    if not profile:
        return DashboardResponse(
            has_profile=False,
            monthly_income=0.0,
            monthly_expenses=0.0,
            monthly_existing_emi=0.0,
            total_savings=0.0,
            essential_monthly_expenses=0.0,
            monthly_surplus=0.0,
            savings_rate=None,
            existing_dti=None,
            emergency_fund_coverage=None,
            expense_breakdown_total=expense_breakdown_total,
            warnings=["Financial profile has not been set up yet."],
        )

    income = profile.monthly_income
    expenses_total = profile.monthly_expenses
    existing_emi = profile.monthly_existing_emi
    savings = profile.total_savings
    essential = profile.essential_monthly_expenses

    monthly_surplus = round(income - expenses_total - existing_emi, 2)
    warnings: List[str] = []

    # Guard against division by zero when income == 0 (Blueprint Section 5)
    if income > 0:
        retained_monthly_savings = max(0.0, monthly_surplus)
        savings_rate: Optional[float] = round((retained_monthly_savings / income) * 100, 2)
        existing_dti: Optional[float] = round((existing_emi / income) * 100, 2)
    else:
        savings_rate = None
        existing_dti = None
        warnings.append("Monthly income is zero; savings rate and DTI are unavailable.")

    # Guard against division by zero when essential_monthly_expenses == 0
    if essential > 0:
        emergency_fund_coverage: Optional[float] = round(savings / essential, 2)
    else:
        emergency_fund_coverage = None
        warnings.append("Essential monthly expenses are zero or missing; emergency-fund coverage is unavailable.")

    if expenses_total > income:
        warnings.append("Monthly expenses exceed monthly income, resulting in a negative monthly surplus.")
    if existing_emi > income and income > 0:
        warnings.append("Existing monthly EMIs exceed monthly income, indicating severe cash-flow pressure.")

    return DashboardResponse(
        has_profile=True,
        monthly_income=income,
        monthly_expenses=expenses_total,
        monthly_existing_emi=existing_emi,
        total_savings=savings,
        essential_monthly_expenses=essential,
        monthly_surplus=monthly_surplus,
        savings_rate=savings_rate,
        existing_dti=existing_dti,
        emergency_fund_coverage=emergency_fund_coverage,
        expense_breakdown_total=expense_breakdown_total,
        warnings=warnings,
    )


def get_profile_snapshot(db: Session, user_id: int):
    from app.shared.schemas.contracts import ProfileSnapshot

    profile = get_latest_profile(db, user_id)
    return ProfileSnapshot(
        monthly_income=profile.monthly_income,
        monthly_expenses=profile.monthly_expenses,
        monthly_existing_emi=profile.monthly_existing_emi,
        total_savings=profile.total_savings,
        essential_monthly_expenses=profile.essential_monthly_expenses,
    )

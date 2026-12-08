from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


# --- Auth Schemas ---
class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Financial Profile Schemas ---
class FinancialProfileUpdateRequest(BaseModel):
    monthly_income: float = Field(..., ge=0, description="Monthly income in INR")
    monthly_expenses: float = Field(..., ge=0, description="Total monthly expenses in INR")
    monthly_existing_emi: float = Field(0.0, ge=0, description="Existing monthly EMIs in INR")
    total_savings: float = Field(0.0, ge=0, description="Liquid/emergency savings in INR")
    essential_monthly_expenses: float = Field(0.0, ge=0, description="Essential monthly expenses in INR")

    @model_validator(mode="after")
    def validate_essential_expenses(self) -> "FinancialProfileUpdateRequest":
        if self.essential_monthly_expenses > self.monthly_expenses:
            raise ValueError("Essential monthly expenses cannot exceed total monthly expenses.")
        return self


class FinancialProfileResponse(BaseModel):
    id: int
    user_id: int
    monthly_income: float
    monthly_expenses: float
    monthly_existing_emi: float
    total_savings: float
    essential_monthly_expenses: float
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Expense Category Schemas ---
class ExpenseCreateRequest(BaseModel):
    category: str = Field(..., min_length=1, max_length=100)
    amount: float = Field(..., ge=0)
    period: str = Field("monthly", pattern="^(monthly|annual|weekly)$")
    is_essential: bool = True
    notes: Optional[str] = Field(None, max_length=255)


class ExpenseUpdateRequest(BaseModel):
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    amount: Optional[float] = Field(None, ge=0)
    period: Optional[str] = Field(None, pattern="^(monthly|annual|weekly)$")
    is_essential: Optional[bool] = None
    notes: Optional[str] = Field(None, max_length=255)


class ExpenseResponse(BaseModel):
    id: int
    user_id: int
    category: str
    amount: float
    period: str
    is_essential: bool
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --- Dashboard Metrics Schema ---
class DashboardResponse(BaseModel):
    currency: str = "INR"
    has_profile: bool
    monthly_income: float
    monthly_expenses: float
    monthly_existing_emi: float
    total_savings: float
    essential_monthly_expenses: float
    monthly_surplus: float
    savings_rate: Optional[float]
    existing_dti: Optional[float]
    emergency_fund_coverage: Optional[float]
    expense_breakdown_total: float
    warnings: List[str]
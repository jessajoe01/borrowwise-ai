"""
Deterministic finance engine (owned by Member 2).

Every EMI and total in the application comes from this file. The AI agents
call these functions. They never do their own money maths.
"""

import math

from app.shared.schemas.contracts import LoanCalculation

# Sanity limits. They stop absurd input, not "unsafe" borrowing.
MAX_TENURE_MONTHS = 480  # 40 years
MAX_ANNUAL_RATE = 100.0  # percent per year


def _validate_inputs(
    principal: float,
    annual_interest_rate: float,
    tenure_months: int,
    processing_fee: float = 0.0,
) -> None:
    """Raise ValueError with a clear message if any input is unusable."""
    numbers = (
        ("loan amount", principal),
        ("interest rate", annual_interest_rate),
        ("tenure", tenure_months),
        ("processing fee", processing_fee),
    )
    for name, value in numbers:
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        if not is_number or not math.isfinite(value):
            raise ValueError(f"The {name} must be a valid number.")

    if principal <= 0:
        raise ValueError("The loan amount must be greater than zero.")
    if annual_interest_rate < 0:
        raise ValueError("The interest rate cannot be negative.")
    if annual_interest_rate > MAX_ANNUAL_RATE:
        raise ValueError(f"The interest rate cannot be more than {MAX_ANNUAL_RATE:g}%.")
    if tenure_months != int(tenure_months):
        raise ValueError("The tenure must be a whole number of months.")
    if tenure_months <= 0:
        raise ValueError("The tenure must be at least 1 month.")
    if tenure_months > MAX_TENURE_MONTHS:
        raise ValueError(f"The tenure cannot be more than {MAX_TENURE_MONTHS} months.")
    if processing_fee < 0:
        raise ValueError("The processing fee cannot be negative.")


def calculate_emi(
    principal: float, annual_interest_rate: float, tenure_months: int
) -> float:
    """Monthly EMI, rounded to 2 decimals."""
    _validate_inputs(principal, annual_interest_rate, tenure_months)
    tenure_months = int(tenure_months)

    # A zero-interest loan would divide by zero in the formula below.
    if annual_interest_rate == 0:
        return round(principal / tenure_months, 2)

    monthly_rate = annual_interest_rate / 12 / 100
    growth = (1 + monthly_rate) ** tenure_months
    emi = principal * monthly_rate * growth / (growth - 1)
    return round(emi, 2)


def calculate_loan(
    principal: float,
    annual_interest_rate: float,
    tenure_months: int,
    processing_fee: float = 0.0,
) -> LoanCalculation:
    """Full calculation for one proposed loan (see contracts.LoanCalculation)."""
    _validate_inputs(principal, annual_interest_rate, tenure_months, processing_fee)
    tenure_months = int(tenure_months)

    monthly_emi = calculate_emi(principal, annual_interest_rate, tenure_months)

    if annual_interest_rate == 0:
        # Avoids paisa rounding differences, e.g. 10000 / 3 months.
        total_repayment = round(principal, 2)
    else:
        total_repayment = round(monthly_emi * tenure_months, 2)

    total_interest = max(0.0, round(total_repayment - principal, 2))

    return LoanCalculation(
        principal=round(principal, 2),
        annual_interest_rate=annual_interest_rate,
        tenure_months=tenure_months,
        processing_fee=round(processing_fee, 2),
        monthly_emi=monthly_emi,
        total_repayment=total_repayment,
        total_interest=total_interest,
    )


def compare_scenarios(scenarios: list[dict]) -> list[LoanCalculation]:
    """
    Calculate several proposed loans so they can be compared side by side.

    Each scenario is a dict with: principal, annual_interest_rate,
    tenure_months and (optionally) processing_fee. Results keep the same order.
    """
    if not scenarios:
        raise ValueError("Provide at least one scenario to compare.")
    return [calculate_loan(**scenario) for scenario in scenarios]
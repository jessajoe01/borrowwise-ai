"""
Affordability numbers (owned by Member 2).

Pure calculations. No verdicts: deciding what is "too risky" belongs to the
assessment policy (Member 3), not to this file.
"""

from app.shared.schemas.contracts import AffordabilityImpact, ProfileSnapshot


def _percent(part: float, whole: float) -> float | None:
    """part as a percentage of whole, or None when whole is zero or less."""
    if whole <= 0:
        return None
    return round(part / whole * 100, 2)


def calculate_affordability(
    profile: ProfileSnapshot, monthly_emi: float
) -> AffordabilityImpact:
    if monthly_emi < 0:
        raise ValueError("The EMI cannot be negative.")

    income = profile.monthly_income
    existing_emi = profile.monthly_existing_emi

    surplus_before = income - profile.monthly_expenses - existing_emi
    surplus_after = surplus_before - monthly_emi

    missing_information: list[str] = []

    if income <= 0:
        missing_information.append(
            "Monthly income is zero, so ratios that depend on income "
            "could not be calculated."
        )

    essential = profile.essential_monthly_expenses
    if essential is None:
        emergency_fund_months = None
        missing_information.append(
            "Essential monthly expenses were not provided, so emergency "
            "fund coverage could not be calculated."
        )
    elif essential <= 0:
        emergency_fund_months = None
        missing_information.append(
            "Essential monthly expenses are zero, so emergency fund "
            "coverage could not be calculated."
        )
    else:
        emergency_fund_months = round(profile.total_savings / essential, 2)

    return AffordabilityImpact(
        monthly_surplus_before=round(surplus_before, 2),
        monthly_surplus_after=round(surplus_after, 2),
        emi_to_income_percent=_percent(monthly_emi, income),
        debt_to_income_before_percent=_percent(existing_emi, income),
        debt_to_income_after_percent=_percent(existing_emi + monthly_emi, income),
        emergency_fund_months=emergency_fund_months,
        missing_information=missing_information,
    )
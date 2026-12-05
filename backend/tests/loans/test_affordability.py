import pytest

from app.modules.loans.affordability import calculate_affordability
from app.shared.schemas.contracts import ProfileSnapshot

RAHUL = ProfileSnapshot(
    monthly_income=40000,
    monthly_expenses=22000,
    monthly_existing_emi=3000,
    total_savings=30000,
    essential_monthly_expenses=15000,
)


def make_profile(**overrides):
    base = RAHUL.model_dump()
    return ProfileSnapshot(**{**base, **overrides})


def test_rahul_example_from_the_proposal():
    impact = calculate_affordability(RAHUL, 3530.51)
    assert impact.monthly_surplus_before == 15000
    assert impact.monthly_surplus_after == pytest.approx(11469.49, abs=0.01)
    assert impact.emi_to_income_percent == pytest.approx(8.83, abs=0.01)
    assert impact.debt_to_income_before_percent == pytest.approx(7.5, abs=0.01)
    assert impact.debt_to_income_after_percent == pytest.approx(16.33, abs=0.01)
    assert impact.emergency_fund_months == pytest.approx(2.0, abs=0.01)
    assert impact.missing_information == []


def test_zero_income_does_not_crash_and_is_reported():
    profile = make_profile(monthly_income=0)
    impact = calculate_affordability(profile, 3000)
    assert impact.emi_to_income_percent is None
    assert impact.debt_to_income_after_percent is None
    assert impact.monthly_surplus_before < 0
    assert any("income" in note.lower() for note in impact.missing_information)


def test_expenses_exceeding_income_give_negative_surplus():
    profile = make_profile(monthly_expenses=45000)
    impact = calculate_affordability(profile, 3000)
    assert impact.monthly_surplus_before == -8000
    assert impact.monthly_surplus_after == -11000


def test_existing_emi_exceeding_income():
    profile = make_profile(monthly_existing_emi=50000)
    impact = calculate_affordability(profile, 1000)
    assert impact.debt_to_income_before_percent == pytest.approx(125, abs=0.01)
    assert impact.monthly_surplus_after < 0


def test_unknown_essential_expenses_are_flagged_not_guessed():
    profile = make_profile(essential_monthly_expenses=None)
    impact = calculate_affordability(profile, 3000)
    assert impact.emergency_fund_months is None
    assert any("essential" in note.lower() for note in impact.missing_information)


def test_savings_but_no_surplus():
    profile = make_profile(
        monthly_income=20000,
        monthly_expenses=20000,
        monthly_existing_emi=0,
        total_savings=100000,
    )
    impact = calculate_affordability(profile, 2000)
    assert impact.monthly_surplus_before == 0
    assert impact.monthly_surplus_after == -2000
    assert impact.emergency_fund_months == pytest.approx(6.67, abs=0.01)


def test_negative_emi_is_rejected():
    with pytest.raises(ValueError):
        calculate_affordability(RAHUL, -1)
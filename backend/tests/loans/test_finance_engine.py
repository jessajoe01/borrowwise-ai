import pytest

from app.modules.loans.finance_engine import (
    MAX_TENURE_MONTHS,
    calculate_emi,
    calculate_loan,
    compare_scenarios,
)


def balance_after_all_payments(principal, annual_rate, months, emi):
    """Simulate the loan month by month the way a bank does."""
    monthly_rate = annual_rate / 12 / 100
    balance = principal
    for _ in range(months):
        balance = balance * (1 + monthly_rate) - emi
    return balance


def loan_args(**overrides):
    base = {
        "principal": 75000,
        "annual_interest_rate": 12,
        "tenure_months": 24,
        "processing_fee": 0,
    }
    return {**base, **overrides}


# ---------- EMI correctness ----------


def test_zero_interest_emi_is_principal_divided_by_months():
    loan = calculate_loan(12000, 0, 12)
    assert loan.monthly_emi == 1000
    assert loan.total_repayment == 12000
    assert loan.total_interest == 0


def test_zero_interest_uneven_division_never_gives_negative_interest():
    loan = calculate_loan(10000, 0, 3)
    assert loan.total_repayment == 10000
    assert loan.total_interest == 0


def test_known_emi_for_one_year_loan():
    # Widely published figure: 1,00,000 at 12% for 12 months
    assert calculate_emi(100000, 12, 12) == pytest.approx(8884.88, abs=0.01)


def test_proposal_example_75000_at_12_percent_for_24_months():
    loan = calculate_loan(75000, 12, 24)
    assert loan.monthly_emi == pytest.approx(3530.51, abs=0.01)
    assert loan.total_repayment == pytest.approx(84732.24, abs=0.3)
    assert loan.total_interest == pytest.approx(9732.24, abs=0.3)


@pytest.mark.parametrize(
    "principal, rate, months",
    [(75000, 12, 24), (500000, 10.5, 60), (2500000, 8.5, 240)],
)
def test_emi_fully_repays_the_loan(principal, rate, months):
    emi = calculate_emi(principal, rate, months)
    leftover = balance_after_all_payments(principal, rate, months, emi)
    # Rounding the EMI to paise leaves at most a few rupees over many months
    assert leftover == pytest.approx(0, abs=10)


# ---------- Relationships that must always hold ----------


def test_total_interest_equals_total_repayment_minus_principal():
    loan = calculate_loan(300000, 18, 24)
    assert loan.total_interest == pytest.approx(
        loan.total_repayment - loan.principal, abs=0.01
    )


def test_longer_tenure_lowers_emi_but_raises_total_interest():
    shorter = calculate_loan(300000, 18, 24)
    longer = calculate_loan(300000, 18, 36)
    assert longer.monthly_emi < shorter.monthly_emi
    assert longer.total_interest > shorter.total_interest


def test_lower_amount_lowers_emi_and_interest():
    original = calculate_loan(300000, 18, 24)
    lower = calculate_loan(250000, 18, 24)
    assert lower.monthly_emi < original.monthly_emi
    assert lower.total_interest < original.total_interest


def test_higher_rate_raises_emi():
    low = calculate_loan(300000, 10, 24)
    high = calculate_loan(300000, 18, 24)
    assert high.monthly_emi > low.monthly_emi


def test_processing_fee_is_reported_but_not_added_to_repayment():
    without_fee = calculate_loan(75000, 12, 24)
    with_fee = calculate_loan(75000, 12, 24, processing_fee=1500)
    assert with_fee.processing_fee == 1500
    assert with_fee.total_repayment == without_fee.total_repayment


def test_very_long_tenure_still_works():
    loan = calculate_loan(1000000, 9, MAX_TENURE_MONTHS)
    assert loan.monthly_emi > 0
    assert loan.total_interest > 0


# ---------- Bad input must raise a clear error, never crash ----------


@pytest.mark.parametrize(
    "overrides",
    [
        {"principal": 0},
        {"principal": -5000},
        {"principal": float("nan")},
        {"principal": float("inf")},
        {"annual_interest_rate": -1},
        {"annual_interest_rate": 150},
        {"tenure_months": 0},
        {"tenure_months": -12},
        {"tenure_months": MAX_TENURE_MONTHS + 1},
        {"tenure_months": 12.5},
        {"processing_fee": -100},
    ],
)
def test_invalid_inputs_raise_value_error(overrides):
    with pytest.raises(ValueError):
        calculate_loan(**loan_args(**overrides))


# ---------- Comparing scenarios ----------


def test_compare_scenarios_keeps_order_and_shows_tradeoffs():
    results = compare_scenarios(
        [
            {"principal": 75000, "annual_interest_rate": 12, "tenure_months": 24},
            {"principal": 60000, "annual_interest_rate": 12, "tenure_months": 24},
            {"principal": 75000, "annual_interest_rate": 12, "tenure_months": 36},
        ]
    )
    assert [r.principal for r in results] == [75000, 60000, 75000]
    assert [r.tenure_months for r in results] == [24, 24, 36]
    assert results[1].monthly_emi < results[0].monthly_emi
    assert results[2].monthly_emi < results[0].monthly_emi
    assert results[2].total_interest > results[0].total_interest


def test_compare_scenarios_rejects_empty_list():
    with pytest.raises(ValueError):
        compare_scenarios([])
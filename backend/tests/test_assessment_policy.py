
from app.modules.assessments.policy import evaluate_policy
def test_negative_monthly_surplus_creates_warning():
    findings = evaluate_policy(
        {
            "monthly_surplus_after": -1000,
            "debt_to_income_after_percent": 20,
            "emergency_fund_months": 6,
            "missing_information": [],
        }
    )

    assert any(
        finding["category"] == "cash_flow"
        and finding["severity"] == "warning"
        for finding in findings
    ), findings


def test_high_debt_to_income_creates_warning():
    findings = evaluate_policy(
        {
            "monthly_surplus_after": 5000,
            "debt_to_income_after_percent": 45,
            "emergency_fund_months": 6,
            "missing_information": [],
        }
    )

    assert any(
        finding["category"] == "debt_load"
        and finding["severity"] == "warning"
        for finding in findings
    ), findings
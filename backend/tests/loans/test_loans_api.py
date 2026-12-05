import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

LOAN = {
    "principal": 75000,
    "annual_interest_rate": 12,
    "tenure_months": 24,
    "processing_fee": 0,
}

CONTEXT = {
    "monthly_income": 40000,
    "monthly_expenses": 22000,
    "monthly_existing_emi": 3000,
    "total_savings": 30000,
    "essential_monthly_expenses": 15000,
}


def test_simulate_without_financial_context():
    response = client.post("/api/loans/simulate", json=LOAN)
    assert response.status_code == 200
    body = response.json()
    assert body["loan"]["monthly_emi"] == pytest.approx(3530.51, abs=0.01)
    assert body["affordability"] is None
    assert body["notes"] == []


def test_simulate_notes_when_fee_was_not_entered():
    loan = {key: value for key, value in LOAN.items() if key != "processing_fee"}
    body = client.post("/api/loans/simulate", json=loan).json()
    assert len(body["notes"]) == 1
    assert "may be higher" in body["notes"][0]


def test_simulate_includes_fee_in_borrowing_cost():
    loan = {**LOAN, "processing_fee": 1500}
    body = client.post("/api/loans/simulate", json=loan).json()
    expected = body["loan"]["total_interest"] + 1500
    assert body["total_borrowing_cost"] == pytest.approx(expected, abs=0.01)


def test_simulate_with_financial_context():
    payload = {**LOAN, "financial_context": CONTEXT}
    body = client.post("/api/loans/simulate", json=payload).json()
    impact = body["affordability"]
    assert impact["monthly_surplus_before"] == 15000
    assert impact["monthly_surplus_after"] == pytest.approx(11469.49, abs=0.01)
    assert impact["debt_to_income_after_percent"] == pytest.approx(16.33, abs=0.01)


@pytest.mark.parametrize(
    "overrides",
    [
        {"principal": -1},
        {"principal": 0},
        {"tenure_months": 0},
        {"tenure_months": 9999},
        {"annual_interest_rate": 150},
        {"annual_interest_rate": -2},
        {"processing_fee": -10},
    ],
)
def test_simulate_rejects_invalid_input(overrides):
    response = client.post("/api/loans/simulate", json={**LOAN, **overrides})
    assert response.status_code == 422


SCENARIOS = [
    {**LOAN, "label": "Original proposal"},
    {**LOAN, "label": "Lower borrowing", "principal": 60000},
    {**LOAN, "label": "Longer tenure", "tenure_months": 36},
]


def test_compare_picks_the_right_winners():
    payload = {"scenarios": SCENARIOS, "financial_context": CONTEXT}
    response = client.post("/api/loans/compare", json=payload)
    assert response.status_code == 200
    body = response.json()

    assert [r["label"] for r in body["results"]] == [
        "Original proposal",
        "Lower borrowing",
        "Longer tenure",
    ]
    assert body["lowest_emi_index"] == 2  # 36 months has the smallest EMI
    assert body["lowest_total_cost_index"] == 1  # borrowing less costs least
    assert body["highest_surplus_index"] == 2  # smallest EMI leaves most surplus


def test_compare_without_context_has_no_surplus_winner():
    body = client.post("/api/loans/compare", json={"scenarios": SCENARIOS}).json()
    assert body["highest_surplus_index"] is None


def test_compare_rejects_empty_and_too_many_scenarios():
    assert client.post("/api/loans/compare", json={"scenarios": []}).status_code == 422
    too_many = {"scenarios": [LOAN] * 6}
    assert client.post("/api/loans/compare", json=too_many).status_code == 422
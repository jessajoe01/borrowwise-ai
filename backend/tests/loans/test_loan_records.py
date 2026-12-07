from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.connection import get_db
from app.main import app
from app.modules.loans import models  # noqa: F401  (registers the loans table)
from app.modules.loans.crud import add_months
from app.modules.loans.dependencies import get_current_user_id
from app.modules.loans.finance_engine import calculate_emi

LOAN = {
    "name": "Phone loan",
    "purpose": "New phone",
    "principal": 50000,
    "annual_interest_rate": 14,
    "tenure_months": 12,
    "start_date": "2025-01-15",
    "status": "active",
}


@pytest.fixture()
def client():
    """A test client wired to a fresh in-memory database, logged in as user 1."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user_id] = lambda: 1
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def login_as(user_id: int):
    app.dependency_overrides[get_current_user_id] = lambda: user_id


# ---------- Creating ----------


def test_create_loan_calculates_missing_emi_and_end_date(client):
    response = client.post("/api/loans", json=LOAN)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["emi_amount"] == calculate_emi(50000, 14, 12)
    assert body["emi_is_calculated"] is True
    assert body["end_date"] == "2026-01-15"
    assert body["end_date_is_calculated"] is True
    assert body["outstanding_balance"] is None  # unknown stays unknown


def test_create_loan_keeps_values_the_user_entered(client):
    entered = {
        **LOAN,
        "emi_amount": 4500,
        "end_date": "2026-02-01",
        "outstanding_balance": 12000,
    }
    body = client.post("/api/loans", json=entered).json()
    assert body["emi_amount"] == 4500
    assert body["emi_is_calculated"] is False
    assert body["end_date"] == "2026-02-01"
    assert body["end_date_is_calculated"] is False
    assert body["outstanding_balance"] == 12000


def test_closed_loan_has_zero_outstanding_balance(client):
    body = client.post("/api/loans", json={**LOAN, "status": "closed"}).json()
    assert body["outstanding_balance"] == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": ""},
        {"name": "   "},
        {"principal": 0},
        {"principal": -100},
        {"annual_interest_rate": -1},
        {"annual_interest_rate": 101},
        {"tenure_months": 0},
        {"emi_amount": -5},
        {"outstanding_balance": -1},
        {"status": "paid"},
        {"end_date": "2024-12-31"},  # before the start date
        {"status": "closed", "outstanding_balance": 500},
    ],
)
def test_create_loan_rejects_invalid_input(client, overrides):
    response = client.post("/api/loans", json={**LOAN, **overrides})
    assert response.status_code == 422


# ---------- Reading ----------


def test_list_loans_returns_newest_first(client):
    client.post("/api/loans", json={**LOAN, "name": "Older", "start_date": "2024-01-01"})
    client.post("/api/loans", json={**LOAN, "name": "Newer", "start_date": "2025-06-01"})
    names = [loan["name"] for loan in client.get("/api/loans").json()]
    assert names == ["Newer", "Older"]


def test_get_loan_and_unknown_id(client):
    created = client.post("/api/loans", json=LOAN).json()
    assert client.get(f"/api/loans/{created['id']}").json()["name"] == "Phone loan"
    assert client.get("/api/loans/9999").status_code == 404


# ---------- Updating and deleting ----------


def test_update_replaces_the_loan(client):
    created = client.post("/api/loans", json=LOAN).json()
    changed = {**LOAN, "name": "Phone loan (closed)", "status": "closed"}
    response = client.put(f"/api/loans/{created['id']}", json=changed)
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Phone loan (closed)"
    assert body["status"] == "closed"
    assert body["outstanding_balance"] == 0


def test_delete_removes_the_loan(client):
    created = client.post("/api/loans", json=LOAN).json()
    assert client.delete(f"/api/loans/{created['id']}").status_code == 204
    assert client.get(f"/api/loans/{created['id']}").status_code == 404
    assert client.get("/api/loans").json() == []


# ---------- Privacy: users must never see each other's loans ----------


def test_users_cannot_see_or_change_each_others_loans(client):
    created = client.post("/api/loans", json=LOAN).json()
    loan_url = f"/api/loans/{created['id']}"

    login_as(2)
    assert client.get("/api/loans").json() == []
    assert client.get(loan_url).status_code == 404
    assert client.put(loan_url, json=LOAN).status_code == 404
    assert client.delete(loan_url).status_code == 404

    login_as(1)  # the owner still has it, untouched
    assert client.get(loan_url).status_code == 200


# ---------- Date helper ----------


@pytest.mark.parametrize(
    "start, months, expected",
    [
        (date(2025, 1, 15), 12, date(2026, 1, 15)),
        (date(2025, 1, 31), 1, date(2025, 2, 28)),
        (date(2028, 1, 31), 1, date(2028, 2, 29)),  # leap year
        (date(2025, 12, 15), 2, date(2026, 2, 15)),  # crosses a year
    ],
)
def test_add_months(start, months, expected):
    assert add_months(start, months) == expected
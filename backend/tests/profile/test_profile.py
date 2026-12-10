import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.base import Base
from app.database.connection import get_db

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test_profile.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database(monkeypatch):
    monkeypatch.setitem(app.dependency_overrides, get_db, override_get_db)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def register_and_login(email: str, full_name: str = "Test User", password: str = "StrongPass123"):
    reg = client.post(
        "/api/auth/register",
        json={"full_name": full_name, "email": email, "password": password},
    )
    assert reg.status_code == 201
    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": password},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_registration_and_duplicate_email():
    res1 = client.post(
        "/api/auth/register",
        json={"full_name": "Aarav", "email": "aarav@example.com", "password": "Password123"},
    )
    assert res1.status_code == 201

    res2 = client.post(
        "/api/auth/register",
        json={"full_name": "Aarav Duplicate", "email": "aarav@example.com", "password": "Password123"},
    )
    assert res2.status_code == 409


def test_login_valid_and_invalid_credentials():
    client.post(
        "/api/auth/register",
        json={"full_name": "Aarav", "email": "aarav@example.com", "password": "Password123"},
    )

    bad = client.post(
        "/api/auth/login",
        json={"email": "aarav@example.com", "password": "WrongPassword"},
    )
    assert bad.status_code == 401

    good = client.post(
        "/api/auth/login",
        json={"email": "aarav@example.com", "password": "Password123"},
    )
    assert good.status_code == 200
    assert "access_token" in good.json()


def test_reject_negative_financial_inputs():
    headers = register_and_login("neg@example.com")
    res = client.put(
        "/api/profile",
        headers=headers,
        json={
            "monthly_income": -5000,
            "monthly_expenses": 10000,
            "monthly_existing_emi": 0,
            "total_savings": 20000,
            "essential_monthly_expenses": 8000,
        },
    )
    assert res.status_code == 422


def test_dashboard_calculations_and_blueprint_example():
    headers = register_and_login("calc@example.com")
    # Blueprint Section 5 & 10 illustrative values
    put_res = client.put(
        "/api/profile",
        headers=headers,
        json={
            "monthly_income": 40000,
            "monthly_expenses": 22000,
            "monthly_existing_emi": 3000,
            "total_savings": 30000,
            "essential_monthly_expenses": 15000,
        },
    )
    assert put_res.status_code == 200

    dash = client.get("/api/dashboard", headers=headers)
    assert dash.status_code == 200
    data = dash.json()
    assert data["monthly_surplus"] == 15000.0
    assert data["savings_rate"] == 37.5
    assert data["existing_dti"] == 7.5
    assert data["emergency_fund_coverage"] == 2.0


def test_zero_income_edge_case():
    headers = register_and_login("zero@example.com")
    client.put(
        "/api/profile",
        headers=headers,
        json={
            "monthly_income": 0,
            "monthly_expenses": 5000,
            "monthly_existing_emi": 1000,
            "total_savings": 12000,
            "essential_monthly_expenses": 4000,
        },
    )
    dash = client.get("/api/dashboard", headers=headers).json()
    assert dash["monthly_surplus"] == -6000.0
    assert dash["savings_rate"] is None
    assert dash["existing_dti"] is None
    assert dash["emergency_fund_coverage"] == 3.0


def test_user_ownership_isolation():
    user1_headers = register_and_login("user1@example.com")
    user2_headers = register_and_login("user2@example.com")

    # User 1 creates an expense
    exp_res = client.post(
        "/api/expenses",
        headers=user1_headers,
        json={"category": "Rent", "amount": 12000, "is_essential": True},
    )
    assert exp_res.status_code == 201
    expense_id = exp_res.json()["id"]

    # User 2 must not see User 1's expense
    list_u2 = client.get("/api/expenses", headers=user2_headers).json()
    assert list_u2 == []

    # User 2 must not be able to update or delete User 1's expense
    put_u2 = client.put(
        f"/api/expenses/{expense_id}",
        headers=user2_headers,
        json={"amount": 100},
    )
    assert put_u2.status_code == 404

    del_u2 = client.delete(f"/api/expenses/{expense_id}", headers=user2_headers)
    assert del_u2.status_code == 404

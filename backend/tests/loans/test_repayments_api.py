import pytest

LOAN = {
    "name": "Phone loan",
    "principal": 50000,
    "annual_interest_rate": 14,
    "tenure_months": 12,
    "start_date": "2025-01-01",
    "status": "active",
}


def add_loan(client, **overrides):
    response = client.post("/api/loans", json={**LOAN, **overrides})
    assert response.status_code == 201
    return response.json()["id"]


def installment(number, **overrides):
    """A fully paid, on-time installment unless overridden."""
    base = {
        "installment_number": number,
        "due_date": "2025-01-05",
        "amount_due": 4500,
        "paid_date": "2025-01-05",
        "amount_paid": 4500,
    }
    return {**base, **overrides}


def unpaid(number, due_date):
    return {"installment_number": number, "due_date": due_date, "amount_due": 4500}


def post(client, loan_id, payload):
    return client.post(f"/api/loans/{loan_id}/repayments", json=payload)


# ---------- Recording installments ----------


def test_on_time_payment(client):
    loan_id = add_loan(client)
    response = post(client, loan_id, installment(1))
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "paid_on_time"
    assert body["days_delayed"] == 0


def test_late_payment_reports_the_delay(client):
    loan_id = add_loan(client)
    body = post(client, loan_id, installment(1, paid_date="2025-01-15")).json()
    assert body["status"] == "paid_late"
    assert body["days_delayed"] == 10


def test_unpaid_past_due_is_missed(client):
    loan_id = add_loan(client)
    body = post(client, loan_id, unpaid(1, "2020-01-05")).json()
    assert body["status"] == "missed"
    assert body["days_delayed"] > 0
    assert body["overdue_amount"] == 4500


def test_unpaid_future_installment_is_pending(client):
    loan_id = add_loan(client)
    body = post(client, loan_id, unpaid(1, "2099-01-05")).json()
    assert body["status"] == "pending"
    assert body["overdue_amount"] == 0


def test_list_is_ordered_by_installment_number(client):
    loan_id = add_loan(client)
    for number in (3, 1, 2):
        post(client, loan_id, installment(number))
    listed = client.get(f"/api/loans/{loan_id}/repayments").json()
    assert [r["installment_number"] for r in listed] == [1, 2, 3]


# ---------- Validation ----------


def test_duplicate_installment_number_is_rejected(client):
    loan_id = add_loan(client)
    assert post(client, loan_id, installment(1)).status_code == 201
    assert post(client, loan_id, installment(1)).status_code == 409


def test_installment_beyond_the_loan_tenure_is_rejected(client):
    loan_id = add_loan(client)  # 12 months
    assert post(client, loan_id, installment(13)).status_code == 422


@pytest.mark.parametrize(
    "overrides",
    [
        {"amount_due": 0},
        {"installment_number": 0},
        {"paid_date": None},  # money paid but no date
        {"amount_paid": 0},  # a date but no money
        {"amount_paid": -1},
        {"paid_date": "2099-01-01"},  # payment date in the future
    ],
)
def test_invalid_installments_are_rejected(client, overrides):
    loan_id = add_loan(client)
    assert post(client, loan_id, installment(1, **overrides)).status_code == 422


# ---------- Editing and deleting ----------


def test_update_an_installment_once_it_gets_paid(client):
    loan_id = add_loan(client)
    created = post(client, loan_id, unpaid(1, "2025-01-05")).json()
    assert created["status"] == "missed"

    url = f"/api/loans/{loan_id}/repayments/{created['id']}"
    response = client.put(url, json=installment(1, paid_date="2025-02-01"))
    assert response.status_code == 200
    assert response.json()["status"] == "paid_late"


def test_delete_an_installment(client):
    loan_id = add_loan(client)
    created = post(client, loan_id, installment(1)).json()
    url = f"/api/loans/{loan_id}/repayments/{created['id']}"
    assert client.delete(url).status_code == 204
    assert client.get(f"/api/loans/{loan_id}/repayments").json() == []


def test_deleting_a_loan_deletes_its_installments(client):
    loan_id = add_loan(client)
    post(client, loan_id, installment(1))
    assert client.delete(f"/api/loans/{loan_id}").status_code == 204
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["total_installments_recorded"] == 0


# ---------- Privacy ----------


def test_other_users_cannot_touch_installments(client, login_as):
    loan_id = add_loan(client)
    created = post(client, loan_id, installment(1)).json()
    url = f"/api/loans/{loan_id}/repayments"

    login_as(2)
    assert client.get(url).status_code == 404
    assert post(client, loan_id, installment(2)).status_code == 404
    assert client.put(f"{url}/{created['id']}", json=installment(1)).status_code == 404
    assert client.delete(f"{url}/{created['id']}").status_code == 404

    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["total_loans"] == 0
    assert summary["total_installments_recorded"] == 0


# ---------- Summary ----------


def test_summary_matches_the_proposal_example(client):
    """12 installments, 10 on time, 2 delayed, loan closed."""
    loan_id = add_loan(client, status="closed")
    for number in range(1, 13):
        paid_day = 8 if number in (4, 9) else 5  # installments 4 and 9 are late
        response = post(
            client,
            loan_id,
            installment(
                number,
                due_date=f"2025-{number:02d}-05",
                paid_date=f"2025-{number:02d}-{paid_day:02d}",
            ),
        )
        assert response.status_code == 201

    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["history_status"] == "available"
    assert summary["total_loans"] == 1
    assert summary["closed_loans"] == 1
    assert summary["total_installments_recorded"] == 12
    assert summary["on_time_installments"] == 10
    assert summary["delayed_installments"] == 2
    assert summary["on_time_percentage"] == 83.33
    assert summary["total_overdue_amount"] == 0
    assert summary["total_outstanding_balance"] == 0


def test_no_loans_at_all_is_unknown_not_good(client):
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["history_status"] == "none_recorded"
    assert summary["on_time_percentage"] is None
    assert summary["total_loans"] == 0


def test_loans_without_repayment_records_are_unknown_not_missed(client):
    add_loan(client)
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["history_status"] == "none_recorded"
    assert summary["on_time_percentage"] is None
    assert summary["delayed_installments"] == 0
    assert summary["total_loans"] == 1
    assert summary["active_loans"] == 1


def test_pending_installments_are_not_judged(client):
    loan_id = add_loan(client)
    post(client, loan_id, unpaid(1, "2099-01-05"))
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["total_installments_recorded"] == 1
    assert summary["history_status"] == "none_recorded"
    assert summary["on_time_percentage"] is None


def test_overdue_amount_adds_up_missed_and_partial(client):
    loan_id = add_loan(client)
    post(client, loan_id, unpaid(1, "2020-01-05"))  # missed: 4500 overdue
    post(
        client,
        loan_id,
        installment(2, due_date="2020-02-05", paid_date="2020-02-05", amount_paid=1500),
    )  # partial: 3000 overdue
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["delayed_installments"] == 2
    assert summary["on_time_percentage"] == 0
    assert summary["total_overdue_amount"] == 7500


def test_outstanding_balance_never_treats_unknown_as_zero(client):
    add_loan(client, name="Known", outstanding_balance=12000)
    add_loan(client, name="Unknown")  # active, balance not entered
    add_loan(client, name="Finished", status="closed")
    summary = client.get("/api/loans/repayment-summary").json()
    assert summary["total_outstanding_balance"] == 12000
    assert summary["loans_with_unknown_balance"] == 1
    assert summary["active_loans"] == 2
    assert summary["closed_loans"] == 1
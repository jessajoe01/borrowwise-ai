import pytest

from app.modules.loans.balance import estimate_outstanding_balance

# ---------- The maths ----------


def closed_form_balance(principal, rate, months, paid):
    """Textbook formula for the balance after `paid` equal EMIs."""
    growth = 1 + rate / 12 / 100
    return principal * (growth**months - growth**paid) / (growth**months - 1)


def exact_emi(principal, rate, months):
    monthly_rate = rate / 12 / 100
    growth = (1 + monthly_rate) ** months
    return principal * monthly_rate * growth / (growth - 1)


@pytest.mark.parametrize(
    "principal, rate, months, paid",
    [(75000, 12, 24, 12), (500000, 10.5, 60, 17), (2500000, 8.5, 240, 100)],
)
def test_matches_the_textbook_formula_for_regular_payments(principal, rate, months, paid):
    payments = [exact_emi(principal, rate, months)] * paid
    estimate = estimate_outstanding_balance(principal, rate, payments)
    assert estimate == pytest.approx(closed_form_balance(principal, rate, months, paid), abs=0.01)


def test_no_payments_means_the_full_principal_is_owed():
    assert estimate_outstanding_balance(50000, 14, []) == 50000


def test_zero_interest_balance_falls_by_the_amount_paid():
    assert estimate_outstanding_balance(12000, 0, [1000, 1000, 1000]) == 9000


def test_a_part_payment_reduces_the_balance_by_what_was_paid():
    full = estimate_outstanding_balance(50000, 14, [4500])
    part = estimate_outstanding_balance(50000, 14, [1000])
    assert part > full  # paid less, so owes more
    assert part < 50000 * (1 + 0.14 / 12)  # but less than paying nothing


def test_an_unpaid_month_adds_interest():
    after_one = estimate_outstanding_balance(50000, 14, [4500])
    after_missing_next = estimate_outstanding_balance(50000, 14, [4500, 0])
    assert after_missing_next == pytest.approx(after_one * (1 + 0.14 / 12), abs=0.01)


def test_paying_more_than_is_owed_never_gives_a_negative_balance():
    assert estimate_outstanding_balance(10000, 12, [6000, 6000, 6000]) == 0


@pytest.mark.parametrize(
    "args",
    [(0, 12, [100]), (50000, -1, [100]), (50000, 12, [-5])],
)
def test_invalid_inputs_raise_value_error(args):
    with pytest.raises(ValueError):
        estimate_outstanding_balance(*args)


# ---------- Through the API ----------

LOAN = {
    "name": "Phone loan",
    "principal": 50000,
    "annual_interest_rate": 14,
    "tenure_months": 12,
    "start_date": "2025-01-15",
    "status": "active",
}


def add_loan(client, **overrides):
    response = client.post("/api/loans", json={**LOAN, **overrides})
    assert response.status_code == 201
    return response.json()["id"]


def pay(client, loan_id, number, amount_paid=4500):
    """Record a past installment with `amount_paid` actually paid."""
    payload = {
        "installment_number": number,
        "due_date": f"2025-{number + 1:02d}-15",
        "amount_due": 4500,
        "paid_date": f"2025-{number + 1:02d}-15",
        "amount_paid": amount_paid,
    }
    assert client.post(f"/api/loans/{loan_id}/repayments", json=payload).status_code == 201


def skip(client, loan_id, number, due_date):
    """Record an installment with nothing paid."""
    payload = {"installment_number": number, "due_date": due_date, "amount_due": 4500}
    assert client.post(f"/api/loans/{loan_id}/repayments", json=payload).status_code == 201


def get_loan(client, loan_id):
    return client.get(f"/api/loans/{loan_id}").json()


def test_no_balance_and_no_payments_is_unknown(client):
    loan = get_loan(client, add_loan(client))
    assert loan["balance_source"] == "unknown"
    assert loan["effective_outstanding_balance"] is None


def test_entered_balance_is_used_as_is(client):
    loan = get_loan(client, add_loan(client, outstanding_balance=12000))
    assert loan["balance_source"] == "entered"
    assert loan["effective_outstanding_balance"] == 12000


def test_closed_loan_owes_nothing(client):
    loan = get_loan(client, add_loan(client, status="closed"))
    assert loan["balance_source"] == "closed"
    assert loan["effective_outstanding_balance"] == 0


def test_balance_is_estimated_from_paid_installments(client):
    loan_id = add_loan(client)
    for number in (1, 2, 3):
        pay(client, loan_id, number)

    loan = get_loan(client, loan_id)
    assert loan["balance_source"] == "estimated"
    assert loan["recorded_payments_count"] == 3
    assert loan["recorded_payments_total"] == 13500
    assert loan["effective_outstanding_balance"] == estimate_outstanding_balance(
        50000, 14, [4500, 4500, 4500]
    )
    # The entered field stays empty: we never store the estimate
    assert loan["outstanding_balance"] is None


def test_part_payments_count_toward_the_estimate(client):
    loan_id = add_loan(client)
    pay(client, loan_id, 1, amount_paid=1000)

    loan = get_loan(client, loan_id)
    assert loan["balance_source"] == "estimated"
    assert loan["effective_outstanding_balance"] == estimate_outstanding_balance(
        50000, 14, [1000]
    )


def test_a_missed_installment_after_a_payment_adds_interest(client):
    loan_id = add_loan(client)
    pay(client, loan_id, 1)
    skip(client, loan_id, 2, "2025-03-15")  # due in the past, nothing paid

    loan = get_loan(client, loan_id)
    assert loan["effective_outstanding_balance"] == estimate_outstanding_balance(
        50000, 14, [4500, 0]
    )


def test_upcoming_unpaid_installments_are_ignored(client):
    loan_id = add_loan(client)
    pay(client, loan_id, 1)
    skip(client, loan_id, 2, "2099-01-15")  # not due yet

    loan = get_loan(client, loan_id)
    assert loan["effective_outstanding_balance"] == estimate_outstanding_balance(
        50000, 14, [4500]
    )


def test_only_missed_installments_is_not_enough_to_estimate(client):
    loan_id = add_loan(client)
    skip(client, loan_id, 1, "2025-02-15")

    loan = get_loan(client, loan_id)
    assert loan["balance_source"] == "unknown"
    assert loan["effective_outstanding_balance"] is None


def test_the_estimate_updates_as_payments_are_recorded(client):
    loan_id = add_loan(client)
    pay(client, loan_id, 1)
    first = get_loan(client, loan_id)["effective_outstanding_balance"]
    pay(client, loan_id, 2)
    second = get_loan(client, loan_id)["effective_outstanding_balance"]
    assert second < first


def test_an_entered_balance_beats_the_estimate(client):
    loan_id = add_loan(client, outstanding_balance=20000)
    pay(client, loan_id, 1)
    loan = get_loan(client, loan_id)
    assert loan["balance_source"] == "entered"
    assert loan["effective_outstanding_balance"] == 20000


def test_summary_includes_estimates_and_says_how_many(client):
    estimated_id = add_loan(client, name="Estimated")
    for number in (1, 2, 3):
        pay(client, estimated_id, number)
    add_loan(client, name="Entered", outstanding_balance=10000)
    add_loan(client, name="Unknown")

    summary = client.get("/api/loans/repayment-summary").json()
    expected = estimate_outstanding_balance(50000, 14, [4500, 4500, 4500]) + 10000
    assert summary["total_outstanding_balance"] == pytest.approx(expected, abs=0.01)
    assert summary["loans_with_estimated_balance"] == 1
    assert summary["loans_with_unknown_balance"] == 1
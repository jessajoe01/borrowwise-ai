from datetime import date

import pytest

from app.modules.loans.repayment_logic import derive_installment_state

TODAY = date(2026, 6, 15)


def state(due, paid=None, amount_due=4500, amount_paid=0):
    return derive_installment_state(due, paid, amount_due, amount_paid, TODAY)


def test_paid_on_the_due_date_is_on_time():
    result = state(date(2026, 5, 5), date(2026, 5, 5), amount_paid=4500)
    assert (result.status, result.days_delayed, result.overdue_amount) == (
        "paid_on_time",
        0,
        0,
    )


def test_paid_early_is_on_time():
    result = state(date(2026, 5, 5), date(2026, 5, 1), amount_paid=4500)
    assert result.status == "paid_on_time"
    assert result.days_delayed == 0


def test_paid_late_reports_days_of_delay():
    result = state(date(2026, 5, 5), date(2026, 5, 15), amount_paid=4500)
    assert result.status == "paid_late"
    assert result.days_delayed == 10
    assert result.overdue_amount == 0


def test_unpaid_and_overdue_is_missed():
    result = state(date(2026, 6, 5))
    assert result.status == "missed"
    assert result.days_delayed == 10
    assert result.overdue_amount == 4500


def test_part_paid_and_overdue_is_partial_with_remainder_overdue():
    result = state(date(2026, 6, 5), date(2026, 6, 6), amount_paid=1500)
    assert result.status == "partial"
    assert result.days_delayed == 10
    assert result.overdue_amount == 3000


def test_unpaid_but_not_yet_due_is_pending():
    result = state(date(2026, 7, 5))
    assert (result.status, result.days_delayed, result.overdue_amount) == ("pending", 0, 0)


def test_due_today_is_still_pending():
    assert state(TODAY).status == "pending"


def test_part_paid_but_not_yet_due_is_pending():
    result = state(date(2026, 7, 5), date(2026, 6, 10), amount_paid=1000)
    assert result.status == "pending"
    assert result.overdue_amount == 0


def test_paying_slightly_more_than_due_counts_as_fully_paid():
    result = state(date(2026, 5, 5), date(2026, 5, 5), amount_paid=4600)
    assert result.status == "paid_on_time"


def test_decimal_amounts_that_match_are_fully_paid():
    result = derive_installment_state(
        date(2026, 5, 5), date(2026, 5, 5), 3530.51, 3530.51, TODAY
    )
    assert result.status == "paid_on_time"


def test_result_depends_on_today_not_on_stored_state():
    due = date(2026, 6, 20)
    assert derive_installment_state(due, None, 4500, 0, date(2026, 6, 15)).status == "pending"
    assert derive_installment_state(due, None, 4500, 0, date(2026, 6, 25)).status == "missed"
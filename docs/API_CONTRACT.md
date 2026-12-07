# API contract (schema version 1.0)

The shapes in `backend/app/shared/schemas/contracts.py` are the source of
truth. This document explains them. Changing a shared shape needs agreement
from all three members.

## Conventions

| Item | Rule |
|---|---|
| Base path | `/api` |
| Format | JSON, `snake_case` field names |
| Auth | `Authorization: Bearer <token>` on every route except register and login |
| Money | INR, numbers rounded to 2 decimals |
| Rates | Percent per year (`12` = 12%) |
| Dates | ISO 8601 (`2026-12-04`); timestamps stored in UTC |
| IDs | Integers |
| Errors | `{"detail": "..."}`; validation errors return 422 |
| Ownership | A user can only read or change their own records |

## Money convention

`monthly_expenses` is living costs only and **excludes** loan EMIs.

    monthly_surplus = monthly_income - monthly_expenses - monthly_existing_emi

## Shared shapes

### ProfileSnapshot (Member 1)

```json
{
  "monthly_income": 40000,
  "monthly_expenses": 22000,
  "monthly_existing_emi": 3000,
  "total_savings": 30000,
  "essential_monthly_expenses": 15000,
  "as_of": "2026-12-04"
}
```

`essential_monthly_expenses` may be `null` (unknown). Do not guess it.

### LoanCalculation (Member 2)

```json
{
  "principal": 75000,
  "annual_interest_rate": 12,
  "tenure_months": 24,
  "processing_fee": 0,
  "monthly_emi": 3530.51,
  "total_repayment": 84732.24,
  "total_interest": 9732.24
}
```

### AffordabilityImpact (Member 2)

Numbers only. It never says "approved" or "risky".

```json
{
  "monthly_surplus_before": 15000,
  "monthly_surplus_after": 11469.49,
  "emi_to_income_percent": 8.83,
  "debt_to_income_before_percent": 7.5,
  "debt_to_income_after_percent": 16.33,
  "emergency_fund_months": 2.0,
  "missing_information": []
}
```

Values that cannot be calculated are `null`, with the reason listed in
`missing_information`.

### RepaymentSummary (Member 2)

```json
{
  "history_status": "available",
  "total_loans": 1,
  "active_loans": 0,
  "closed_loans": 1,
  "defaulted_loans": 0,
  "total_installments_recorded": 12,
  "on_time_installments": 10,
  "delayed_installments": 2,
  "on_time_percentage": 83.33,
  "total_overdue_amount": 0,
  "total_outstanding_balance": 0,
  "loans_with_unknown_balance": 0
}
```

`history_status: "none_recorded"` means no installments have been judged yet. This is unknown, not good and not bad. A user with loans but no repayment records is also none_recorded.

## Python functions shared between modules

Modules call each other's **Python functions**, not each other's HTTP routes.
Nobody re-implements another module's logic (especially EMI maths).

| Owner | Function | Location | Returns |
|---|---|---|---|
| Member 1 | `get_profile_snapshot(db, user_id)` | `modules/profile/service.py` | `ProfileSnapshot` |
| Member 2 | `calculate_loan(principal, annual_interest_rate, tenure_months, processing_fee=0.0)` | `modules/loans/finance_engine.py` | `LoanCalculation` |
| Member 2 | `compare_scenarios(scenarios)` | `modules/loans/finance_engine.py` | list of `LoanCalculation` |
| Member 2 | `get_repayment_summary(db, user_id)` | `modules/loans/service.py` | `RepaymentSummary` |
| Member 2 | `calculate_affordability(profile, monthly_emi)` | `modules/loans/affordability.py` | `AffordabilityImpact` |

Until the real functions exist, build against mock data that uses these shapes.

## Endpoints

### Member 1: profile and dashboard

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register |
| POST | `/api/auth/login` | Log in |
| GET | `/api/profile` | Get profile |
| PUT | `/api/profile` | Update profile |
| GET | `/api/dashboard` | Dashboard metrics |
| POST | `/api/expenses` | Add expense |
| GET | `/api/expenses` | List expenses |
| PUT | `/api/expenses/{id}` | Update expense |
| DELETE | `/api/expenses/{id}` | Delete expense |

### Member 2: loans and simulator

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/loans` | Add loan |
| GET | `/api/loans` | List loans |
| GET | `/api/loans/{id}` | Loan details |
| PUT | `/api/loans/{id}` | Update loan |
| DELETE | `/api/loans/{id}` | Delete loan |
| POST | `/api/loans/{id}/repayments` | Record repayment |
| GET | `/api/loans/{id}/repayments` | List repayments |
| POST | `/api/loans/simulate` | Calculate a proposed loan |
| POST | `/api/loans/compare` | Compare loan scenarios |
| GET | `/api/loans/repayment-summary` | Borrowing history summary |
| PUT | `/api/loans/{id}/repayments/{repayment_id}` | Update an installment |
| DELETE | `/api/loans/{id}/repayments/{repayment_id}` | Delete an installment |

### Member 3: AI assessment and audit

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/assessments` | Start assessment |
| GET | `/api/assessments` | List assessments |
| GET | `/api/assessments/{id}` | Get assessment |
| GET | `/api/assessments/{id}/findings` | Get findings |
| GET | `/api/assessments/{id}/audit` | Get audit trail |
| POST | `/api/assessments/{id}/scenarios` | Request extra scenario analysis |
| GET | `/api/assessments/{id}/status` | Execution status |
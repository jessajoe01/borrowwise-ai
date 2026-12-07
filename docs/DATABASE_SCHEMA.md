# Database schema (draft v1)

SQLite during development, PostgreSQL later. Every model inherits from
`app.database.base.Base` and lives in its owner's `models.py`.
Every user-owned table has a `user_id` that references `users.id`.

Money columns are floats rounded to 2 decimals. A
production system should use exact decimals or integer paise.

## Member 1

**users**: `id`, `email` (unique), `hashed_password`, `full_name`, `created_at`

**financial_profiles**: `id`, `user_id`, `monthly_income`, `monthly_expenses`,
`essential_monthly_expenses` (nullable), `monthly_existing_emi`,
`total_savings`, `updated_at`

**expense_categories**: `id`, `user_id`, `name`, `amount`, `is_essential`

## Member 2

**loans**: `id`, `user_id` (foreign key to `users.id` once Member 1's table
exists), `name`, `purpose`, `principal`, `annual_interest_rate`,
`tenure_months`, `emi_amount`, `start_date`, `end_date`,
`outstanding_balance` (nullable: unknown; 0 for closed loans),
`status` (`active` | `closed` | `defaulted`), `emi_is_calculated`,
`end_date_is_calculated`, `created_at`

**repayments**: `id`, `loan_id` (cascade delete), `installment_number`
(unique per loan), `due_date`, `paid_date` (nullable), `amount_due`,
`amount_paid`, `created_at`. Status and days of delay are **calculated when
read**, not stored, because they change as time passes.

**scenarios**: `id`, `user_id`, `name`, `principal`, `annual_interest_rate`,
`tenure_months`, `processing_fee`, `monthly_emi`, `total_repayment`,
`total_interest`, `assessment_id` (nullable), `created_at`

Previous and active loans go in `loans`. Proposed or simulated loans go in
`scenarios`.

## Member 3

**assessments**: `id`, `user_id`, `status`, `input_snapshot` (JSON copy of the
profile, loan and repayment summary used), `snapshot_hash`, `policy_version`,
`overall_assessment`, `created_at`, `completed_at`

**assessment_findings**: `id`, `assessment_id`, `category`, `severity`,
`description`, `metric_name`, `metric_value`, `threshold`, `source_ref`,
`suggested_action`

**audit_logs**: `id`, `assessment_id`, `event_type`, `actor`, `details` (JSON),
`created_at`. Append-only: never update or delete rows.

## Rules

1. Assessments save a **snapshot** of the data they used. Editing a profile
   later must never change an old assessment.
2. Repayments are separate rows, not a stored "score".
3. Findings are structured rows, not just a paragraph of AI text.
4. Changed a model locally? SQLite will not alter existing tables. Delete
   `backend/borrowwise.db` and restart the server to rebuild it.
5. Do not edit another member's `models.py`. Ask them.
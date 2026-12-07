from collections import Counter
from datetime import date

from sqlalchemy.orm import Session

from app.modules.loans import crud, repayment_crud
from app.modules.loans.affordability import calculate_affordability
from app.modules.loans.finance_engine import calculate_loan
from app.modules.loans.models import Repayment
from app.modules.loans.repayment_logic import derive_installment_state
from app.modules.loans.repayment_schemas import RepaymentOut
from app.modules.loans.schemas import ComparisonResult, LoanInput, SimulationResult
from app.shared.schemas.contracts import ProfileSnapshot, RepaymentSummary

FEE_NOT_ENTERED_NOTE = (
    "No processing fee or other charges were entered. "
    "The real cost of borrowing may be higher."
)


# ---------- Simulator ----------


def simulate_loan(
    loan_input: LoanInput, financial_context: ProfileSnapshot | None = None
) -> SimulationResult:
    loan = calculate_loan(
        principal=loan_input.principal,
        annual_interest_rate=loan_input.annual_interest_rate,
        tenure_months=loan_input.tenure_months,
        processing_fee=loan_input.processing_fee or 0.0,
    )

    notes: list[str] = []
    if loan_input.processing_fee is None:
        notes.append(FEE_NOT_ENTERED_NOTE)

    affordability = None
    if financial_context is not None:
        affordability = calculate_affordability(financial_context, loan.monthly_emi)

    return SimulationResult(
        label=loan_input.label,
        loan=loan,
        total_borrowing_cost=round(loan.total_interest + loan.processing_fee, 2),
        affordability=affordability,
        notes=notes,
    )


def compare_loans(
    scenarios: list[LoanInput], financial_context: ProfileSnapshot | None = None
) -> ComparisonResult:
    results = [simulate_loan(scenario, financial_context) for scenario in scenarios]
    positions = range(len(results))

    # min/max return the first match, so ties go to the earlier scenario
    lowest_emi = min(positions, key=lambda i: results[i].loan.monthly_emi)
    lowest_cost = min(positions, key=lambda i: results[i].total_borrowing_cost)

    highest_surplus = None
    if financial_context is not None:
        highest_surplus = max(
            positions, key=lambda i: results[i].affordability.monthly_surplus_after
        )

    return ComparisonResult(
        results=results,
        lowest_emi_index=lowest_emi,
        lowest_total_cost_index=lowest_cost,
        highest_surplus_index=highest_surplus,
    )


# ---------- Repayments ----------


def describe_repayment(repayment: Repayment, today: date | None = None) -> RepaymentOut:
    """A stored installment plus its calculated status."""
    today = today or date.today()
    state = derive_installment_state(
        due_date=repayment.due_date,
        paid_date=repayment.paid_date,
        amount_due=repayment.amount_due,
        amount_paid=repayment.amount_paid,
        today=today,
    )
    return RepaymentOut(
        id=repayment.id,
        loan_id=repayment.loan_id,
        installment_number=repayment.installment_number,
        due_date=repayment.due_date,
        paid_date=repayment.paid_date,
        amount_due=repayment.amount_due,
        amount_paid=repayment.amount_paid,
        status=state.status,
        days_delayed=state.days_delayed,
        overdue_amount=state.overdue_amount,
    )


def get_repayment_summary(
    db: Session, user_id: int, today: date | None = None
) -> RepaymentSummary:
    """
    Summary of a user's borrowing history (see contracts.RepaymentSummary).
    Called by the AI assessment (Member 3) and by the Loans page.
    """
    today = today or date.today()
    loans = crud.list_loans(db, user_id)
    installments = repayment_crud.list_for_user(db, user_id)

    loans_by_status = Counter(loan.status for loan in loans)

    on_time = 0
    delayed = 0
    overdue_amount = 0.0
    for installment in installments:
        described = describe_repayment(installment, today)
        if described.status == "paid_on_time":
            on_time += 1
        elif described.status != "pending":
            delayed += 1  # paid_late, partial or missed
        overdue_amount += described.overdue_amount

    judged = on_time + delayed
    on_time_percentage = round(on_time / judged * 100, 2) if judged else None

    # Balances of loans still being paid: entered, or estimated from payments
    owing = [loan for loan in loans if loan.status in ("active", "defaulted")]
    known_balances = [
        loan.effective_outstanding_balance
        for loan in owing
        if loan.effective_outstanding_balance is not None
    ]
    estimated_count = sum(1 for loan in owing if loan.balance_source == "estimated")

    return RepaymentSummary(
        history_status="available" if judged else "none_recorded",
        total_loans=len(loans),
        active_loans=loans_by_status["active"],
        closed_loans=loans_by_status["closed"],
        defaulted_loans=loans_by_status["defaulted"],
        total_installments_recorded=len(installments),
        on_time_installments=on_time,
        delayed_installments=delayed,
        on_time_percentage=on_time_percentage,
        total_overdue_amount=round(overdue_amount, 2),
        total_outstanding_balance=round(sum(known_balances), 2),
        loans_with_unknown_balance=len(owing) - len(known_balances),
        loans_with_estimated_balance=estimated_count,
    )
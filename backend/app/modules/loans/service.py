from app.modules.loans.affordability import calculate_affordability
from app.modules.loans.finance_engine import calculate_loan
from app.modules.loans.schemas import ComparisonResult, LoanInput, SimulationResult
from app.shared.schemas.contracts import ProfileSnapshot

FEE_NOT_ENTERED_NOTE = (
    "No processing fee or other charges were entered. "
    "The real cost of borrowing may be higher."
)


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
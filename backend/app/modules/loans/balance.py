"""
Estimated outstanding balance (owned by Member 2).

Replays the payments a user recorded, month by month, the way a lender's
ledger does: add a month of interest, then subtract what was paid.
"""


def estimate_outstanding_balance(
    principal: float,
    annual_interest_rate: float,
    payments: list[float],
) -> float:
    """
    `payments` is the amount paid for each elapsed installment, oldest first.
    Use 0 for an installment that was due but not paid: interest still builds up.
    """
    if principal <= 0:
        raise ValueError("The principal must be greater than zero.")
    if annual_interest_rate < 0:
        raise ValueError("The interest rate cannot be negative.")
    if any(payment < 0 for payment in payments):
        raise ValueError("A payment cannot be negative.")

    monthly_rate = annual_interest_rate / 12 / 100
    balance = principal
    for payment in payments:
        balance = balance * (1 + monthly_rate) - payment
        if balance <= 0:
            return 0.0  # fully repaid
    return round(balance, 2)
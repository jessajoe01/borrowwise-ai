POLICY_VERSION = "1.0"


def evaluate_policy(affordability: dict) -> list[dict]:
    findings = []

    surplus = affordability.get("monthly_surplus_after")
    dti = affordability.get("debt_to_income_after_percent")
    emergency_months = affordability.get("emergency_fund_months")

    if surplus is not None and surplus < 0:
        findings.append({
            "category": "cash_flow",
            "severity": "warning",
            "description": (
                "The estimated monthly budget becomes negative after "
                "including the proposed EMI."
            ),
            "metric_name": "monthly_surplus_after",
            "metric_value": str(surplus),
            "threshold": "Below 0 INR",
            "source_ref": "affordability.monthly_surplus_after",
            "suggested_action": (
                "Consider a smaller loan, reducing expenses, or postponing "
                "the borrowing decision."
            ),
        })
    elif surplus is not None and surplus == 0:
        findings.append({
            "category": "cash_flow",
            "severity": "warning",
            "description": (
                "The estimated budget has no monthly surplus after the "
                "proposed EMI, leaving no room for unexpected expenses."
            ),
            "metric_name": "monthly_surplus_after",
            "metric_value": str(surplus),
            "threshold": "At or below 0 INR",
            "source_ref": "affordability.monthly_surplus_after",
            "suggested_action": "Compare a smaller loan amount or a later start.",
        })

    if dti is not None and dti >= 40:
        findings.append({
            "category": "debt_load",
            "severity": "warning",
            "description": (
                "Existing and proposed EMIs together would use at least "
                "40% of the recorded monthly income."
            ),
            "metric_name": "debt_to_income_after_percent",
            "metric_value": str(dti),
            "threshold": "40% review prompt",
            "source_ref": "affordability.debt_to_income_after_percent",
            "suggested_action": (
                "Review the budget carefully and compare lower borrowing "
                "amounts. This prompt is not a lender rule."
            ),
        })

    if emergency_months is not None and emergency_months < 3:
        findings.append({
            "category": "emergency_reserve",
            "severity": "info",
            "description": (
                "Recorded savings cover less than three months of the "
                "provided essential monthly expenses."
            ),
            "metric_name": "emergency_fund_months",
            "metric_value": str(emergency_months),
            "threshold": "3 months review prompt",
            "source_ref": "affordability.emergency_fund_months",
            "suggested_action": (
                "Consider whether you can maintain an emergency reserve "
                "before taking on a new monthly payment."
            ),
        })

    for missing in affordability.get("missing_information", []):
        findings.append({
            "category": "data_quality",
            "severity": "info",
            "description": missing,
            "metric_name": None,
            "metric_value": None,
            "threshold": None,
            "source_ref": "affordability.missing_information",
            "suggested_action": (
                "Provide the missing information if it is available."
            ),
        })

    if not findings:
        findings.append({
            "category": "review",
            "severity": "info",
            "description": (
                "No configured review prompt was triggered by the available "
                "metrics. This does not guarantee that borrowing is suitable."
            ),
            "metric_name": None,
            "metric_value": None,
            "threshold": None,
            "source_ref": "assessment_policy",
            "suggested_action": (
                "Review the full repayment cost, assumptions and alternative "
                "scenarios before deciding."
            ),
        })

    return findings
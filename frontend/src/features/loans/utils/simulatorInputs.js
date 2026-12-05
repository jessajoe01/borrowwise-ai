export const MAX_TENURE_MONTHS = 480
export const MAX_ANNUAL_RATE = 100

export const DEFAULT_LOAN = {
  principal: '75000',
  rate: '12',
  months: '24',
  fee: '',
}

// Sample figures so the page looks alive. The user replaces them.
export const DEFAULT_FINANCES = {
  income: '40000',
  expenses: '22000',
  existingEmi: '3000',
  savings: '30000',
  essential: '15000',
}

// blank -> null, not a number -> NaN, otherwise the number. Commas are allowed.
export function parseNumber(text) {
  const cleaned = String(text).replace(/,/g, '').trim()
  if (cleaned === '') return null
  const value = Number(cleaned)
  return Number.isFinite(value) ? value : NaN
}

export function validateLoanForm(loan) {
  const principal = parseNumber(loan.principal)
  const rate = parseNumber(loan.rate)
  const months = parseNumber(loan.months)
  const fee = parseNumber(loan.fee)
  const errors = {}

  if (Number.isNaN(principal) || (principal !== null && principal <= 0)) {
    errors.principal = 'Enter an amount greater than 0.'
  }
  if (Number.isNaN(rate) || (rate !== null && (rate < 0 || rate > MAX_ANNUAL_RATE))) {
    errors.rate = `Enter a rate between 0 and ${MAX_ANNUAL_RATE}.`
  }
  if (
    Number.isNaN(months) ||
    (months !== null &&
      (!Number.isInteger(months) || months < 1 || months > MAX_TENURE_MONTHS))
  ) {
    errors.months = `Enter a whole number of months, from 1 to ${MAX_TENURE_MONTHS}.`
  }
  if (Number.isNaN(fee) || (fee !== null && fee < 0)) {
    errors.fee = 'Enter 0 or more, or leave it blank.'
  }

  const complete =
    principal !== null &&
    rate !== null &&
    months !== null &&
    Object.keys(errors).length === 0

  return { errors, complete, values: { principal, rate, months, fee } }
}

export function validateFinanceForm(finances) {
  const errors = {}
  const values = {}

  for (const key of Object.keys(finances)) {
    const value = parseNumber(finances[key])
    values[key] = value
    if (Number.isNaN(value) || (value !== null && value < 0)) {
      errors[key] = 'Enter 0 or more.'
    }
  }

  const complete =
    Object.keys(errors).length === 0 &&
    values.income !== null &&
    values.expenses !== null

  return { errors, complete, values }
}

// Round to a sensible step so "borrow less" gives a tidy figure like 60,000
function niceRound(value) {
  const step = value >= 100000 ? 5000 : value >= 10000 ? 1000 : value >= 1000 ? 100 : 1
  return Math.max(step, Math.round(value / step) * step)
}

function buildScenarios(base) {
  return [
    { ...base, label: 'Your proposal' },
    { ...base, label: 'Borrow less', principal: niceRound(base.principal * 0.8) },
    {
      ...base,
      label: 'Longer tenure',
      tenure_months: Math.min(base.tenure_months + 12, MAX_TENURE_MONTHS),
    },
  ]
}

// Returns the two API requests, or { simulate: null, compare: null } if the
// loan inputs are not ready yet.
export function buildRequests(loan, finances) {
  const loanCheck = validateLoanForm(loan)
  if (!loanCheck.complete) return { simulate: null, compare: null }

  const { principal, rate, months, fee } = loanCheck.values
  const base = {
    principal,
    annual_interest_rate: rate,
    tenure_months: months,
  }
  if (fee !== null) base.processing_fee = fee

  const financeCheck = validateFinanceForm(finances)
  const v = financeCheck.values
  const context = financeCheck.complete
    ? {
        monthly_income: v.income,
        monthly_expenses: v.expenses,
        monthly_existing_emi: v.existingEmi ?? 0,
        total_savings: v.savings ?? 0,
        // null means "not provided". The backend reports it instead of guessing.
        essential_monthly_expenses: v.essential,
      }
    : null

  return {
    simulate: context ? { ...base, financial_context: context } : base,
    compare: {
      scenarios: buildScenarios(base),
      ...(context && { financial_context: context }),
    },
  }
}
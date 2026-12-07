import {
  MAX_ANNUAL_RATE,
  MAX_TENURE_MONTHS,
  parseNumber,
} from './simulatorInputs'

const isBad = (value) => value === null || Number.isNaN(value)

// Today's date as YYYY-MM-DD in the user's own time zone
export function todayISO() {
  const now = new Date()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

// "2025-01-31" + 1 month -> "2025-02-28" (same rule as the backend)
export function addMonthsISO(iso, months) {
  const [year, month, day] = iso.split('-').map(Number)
  const index = month - 1 + months
  const newYear = year + Math.floor(index / 12)
  const newMonth = (index % 12) + 1
  const lastDay = new Date(newYear, newMonth, 0).getDate()
  const newDay = Math.min(day, lastDay)
  return `${newYear}-${String(newMonth).padStart(2, '0')}-${String(newDay).padStart(2, '0')}`
}

// ---------- Loan form ----------

export const EMPTY_LOAN_FORM = {
  name: '',
  purpose: '',
  principal: '',
  rate: '',
  months: '',
  emi: '',
  startDate: '',
  endDate: '',
  outstanding: '',
  status: 'active',
}

// Calculated values are shown blank again, so saving keeps them calculated
export function loanToForm(loan) {
  return {
    name: loan.name,
    purpose: loan.purpose ?? '',
    principal: String(loan.principal),
    rate: String(loan.annual_interest_rate),
    months: String(loan.tenure_months),
    emi: loan.emi_is_calculated ? '' : String(loan.emi_amount),
    startDate: loan.start_date,
    endDate: loan.end_date_is_calculated ? '' : (loan.end_date ?? ''),
    outstanding:
      loan.outstanding_balance === null ? '' : String(loan.outstanding_balance),
    status: loan.status,
  }
}

export function validateLoanRecord(form) {
  const errors = {}

  const name = form.name.trim()
  if (!name) errors.name = 'Give the loan a name.'
  else if (name.length > 100) errors.name = 'Keep the name under 100 characters.'

  if (form.purpose.trim().length > 200) {
    errors.purpose = 'Keep this under 200 characters.'
  }

  const principal = parseNumber(form.principal)
  if (isBad(principal) || principal <= 0) {
    errors.principal = 'Enter the amount you borrowed.'
  }

  const rate = parseNumber(form.rate)
  if (isBad(rate) || rate < 0 || rate > MAX_ANNUAL_RATE) {
    errors.rate = `Enter a rate between 0 and ${MAX_ANNUAL_RATE}.`
  }

  const months = parseNumber(form.months)
  if (
    isBad(months) ||
    !Number.isInteger(months) ||
    months < 1 ||
    months > MAX_TENURE_MONTHS
  ) {
    errors.months = `Enter a whole number of months, from 1 to ${MAX_TENURE_MONTHS}.`
  }

  const emi = parseNumber(form.emi)
  if (Number.isNaN(emi) || (emi !== null && emi <= 0)) {
    errors.emi = 'Enter an amount above 0, or leave it blank.'
  }

  const outstanding = parseNumber(form.outstanding)
  if (Number.isNaN(outstanding) || (outstanding !== null && outstanding < 0)) {
    errors.outstanding = 'Enter 0 or more, or leave it blank.'
  } else if (form.status === 'closed' && outstanding !== null && outstanding > 0) {
    errors.outstanding = 'A closed loan cannot have a balance. Leave it blank or enter 0.'
  }

  if (!form.startDate) {
    errors.startDate = 'Enter when the loan started.'
  }
  if (form.endDate && form.startDate && form.endDate < form.startDate) {
    errors.endDate = 'The end date cannot be before the start date.'
  }

  if (Object.keys(errors).length > 0) return { errors, payload: null }

  return {
    errors,
    payload: {
      name,
      purpose: form.purpose.trim() || null,
      principal,
      annual_interest_rate: rate,
      tenure_months: months,
      emi_amount: emi, // null = the backend calculates it
      start_date: form.startDate,
      end_date: form.endDate || null, // null = the backend works it out
      outstanding_balance: outstanding, // null = unknown
      status: form.status,
    },
  }
}

// ---------- Installment form ----------

export function emptyRepaymentForm(loan, number) {
  return {
    number: String(number),
    // A suggestion only: the first installment falls one month after the start
    dueDate: addMonthsISO(loan.start_date, number),
    amountDue: String(loan.emi_amount),
    paidDate: '',
    amountPaid: '',
  }
}

export function repaymentToForm(repayment) {
  return {
    number: String(repayment.installment_number),
    dueDate: repayment.due_date,
    amountDue: String(repayment.amount_due),
    paidDate: repayment.paid_date ?? '',
    amountPaid: repayment.paid_date ? String(repayment.amount_paid) : '',
  }
}

export function validateRepayment(form, loan) {
  const errors = {}

  const number = parseNumber(form.number)
  if (
    isBad(number) ||
    !Number.isInteger(number) ||
    number < 1 ||
    number > loan.tenure_months
  ) {
    errors.number = `Enter a number from 1 to ${loan.tenure_months}.`
  }

  if (!form.dueDate) errors.dueDate = 'Enter the due date.'

  const amountDue = parseNumber(form.amountDue)
  if (isBad(amountDue) || amountDue <= 0) {
    errors.amountDue = 'Enter the amount due.'
  }

  const amountPaid = parseNumber(form.amountPaid)
  if (Number.isNaN(amountPaid) || (amountPaid !== null && amountPaid < 0)) {
    errors.amountPaid = 'Enter 0 or more, or leave it blank.'
  }

  const hasPaidDate = Boolean(form.paidDate)
  const hasAmountPaid = amountPaid !== null && !Number.isNaN(amountPaid) && amountPaid > 0

  if (hasPaidDate && !hasAmountPaid && !errors.amountPaid) {
    errors.amountPaid = 'Enter the amount paid, or clear the payment date.'
  }
  if (hasAmountPaid && !hasPaidDate) {
    errors.paidDate = 'Enter the date the payment was made.'
  }
  if (hasPaidDate && form.paidDate > todayISO()) {
    errors.paidDate = 'The payment date cannot be in the future.'
  }

  if (Object.keys(errors).length > 0) return { errors, payload: null }

  return {
    errors,
    payload: {
      installment_number: number,
      due_date: form.dueDate,
      amount_due: amountDue,
      // Leaving both out means "not paid yet"
      ...(hasPaidDate && { paid_date: form.paidDate, amount_paid: amountPaid }),
    },
  }
}
import { useState } from 'react'
import Button from '../../../components/common/Button'
import Field from '../../../components/common/Field'
import Panel from '../../../components/common/Panel'
import StatusChip from '../../../components/common/StatusChip'
import {
  EMPTY_LOAN_FORM,
  loanToForm,
  validateLoanRecord,
} from '../utils/loanForms'

export default function LoanForm({ loan, onSubmit, onCancel }) {
  const [form, setForm] = useState(loan ? loanToForm(loan) : EMPTY_LOAN_FORM)
  const [errors, setErrors] = useState({})
  const [saving, setSaving] = useState(false)
  const [submitError, setSubmitError] = useState(null)

  const field = (name) => ({
    name,
    value: form[name],
    error: errors[name],
    onChange: (event) =>
      setForm((previous) => ({ ...previous, [name]: event.target.value })),
  })

  async function handleSubmit(event) {
    event.preventDefault()
    const { errors: found, payload } = validateLoanRecord(form)
    setErrors(found)
    if (!payload) return

    setSaving(true)
    setSubmitError(null)
    try {
      await onSubmit(payload)
    } catch (error) {
      setSubmitError(error.message)
      setSaving(false)
    }
  }

  return (
    <Panel title={loan ? 'Edit loan' : 'Add a loan'}>
      <form onSubmit={handleSubmit} noValidate>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <Field
              label="Loan name"
              inputMode="text"
              placeholder="e.g. Phone loan"
              {...field('name')}
            />
          </div>
          <div className="sm:col-span-2">
            <Field
              label="What it was for"
              optional
              inputMode="text"
              {...field('purpose')}
            />
          </div>

          <Field label="Amount borrowed" prefix="₹" {...field('principal')} />
          <Field label="Interest rate" suffix="% a year" {...field('rate')} />
          <Field label="Tenure" suffix="months" {...field('months')} />
          <Field
            label="Monthly EMI"
            prefix="₹"
            optional
            hint="Leave blank and we'll calculate it, marked as an estimate."
            {...field('emi')}
          />

          <Field label="Start date" type="date" {...field('startDate')} />
          <Field
            label="End date"
            type="date"
            optional
            hint="Leave blank and we'll work it out from the start date."
            {...field('endDate')}
          />

          <Field
            label="Still owed"
            prefix="₹"
            optional
            hint="Leave blank and we'll estimate it once you record paid installments."
            {...field('outstanding')}
          />

          <div>
            <label htmlFor="loan-status" className="mb-1.5 block text-sm font-medium">
              Status
            </label>
            <select
              id="loan-status"
              value={form.status}
              onChange={(event) =>
                setForm((previous) => ({ ...previous, status: event.target.value }))
              }
              className="w-full rounded-lg border border-line bg-surface px-3 py-2.5 focus:border-petrol-600 focus:ring-2 focus:ring-petrol-600/20 focus:outline-none"
            >
              <option value="active">Active (still paying)</option>
              <option value="closed">Closed (fully repaid)</option>
              <option value="defaulted">Defaulted</option>
            </select>
          </div>
        </div>

        {submitError && (
          <div className="mt-4">
            <StatusChip tone="risk">{submitError}</StatusChip>
          </div>
        )}

        <div className="mt-6 flex gap-3">
          <Button type="submit" disabled={saving}>
            {saving ? 'Saving...' : loan ? 'Save changes' : 'Add loan'}
          </Button>
          <Button variant="secondary" onClick={onCancel} disabled={saving}>
            Cancel
          </Button>
        </div>
      </form>
    </Panel>
  )
}
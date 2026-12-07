import { useState } from 'react'
import Button from '../../../components/common/Button'
import Field from '../../../components/common/Field'
import StatusChip from '../../../components/common/StatusChip'
import { todayISO, validateRepayment } from '../utils/loanForms'

export default function RepaymentForm({ loan, initialForm, isEditing, onSubmit, onCancel }) {
  const [form, setForm] = useState(initialForm)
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
    const { errors: found, payload } = validateRepayment(form, loan)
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
    <form
      onSubmit={handleSubmit}
      noValidate
      className="rounded-xl border border-line bg-paper p-5"
    >
      <h4 className="mb-4 font-display text-base font-semibold">
        {isEditing ? 'Edit installment' : 'Record an installment'}
      </h4>

      <div className="grid gap-4 sm:grid-cols-3">
        <Field label="Installment number" {...field('number')} />
        <Field label="Due date" type="date" {...field('dueDate')} />
        <Field label="Amount due" prefix="₹" {...field('amountDue')} />
        <Field
          label="Paid on"
          type="date"
          optional
          max={todayISO()}
          {...field('paidDate')}
        />
        <Field label="Amount paid" prefix="₹" optional {...field('amountPaid')} />
      </div>
      <p className="mt-3 text-sm text-muted">
        Leave the last two blank if this installment hasn't been paid yet.
      </p>

      {submitError && (
        <div className="mt-4">
          <StatusChip tone="risk">{submitError}</StatusChip>
        </div>
      )}

      <div className="mt-5 flex gap-3">
        <Button type="submit" disabled={saving}>
          {saving ? 'Saving...' : 'Save installment'}
        </Button>
        <Button variant="secondary" onClick={onCancel} disabled={saving}>
          Cancel
        </Button>
      </div>
    </form>
  )
}
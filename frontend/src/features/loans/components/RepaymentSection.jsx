import { useCallback, useEffect, useState } from 'react'
import Button from '../../../components/common/Button'
import StatusChip from '../../../components/common/StatusChip'
import { formatDate, formatINRAuto } from '../../../utils/format'
import {
  createRepayment,
  deleteRepayment,
  listRepayments,
  updateRepayment,
} from '../services/loansApi'
import { emptyRepaymentForm, repaymentToForm } from '../utils/loanForms'
import RepaymentForm from './RepaymentForm'
import { RepaymentStatusPill } from './StatusPill'

const linkButton =
  'text-sm font-medium text-petrol-700 hover:underline disabled:opacity-50'

export default function RepaymentSection({ loan, onChanged }) {
  const [state, setState] = useState({ status: 'loading', repayments: [], error: null })
  const [formState, setFormState] = useState(null) // null | { repayment: null | object }
  const [confirmingId, setConfirmingId] = useState(null)

  const load = useCallback(async () => {
    try {
      const repayments = await listRepayments(loan.id)
      setState({ status: 'ready', repayments, error: null })
    } catch (error) {
      setState({ status: 'error', repayments: [], error: error.message })
    }
  }, [loan.id])

  useEffect(() => {
    load()
  }, [load])

  async function refreshEverything() {
    await load() // this loan's table
    await onChanged() // the summary strip at the top of the page
  }

  async function save(payload) {
    if (formState.repayment) {
      await updateRepayment(loan.id, formState.repayment.id, payload)
    } else {
      await createRepayment(loan.id, payload)
    }
    await refreshEverything()
    setFormState(null)
  }

  async function remove(repaymentId) {
    try {
      await deleteRepayment(loan.id, repaymentId)
      setConfirmingId(null)
      await refreshEverything()
    } catch (error) {
      setState((previous) => ({ ...previous, error: error.message }))
    }
  }

  if (state.status === 'loading') {
    return <p className="text-muted">Loading installments...</p>
  }

  const { repayments } = state
  const usedNumbers = repayments.map((r) => r.installment_number)
  let nextNumber = 1
  while (usedNumbers.includes(nextNumber)) nextNumber += 1
  const allRecorded = repayments.length >= loan.tenure_months

  return (
    <div className="space-y-4">
      {state.error && <StatusChip tone="risk">{state.error}</StatusChip>}

      {repayments.length === 0 ? (
        <p className="text-muted">
          No installments recorded yet. Add them as they fall due to build a
          repayment history.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full min-w-[40rem] text-left text-sm">
            <thead className="text-muted">
              <tr>
                <th scope="col" className="pb-2 font-medium">No.</th>
                <th scope="col" className="pb-2 font-medium">Due</th>
                <th scope="col" className="pb-2 font-medium">Paid on</th>
                <th scope="col" className="pb-2 font-medium">Amount</th>
                <th scope="col" className="pb-2 font-medium">Status</th>
                <th scope="col" className="pb-2">
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {repayments.map((r) => (
                <tr key={r.id} className="border-t border-line align-middle">
                  <td className="py-3 pr-3 tabular-nums">{r.installment_number}</td>
                  <td className="py-3 pr-3">{formatDate(r.due_date)}</td>
                  <td className="py-3 pr-3">{formatDate(r.paid_date)}</td>
                  <td className="py-3 pr-3 tabular-nums">
                    {r.amount_paid > 0
                      ? `${formatINRAuto(r.amount_paid)} of ${formatINRAuto(r.amount_due)}`
                      : `${formatINRAuto(r.amount_due)} due`}
                  </td>
                  <td className="py-3 pr-3">
                    <RepaymentStatusPill status={r.status} daysDelayed={r.days_delayed} />
                  </td>
                  <td className="py-3 text-right whitespace-nowrap">
                    {confirmingId === r.id ? (
                      <span className="flex items-center justify-end gap-3">
                        <span className="text-muted">Delete?</span>
                        <button type="button" className={linkButton} onClick={() => remove(r.id)}>
                          Yes, delete
                        </button>
                        <button type="button" className={linkButton} onClick={() => setConfirmingId(null)}>
                          Cancel
                        </button>
                      </span>
                    ) : (
                      <span className="flex items-center justify-end gap-4">
                        <button
                          type="button"
                          className={linkButton}
                          aria-label={`Edit installment ${r.installment_number}`}
                          onClick={() => setFormState({ repayment: r })}
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          className={linkButton}
                          aria-label={`Delete installment ${r.installment_number}`}
                          onClick={() => setConfirmingId(r.id)}
                        >
                          Delete
                        </button>
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {formState ? (
        <RepaymentForm
          key={formState.repayment?.id ?? 'new'}
          loan={loan}
          isEditing={Boolean(formState.repayment)}
          initialForm={
            formState.repayment
              ? repaymentToForm(formState.repayment)
              : emptyRepaymentForm(loan, nextNumber)
          }
          onSubmit={save}
          onCancel={() => setFormState(null)}
        />
      ) : allRecorded ? (
        <p className="text-sm text-muted">
          All {loan.tenure_months} installments are recorded.
        </p>
      ) : (
        <Button variant="secondary" onClick={() => setFormState({ repayment: null })}>
          Record an installment
        </Button>
      )}
    </div>
  )
}
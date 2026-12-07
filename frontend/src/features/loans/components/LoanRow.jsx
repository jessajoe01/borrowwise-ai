import { ChevronRight } from 'lucide-react'
import { useState } from 'react'
import StatusChip from '../../../components/common/StatusChip'
import { formatDate, formatINRAuto } from '../../../utils/format'
import { deleteLoan } from '../services/loansApi'
import RepaymentSection from './RepaymentSection'
import { LoanStatusPill } from './StatusPill'

const linkButton =
  'text-sm font-medium text-petrol-700 hover:underline disabled:opacity-50'

function Fact({ label, value, hint }) {
  return (
    <div>
      <dt className="text-muted">{label}</dt>
      <dd className="font-semibold tabular-nums">{value}</dd>
      {hint && <p className="text-xs text-muted">{hint}</p>}
    </div>
  )
}

export default function LoanRow({ loan, onEdit, onChanged }) {
  const [open, setOpen] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  async function handleDelete() {
    setBusy(true)
    try {
      await deleteLoan(loan.id)
      await onChanged()
    } catch (err) {
      setError(err.message)
      setBusy(false)
      setConfirming(false)
    }
  }

  return (
    <li className="py-5 first:pt-0 last:pb-0">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <button
          type="button"
          aria-expanded={open}
          onClick={() => setOpen((value) => !value)}
          className="flex min-w-0 flex-1 items-start gap-3 text-left"
        >
          <ChevronRight
            size={18}
            aria-hidden="true"
            className={`mt-1.5 shrink-0 transition-transform ${open ? 'rotate-90' : ''}`}
          />
          <span>
            <span className="flex flex-wrap items-center gap-3">
              <span className="font-display text-lg font-semibold">{loan.name}</span>
              <LoanStatusPill status={loan.status} />
            </span>
            {loan.purpose && <span className="mt-0.5 block text-muted">{loan.purpose}</span>}
          </span>
        </button>

        {confirming ? (
          <div className="flex items-center gap-3 text-sm">
            <span className="text-muted">Delete this loan and its installments?</span>
            <button type="button" className={linkButton} onClick={handleDelete} disabled={busy}>
              Yes, delete
            </button>
            <button type="button" className={linkButton} onClick={() => setConfirming(false)} disabled={busy}>
              Cancel
            </button>
          </div>
        ) : (
          <div className="flex items-center gap-4">
            <button type="button" className={linkButton} onClick={() => onEdit(loan)}>
              Edit
            </button>
            <button type="button" className={linkButton} onClick={() => setConfirming(true)}>
              Delete
            </button>
          </div>
        )}
      </div>

      {error && (
        <div className="mt-3 pl-8">
          <StatusChip tone="risk">{error}</StatusChip>
        </div>
      )}

      <dl className="mt-4 grid grid-cols-2 gap-x-6 gap-y-3 pl-8 text-sm sm:grid-cols-4">
        <Fact
          label="Borrowed"
          value={formatINRAuto(loan.principal)}
          hint={`${loan.annual_interest_rate}% · ${loan.tenure_months} months`}
        />
        <Fact
          label="Monthly EMI"
          value={formatINRAuto(loan.emi_amount)}
          hint={loan.emi_is_calculated ? 'Estimated' : undefined}
        />
        <Fact
          label="Period"
          value={`${formatDate(loan.start_date)} – ${formatDate(loan.end_date)}`}
          hint={loan.end_date_is_calculated ? 'End date estimated' : undefined}
        />
        <Fact
          label="Still owed"
          value={
            loan.outstanding_balance === null
              ? 'Not entered'
              : formatINRAuto(loan.outstanding_balance)
          }
        />
      </dl>

      {open && (
        <div className="mt-5 pl-8">
          <RepaymentSection loan={loan} onChanged={onChanged} />
        </div>
      )}
    </li>
  )
}
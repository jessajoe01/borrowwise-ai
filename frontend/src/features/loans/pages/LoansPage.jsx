import { Plus } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import Button from '../../../components/common/Button'
import PageHeader from '../../../components/common/PageHeader'
import Panel from '../../../components/common/Panel'
import StatusChip from '../../../components/common/StatusChip'
import LoanForm from '../components/LoanForm'
import LoanRow from '../components/LoanRow'
import RepaymentSummaryPanel from '../components/RepaymentSummaryPanel'
import useLoans from '../hooks/useLoans'
import { createLoan, updateLoan } from '../services/loansApi'

export default function LoansPage() {
  const { status, loans, summary, error, reload } = useLoans()
  const [formState, setFormState] = useState(null) // null | { loan: null | object }
  const formRef = useRef(null)

  // Bring the form into view when it opens (useful when editing a loan far down)
  useEffect(() => {
    if (formState) formRef.current?.scrollIntoView({ block: 'nearest' })
  }, [formState])

  async function saveLoan(payload) {
    if (formState.loan) {
      await updateLoan(formState.loan.id, payload)
    } else {
      await createLoan(payload)
    }
    await reload()
    setFormState(null)
  }

  return (
    <>
      <PageHeader
        title="Your loans"
        description="Keep track of what you owe and how repayments have gone. Never borrowed before? You can skip this."
        action={
          <Button onClick={() => setFormState({ loan: null })}>
            <Plus size={16} aria-hidden="true" />
            Add loan
          </Button>
        }
      />

      <div className="space-y-6">
        {formState && (
          <div ref={formRef}>
            <LoanForm
              key={formState.loan?.id ?? 'new'}
              loan={formState.loan}
              onSubmit={saveLoan}
              onCancel={() => setFormState(null)}
            />
          </div>
        )}

        {status === 'loading' && (
          <Panel>
            <p className="text-muted">Loading your loans...</p>
          </Panel>
        )}

        {status === 'error' && (
          <Panel>
            <StatusChip tone="risk">{error}</StatusChip>
            <p className="mt-3 text-sm text-muted">
              Check that the backend is running, then refresh the page.
            </p>
          </Panel>
        )}

        {status === 'ready' && loans.length === 0 && (
          <Panel>
            <p className="text-muted">
              No loans recorded yet. Add a past or current loan to build your
              borrowing history. It helps the assessment understand your
              situation, and it's entirely optional.
            </p>
          </Panel>
        )}

        {status === 'ready' && loans.length > 0 && (
          <>
            {summary && <RepaymentSummaryPanel summary={summary} />}

            <Panel title="Recorded loans">
              <ul className="divide-y divide-line">
                {loans.map((loan) => (
                  <LoanRow
                    key={loan.id}
                    loan={loan}
                    onEdit={(selected) => setFormState({ loan: selected })}
                    onChanged={reload}
                  />
                ))}
              </ul>
            </Panel>
          </>
        )}
      </div>
    </>
  )
}
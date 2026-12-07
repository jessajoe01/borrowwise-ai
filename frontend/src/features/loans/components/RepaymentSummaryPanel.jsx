import Panel from '../../../components/common/Panel'
import { formatINRAuto, formatPercent, plural } from '../../../utils/format'

function Stat({ label, value, hint }) {
  return (
    <div className="sm:px-5 sm:first:pl-0 sm:last:pr-0">
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="mt-1 font-display text-2xl font-semibold tabular-nums">{value}</dd>
      {hint && <p className="mt-1 text-sm text-muted">{hint}</p>}
    </div>
  )
}

function owedHint(summary) {
  const parts = []
  if (summary.loans_with_estimated_balance > 0) {
    parts.push(
      `Includes ${plural(summary.loans_with_estimated_balance, 'loan')} estimated from paid installments`
    )
  }
  if (summary.loans_with_unknown_balance > 0) {
    parts.push(
      `Not counting ${plural(summary.loans_with_unknown_balance, 'loan')} with no balance known`
    )
  }
  return parts.length > 0 ? parts.join('. ') : 'Across active loans'
}

export default function RepaymentSummaryPanel({ summary }) {
  const hasHistory = summary.history_status === 'available'
  const judged = summary.on_time_installments + summary.delayed_installments

  return (
    <Panel>
      <dl className="grid gap-5 sm:grid-cols-4 sm:gap-0 sm:divide-x sm:divide-line">
        <Stat
          label="Loans recorded"
          value={summary.total_loans}
          hint={`${summary.active_loans} active · ${summary.closed_loans} closed · ${summary.defaulted_loans} defaulted`}
        />

        {hasHistory ? (
          <Stat
            label="Installments paid on time"
            value={formatPercent(summary.on_time_percentage)}
            hint={`${summary.on_time_installments} of ${plural(judged, 'installment')}`}
          />
        ) : (
          <Stat
            label="Installments paid on time"
            value="No history yet"
            hint="That's neither good nor bad. There's just nothing to look at yet."
          />
        )}

        <Stat
          label="Still owed"
          value={formatINRAuto(summary.total_outstanding_balance)}
          hint={owedHint(summary)}
        />

        <Stat
          label="Overdue now"
          value={formatINRAuto(summary.total_overdue_amount)}
          hint={
            summary.total_overdue_amount > 0
              ? 'From missed or part-paid installments'
              : 'Nothing overdue'
          }
        />
      </dl>
    </Panel>
  )
}
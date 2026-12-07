import StatusChip from '../../../components/common/StatusChip'
import { plural } from '../../../utils/format'

export function LoanStatusPill({ status }) {
  if (status === 'defaulted') {
    return <StatusChip tone="risk">Defaulted</StatusChip>
  }
  const isClosed = status === 'closed'
  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-sm font-medium ${
        isClosed
          ? 'bg-paper text-muted ring-1 ring-line ring-inset'
          : 'bg-petrol-50 text-petrol-700'
      }`}
    >
      {isClosed ? 'Closed' : 'Active'}
    </span>
  )
}

export function RepaymentStatusPill({ status, daysDelayed }) {
  switch (status) {
    case 'paid_on_time':
      return <StatusChip tone="good">Paid on time</StatusChip>
    case 'paid_late':
      return <StatusChip tone="watch">Paid {plural(daysDelayed, 'day')} late</StatusChip>
    case 'partial':
      return (
        <StatusChip tone="watch">
          Part paid, {plural(daysDelayed, 'day')} overdue
        </StatusChip>
      )
    case 'missed':
      return (
        <StatusChip tone="risk">Missed, {plural(daysDelayed, 'day')} overdue</StatusChip>
      )
    default:
      return (
        <span className="inline-flex rounded-full bg-paper px-3 py-1 text-sm font-medium text-muted ring-1 ring-line ring-inset">
          Upcoming
        </span>
      )
  }
}
import { formatINR } from '../../../utils/format'
import StatusChip from '../../../components/common/StatusChip'

const SEGMENTS = [
  { key: 'living', label: 'Living costs', color: 'bg-petrol-100' },
  { key: 'existing', label: 'Existing EMIs', color: 'bg-petrol-600' },
  { key: 'proposed', label: 'New loan EMI', color: 'bg-marigold-400' },
  {
    key: 'left',
    label: 'Left over',
    color: 'bg-good-soft ring-1 ring-inset ring-good/40',
  },
]

export default function MoneyBar({ income, livingCosts, existingEmi, newEmi }) {
  const outgoings = livingCosts + existingEmi + newEmi
  const leftOver = Math.max(0, income - outgoings)
  const shortBy = Math.max(0, outgoings - income)
  const scale = Math.max(income, outgoings)

  if (scale <= 0) return null

  const amounts = {
    living: livingCosts,
    existing: existingEmi,
    proposed: newEmi,
    left: leftOver,
  }
  const widthOf = (amount) => `${(amount / scale) * 100}%`

  const summary =
    `Out of ${formatINR(income)} income: ${formatINR(livingCosts)} living costs, ` +
    `${formatINR(existingEmi)} existing EMIs, ${formatINR(newEmi, 2)} new loan EMI, ` +
    (shortBy > 0
      ? `leaving you short by ${formatINR(shortBy)}.`
      : `leaving ${formatINR(leftOver)}.`)

  return (
    <div>
      <p className="mb-3 text-sm text-muted">
        One month of your income ({formatINR(income)}), split up
      </p>

      <div className="relative">
        <div
          className="flex h-11 overflow-hidden rounded-xl bg-paper"
          role="img"
          aria-label={summary}
        >
          {SEGMENTS.map(
            ({ key, color }) =>
              amounts[key] > 0 && (
                <div
                  key={key}
                  className={color}
                  style={{ width: widthOf(amounts[key]) }}
                />
              )
          )}
        </div>
        {shortBy > 0 && (
          <div
            className="absolute -top-1 -bottom-1 w-0.5 bg-ink"
            style={{ left: widthOf(income) }}
            aria-hidden="true"
          />
        )}
      </div>

      {shortBy > 0 && (
        <div className="mt-3">
          <StatusChip tone="risk">
            Outgoings are {formatINR(shortBy)} more than income. The line marks your income.
          </StatusChip>
        </div>
      )}

      <dl className="mt-5 grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
        {SEGMENTS.map(({ key, label, color }) => (
          <div key={key} className="flex items-start gap-2.5">
            <span className={`mt-1 h-3 w-3 shrink-0 rounded-sm ${color}`} />
            <div>
              <dt className="text-muted">{label}</dt>
              <dd className="font-semibold tabular-nums">
                {formatINR(amounts[key], key === 'proposed' ? 2 : 0)}
              </dd>
            </div>
          </div>
        ))}
      </dl>
    </div>
  )
}
import { Info } from 'lucide-react'
import Panel from '../../../components/common/Panel'
import { formatINR, formatMonths, formatPercent } from '../../../utils/format'
import MoneyBar from './MoneyBar'

function Stat({ label, value }) {
  return (
    <div className="sm:px-5 sm:first:pl-0 sm:last:pr-0">
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="mt-1 font-display text-xl font-semibold tabular-nums">{value}</dd>
    </div>
  )
}

function Fact({ label, value }) {
  return (
    <div className="flex items-baseline justify-between gap-4 border-b border-line py-3 last:border-b-0">
      <dt className="text-muted">{label}</dt>
      <dd className="text-right font-semibold tabular-nums">{value}</dd>
    </div>
  )
}

export default function ResultSummary({ result, context }) {
  const { loan, affordability, notes, total_borrowing_cost: borrowingCost } = result
  const allNotes = [...notes, ...(affordability?.missing_information ?? [])]

  return (
    <div className="space-y-6">
      <Panel>
        <p className="text-sm font-medium text-muted">Your monthly EMI</p>
        <p className="mt-1 font-display text-4xl font-semibold tracking-tight tabular-nums sm:text-5xl lg:text-6xl">
          {formatINR(loan.monthly_emi, 2)}
        </p>
        <p className="mt-2 text-muted">
          for {loan.tenure_months} months at {loan.annual_interest_rate}% a year
        </p>

        <dl className="mt-6 grid gap-4 border-t border-line pt-5 sm:grid-cols-3 sm:gap-0 sm:divide-x sm:divide-line">
          <Stat label="You repay in total" value={formatINR(loan.total_repayment)} />
          <Stat label="Of which interest" value={formatINR(loan.total_interest)} />
          <Stat
            label="Cost of borrowing (with fee)"
            value={formatINR(borrowingCost)}
          />
        </dl>
      </Panel>

      {affordability && context ? (
        <Panel title="Your month after this loan">
          <MoneyBar
            income={context.monthly_income}
            livingCosts={context.monthly_expenses}
            existingEmi={context.monthly_existing_emi}
            newEmi={loan.monthly_emi}
          />

          <dl className="mt-6">
            <Fact
              label="Left each month"
              value={`${formatINR(affordability.monthly_surplus_before)} → ${formatINR(
                affordability.monthly_surplus_after
              )}`}
            />
            <Fact
              label="Debt payments as share of income"
              value={`${formatPercent(
                affordability.debt_to_income_before_percent
              )} → ${formatPercent(affordability.debt_to_income_after_percent)}`}
            />
            <Fact
              label="This EMI as share of income"
              value={formatPercent(affordability.emi_to_income_percent)}
            />
            <Fact
              label="Emergency savings cover"
              value={
                affordability.emergency_fund_months === null
                  ? 'Not calculated'
                  : `${formatMonths(affordability.emergency_fund_months)} of essential costs`
              }
            />
          </dl>
        </Panel>
      ) : (
        <Panel>
          <div className="flex gap-3 text-muted">
            <Info size={20} className="mt-0.5 shrink-0" aria-hidden="true" />
            <p>
              Add your monthly income and living costs to see how this loan
              changes what's left each month.
            </p>
          </div>
        </Panel>
      )}

      {allNotes.length > 0 && (
        <ul className="space-y-2">
          {allNotes.map((note) => (
            <li key={note} className="flex gap-2.5 text-sm text-muted">
              <Info size={16} className="mt-0.5 shrink-0" aria-hidden="true" />
              {note}
            </li>
          ))}
        </ul>
      )}

      <p className="text-xs text-muted">
        Estimates based on the numbers you entered. Your lender's actual terms
        and charges may differ. This is not financial advice.
      </p>
    </div>
  )
}
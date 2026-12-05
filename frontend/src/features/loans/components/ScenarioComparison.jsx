import Panel from '../../../components/common/Panel'
import { formatINR } from '../../../utils/format'

function Tag({ children }) {
  return (
    <span className="ml-2 rounded-full bg-petrol-50 px-2 py-0.5 text-xs font-medium text-petrol-700">
      {children}
    </span>
  )
}

// Plain-language trade-offs, built from the numbers the backend calculated
function describeTradeoffs(results) {
  const [original, lower, longer] = results
  const lines = []

  const lessBorrowed = original.loan.principal - lower.loan.principal
  if (lessBorrowed > 0) {
    const emiDrop = original.loan.monthly_emi - lower.loan.monthly_emi
    const interestSaved = original.loan.total_interest - lower.loan.total_interest
    lines.push(
      `Borrowing ${formatINR(lessBorrowed)} less lowers your EMI by ${formatINR(emiDrop, 2)}` +
        (interestSaved > 0.5
          ? ` and saves ${formatINR(interestSaved)} in interest.`
          : '.')
    )
  }

  const extraMonths = longer.loan.tenure_months - original.loan.tenure_months
  if (extraMonths > 0) {
    const emiDrop = original.loan.monthly_emi - longer.loan.monthly_emi
    const extraInterest = longer.loan.total_interest - original.loan.total_interest
    lines.push(
      `Adding ${extraMonths} months lowers your EMI by ${formatINR(emiDrop, 2)}` +
        (extraInterest > 0.5
          ? ` but adds ${formatINR(extraInterest)} in interest.`
          : ' without adding interest.')
    )
  }

  return lines
}

export default function ScenarioComparison({ comparison }) {
  const { results } = comparison
  const hasSurplus = comparison.highest_surplus_index !== null

  const rows = [
    {
      label: 'Monthly EMI',
      value: (r) => formatINR(r.loan.monthly_emi, 2),
      winner: comparison.lowest_emi_index,
      tag: 'Lowest',
    },
    {
      label: 'Total interest',
      value: (r) => formatINR(r.loan.total_interest),
    },
    {
      label: 'Cost of borrowing',
      value: (r) => formatINR(r.total_borrowing_cost),
      winner: comparison.lowest_total_cost_index,
      tag: 'Lowest',
    },
    ...(hasSurplus
      ? [
          {
            label: 'Left each month',
            value: (r) => formatINR(r.affordability.monthly_surplus_after),
            winner: comparison.highest_surplus_index,
            tag: 'Most',
          },
        ]
      : []),
  ]

  const tradeoffs = results.length === 3 ? describeTradeoffs(results) : []

  return (
    <Panel title="What if you changed the loan?">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[34rem] text-left text-sm">
          <thead>
            <tr>
              <th scope="col">
                <span className="sr-only">Measure</span>
              </th>
              {results.map((result, index) => (
                <th key={index} scope="col" className="pr-4 pb-4 align-bottom">
                  <span className="block font-display text-base font-semibold">
                    {result.label}
                  </span>
                  <span className="block font-normal text-muted">
                    {formatINR(result.loan.principal)} · {result.loan.tenure_months} months
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.label} className="border-t border-line">
                <th scope="row" className="py-3 pr-4 font-medium text-muted">
                  {row.label}
                </th>
                {results.map((result, index) => (
                  <td key={index} className="py-3 pr-4 tabular-nums">
                    <span className={row.winner === index ? 'font-semibold' : ''}>
                      {row.value(result)}
                    </span>
                    {row.winner === index && <Tag>{row.tag}</Tag>}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {tradeoffs.length > 0 && (
        <div className="mt-6 border-t border-line pt-5">
          <h3 className="font-display text-base font-semibold">The trade-off</h3>
          <ul className="mt-2 space-y-1.5 text-muted">
            {tradeoffs.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        </div>
      )}
    </Panel>
  )
}
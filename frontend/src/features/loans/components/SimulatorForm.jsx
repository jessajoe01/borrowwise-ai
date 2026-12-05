import Field from '../../../components/common/Field'
import Panel from '../../../components/common/Panel'

const TENURE_PRESETS = [
  { months: 12, label: '1 year' },
  { months: 24, label: '2 years' },
  { months: 36, label: '3 years' },
  { months: 60, label: '5 years' },
]

export default function SimulatorForm({
  loan,
  loanErrors,
  onLoanChange,
  finances,
  financeErrors,
  onFinancesChange,
}) {
  const loanField = (name) => ({
    name,
    value: loan[name],
    error: loanErrors[name],
    onChange: (event) => onLoanChange(name, event.target.value),
  })

  const financeField = (name) => ({
    name,
    value: finances[name],
    error: financeErrors[name],
    onChange: (event) => onFinancesChange(name, event.target.value),
  })

  return (
    <div className="space-y-6">
      <Panel title="The loan you're considering">
        <div className="space-y-4">
          <Field label="Loan amount" prefix="₹" {...loanField('principal')} />
          <Field label="Interest rate" suffix="% a year" {...loanField('rate')} />

          <div>
            <Field label="Tenure" suffix="months" {...loanField('months')} />
            <div className="mt-2 flex flex-wrap gap-2">
              {TENURE_PRESETS.map(({ months, label }) => {
                const active = Number(loan.months) === months
                return (
                  <button
                    key={months}
                    type="button"
                    aria-pressed={active}
                    onClick={() => onLoanChange('months', String(months))}
                    className={`rounded-full border px-3 py-1 text-sm font-medium transition-colors ${
                      active
                        ? 'border-petrol-700 bg-petrol-700 text-white'
                        : 'border-line bg-surface text-ink hover:bg-paper'
                    }`}
                  >
                    {label}
                  </button>
                )
              })}
            </div>
          </div>

          <Field
            label="Processing fee"
            prefix="₹"
            optional
            hint="Leave blank if you don't know yet. We'll flag it."
            {...loanField('fee')}
          />
        </div>
      </Panel>

      <Panel title="Your monthly finances">
        <p className="mb-4 text-sm text-muted">
          These start as sample figures. Replace them with your own.
        </p>
        <div className="space-y-4">
          <Field
            label="Monthly income"
            prefix="₹"
            hint="Your take-home pay each month."
            {...financeField('income')}
          />
          <Field
            label="Monthly living costs"
            prefix="₹"
            hint="Rent, food, bills, transport. Don't include loan EMIs."
            {...financeField('expenses')}
          />
          <Field
            label="Existing EMIs each month"
            prefix="₹"
            {...financeField('existingEmi')}
          />
          <Field
            label="Savings you could use in an emergency"
            prefix="₹"
            {...financeField('savings')}
          />
          <Field
            label="Essential monthly costs"
            prefix="₹"
            optional
            hint="The bare minimum you'd need each month. Used to measure your emergency cushion."
            {...financeField('essential')}
          />
        </div>
      </Panel>
    </div>
  )
}
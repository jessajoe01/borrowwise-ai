import { useState } from 'react'
import PageHeader from '../../../components/common/PageHeader'
import Panel from '../../../components/common/Panel'
import StatusChip from '../../../components/common/StatusChip'
import ResultSummary from '../components/ResultSummary'
import ScenarioComparison from '../components/ScenarioComparison'
import SimulatorForm from '../components/SimulatorForm'
import useSimulation from '../hooks/useSimulation'
import {
  DEFAULT_FINANCES,
  DEFAULT_LOAN,
  validateFinanceForm,
  validateLoanForm,
} from '../utils/simulatorInputs'

export default function SimulatorPage() {
  const [loan, setLoan] = useState(DEFAULT_LOAN)
  const [finances, setFinances] = useState(DEFAULT_FINANCES)

  const { status, result, comparison, context, error } = useSimulation(loan, finances)

  const loanErrors = validateLoanForm(loan).errors
  const financeErrors = validateFinanceForm(finances).errors

  const updateLoan = (field, value) =>
    setLoan((previous) => ({ ...previous, [field]: value }))
  const updateFinances = (field, value) =>
    setFinances((previous) => ({ ...previous, [field]: value }))

  const isRefreshing = status === 'loading' && result !== null

  return (
    <>
      <PageHeader
        title="Loan simulator"
        description="Try a loan before you take it. Change any number and watch your month change."
      />

      <div className="grid gap-8 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] lg:items-start">
        <SimulatorForm
          loan={loan}
          loanErrors={loanErrors}
          onLoanChange={updateLoan}
          finances={finances}
          financeErrors={financeErrors}
          onFinancesChange={updateFinances}
        />

        <div aria-live="polite">
          {status === 'idle' && (
            <Panel>
              <p className="text-muted">
                Enter a loan amount, interest rate and tenure to see your EMI.
              </p>
            </Panel>
          )}

          {status === 'loading' && !result && (
            <Panel>
              <p className="text-muted">Calculating...</p>
            </Panel>
          )}

          {status === 'error' && (
            <Panel>
              <StatusChip tone="risk">{error}</StatusChip>
            </Panel>
          )}

          {result && status !== 'error' && (
            <div className={isRefreshing ? 'opacity-60 transition-opacity' : 'transition-opacity'}>
              <ResultSummary result={result} context={context} />
            </div>
          )}
        </div>
      </div>

      {comparison && status !== 'error' && (
        <div className={`mt-8 ${isRefreshing ? 'opacity-60 transition-opacity' : 'transition-opacity'}`}>
          <ScenarioComparison comparison={comparison} />
        </div>
      )}
    </>
  )
}
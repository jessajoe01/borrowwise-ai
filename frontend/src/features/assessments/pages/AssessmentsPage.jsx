import { useEffect, useState } from 'react'
import {
  Activity, AlertCircle, CheckCircle2, Clock3,
  FileSearch, History, LoaderCircle, Play, RefreshCw,
} from 'lucide-react'

import { authService } from '../../profile/services/authService'

const API = import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000/api'

const money = (value) =>
  value == null
    ? 'Not available'
    : new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        maximumFractionDigits: 2,
      }).format(Number(value))

const dateTime = (value) =>
  value ? new Date(value).toLocaleString() : 'Pending'

async function api(path, options = {}) {
  const token = authService.getToken()
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  })

  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${response.status})`)
  }

  return response.json()
}

function Metric({ label, value, detail }) {
  return (
    <div className="rounded-xl border border-line bg-white p-4">
      <p className="text-sm text-muted">{label}</p>
      <p className="mt-2 break-words text-xl font-semibold">{value}</p>
      {detail && <p className="mt-1 text-xs text-muted">{detail}</p>}
    </div>
  )
}

function Severity({ value }) {
  const styles = {
    warning: 'bg-watch-soft text-watch-ink',
    info: 'bg-petrol-50 text-petrol-800',
    critical: 'bg-risk-soft text-risk-ink',
  }

  return (
    <span
      className={`rounded-full px-3 py-1 text-xs font-semibold ${
        styles[value] || styles.info
      }`}
    >
      {value || 'info'}
    </span>
  )
}

function AssessmentReport({ report, findings, audit }) {
  const snapshot = report.input_snapshot || {}
  const loan = snapshot.loan_calculation || {}
  const impact = snapshot.affordability || {}
  const history = snapshot.repayment_summary || {}
  const scenarios = snapshot.alternative_scenarios || []
  const uncertainties = snapshot.missing_information || []

  return (
    <div className="space-y-6">
      <section className="rounded-2xl border border-line bg-white p-6">
        <div className="flex items-start gap-3">
          <div className="rounded-xl bg-petrol-50 p-3 text-petrol-800">
            <FileSearch size={24} />
          </div>
          <div className="min-w-0 flex-1">
            <p className="text-sm text-muted">
              Assessment #{report.id} · Policy {report.policy_version}
            </p>
            <h2 className="mt-1 text-2xl font-semibold">
              Assessment report
            </h2>
            <p className="mt-3 leading-7">{report.overall_assessment}</p>
            <p className="mt-3 text-xs text-muted">
              Created {dateTime(report.created_at)} · Status: {report.status}
            </p>
          </div>
        </div>
      </section>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Monthly EMI" value={money(loan.monthly_emi)} />
        <Metric label="Total interest" value={money(loan.total_interest)} />
        <Metric
          label="Surplus after EMI"
          value={money(impact.monthly_surplus_after)}
          detail="Estimated monthly budget"
        />
        <Metric
          label="Debt-to-income after loan"
          value={
            impact.debt_to_income_after_percent == null
              ? 'Not available'
              : `${impact.debt_to_income_after_percent}%`
          }
        />
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <h3 className="text-lg font-semibold">Findings and recommendations</h3>
        <p className="mt-1 text-sm text-muted">
          Each finding is linked to a recorded metric or assessment input.
        </p>

        <div className="mt-4 space-y-3">
          {findings.length === 0 && (
            <p className="text-sm text-muted">No findings were saved.</p>
          )}

          {findings.map((finding) => (
            <article
              key={finding.id}
              className="rounded-xl border border-line p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="font-semibold">
                  {finding.category.replaceAll('_', ' ')}
                </p>
                <Severity value={finding.severity} />
              </div>
              <p className="mt-2 text-sm leading-6">{finding.description}</p>
              {finding.metric_name && (
                <p className="mt-2 text-sm text-muted">
                  Evidence: {finding.metric_name} ={' '}
                  {finding.metric_value ?? 'Not available'}
                </p>
              )}
              {finding.threshold && (
                <p className="mt-1 text-xs text-muted">
                  Review prompt: {finding.threshold}
                </p>
              )}
              {finding.suggested_action && (
                <p className="mt-3 text-sm">
                  <strong>Suggested next step:</strong>{' '}
                  {finding.suggested_action}
                </p>
              )}
              {finding.source_ref && (
                <p className="mt-2 break-all text-xs text-muted">
                  Source: {finding.source_ref}
                </p>
              )}
            </article>
          ))}
        </div>
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <h3 className="text-lg font-semibold">Borrowing history</h3>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <Metric label="Recorded loans" value={history.total_loans ?? '—'} />
          <Metric
            label="On-time installments"
            value={history.on_time_installments ?? '—'}
          />
          <Metric
            label="Delayed installments"
            value={history.delayed_installments ?? '—'}
          />
        </div>
        {history.history_status === 'none_recorded' && (
          <p className="mt-3 text-sm text-muted">
            No judged installments were recorded. Missing repayment history
            is unknown; it is not treated as good or bad behaviour.
          </p>
        )}
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <h3 className="text-lg font-semibold">Alternative scenarios</h3>
        <div className="mt-4 grid gap-3 md:grid-cols-2">
          {scenarios.map((scenario) => (
            <article
              key={scenario.label}
              className="rounded-xl border border-line p-4"
            >
              <h4 className="font-semibold">{scenario.label}</h4>
              <p className="mt-3 text-sm">
                Monthly EMI: {money(scenario.loan.monthly_emi)}
              </p>
              <p className="mt-1 text-sm">
                Total interest: {money(scenario.loan.total_interest)}
              </p>
              <p className="mt-1 text-sm">
                Surplus after EMI:{' '}
                {money(scenario.affordability.monthly_surplus_after)}
              </p>
              <p className="mt-2 text-xs text-muted">
                Tenure: {scenario.loan.tenure_months} months
              </p>
            </article>
          ))}
        </div>
        {scenarios.length === 0 && (
          <p className="mt-2 text-sm text-muted">
            No alternative scenarios were saved.
          </p>
        )}
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <h3 className="text-lg font-semibold">Uncertainty and limitations</h3>
        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-6">
          {uncertainties.length > 0 ? (
            uncertainties.map((item, index) => <li key={index}>{item}</li>)
          ) : (
            <li>
              No calculation-specific missing information was reported. The
              assessment still depends on the accuracy and completeness of
              the information entered.
            </li>
          )}
          <li>
            This is a budgeting assessment, not a lender decision, loan
            approval, or guarantee that repayments will be affordable.
          </li>
          <li>
            The assessment uses the saved snapshot and policy version shown
            above; subsequent profile changes do not update this report.
          </li>
        </ul>
        <p className="mt-4 break-all text-xs text-muted">
          Snapshot SHA-256: {report.snapshot_hash || 'Unavailable'}
        </p>
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <h3 className="text-lg font-semibold">Agent activity and audit trail</h3>
        <div className="mt-4 space-y-4">
          {audit.map((event) => (
            <div key={event.id} className="flex gap-3">
              <div className="mt-1 text-petrol-700">
                <CheckCircle2 size={18} />
              </div>
              <div className="min-w-0 flex-1">
                <p className="font-medium">
                  {event.actor.replaceAll('_', ' ')}
                </p>
                <p className="text-xs text-muted">
                  {event.event_type.replaceAll('_', ' ')} ·{' '}
                  {dateTime(event.created_at)}
                </p>
                <pre className="mt-2 overflow-x-auto whitespace-pre-wrap break-words rounded-lg bg-paper p-3 text-xs">
                  {JSON.stringify(event.details, null, 2)}
                </pre>
              </div>
            </div>
          ))}
          {audit.length === 0 && (
            <p className="text-sm text-muted">No audit events available.</p>
          )}
        </div>
      </section>
    </div>
  )
}

export default function AssessmentsPage() {
  const [proposal, setProposal] = useState({
    principal: '75000',
    annual_interest_rate: '12',
    tenure_months: '24',
    processing_fee: '0',
  })
  const [history, setHistory] = useState([])
  const [report, setReport] = useState(null)
  const [findings, setFindings] = useState([])
  const [audit, setAudit] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function loadHistory() {
    try {
      setHistory(await api('/assessments'))
    } catch (err) {
      setError(err.message)
    }
  }

  async function openReport(id) {
    setError('')
    try {
      const [nextReport, nextFindings, nextAudit] = await Promise.all([
        api(`/assessments/${id}`),
        api(`/assessments/${id}/findings`),
        api(`/assessments/${id}/audit`),
      ])
      setReport(nextReport)
      setFindings(nextFindings)
      setAudit(nextAudit)
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => {
    loadHistory()
  }, [])

  async function runAssessment(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    setReport(null)

    try {
      const created = await api('/assessments', {
        method: 'POST',
        body: JSON.stringify({
          proposal: {
            principal: Number(proposal.principal),
            annual_interest_rate: Number(proposal.annual_interest_rate),
            tenure_months: Number(proposal.tenure_months),
            processing_fee: Number(proposal.processing_fee),
          },
        }),
      })

      await loadHistory()
      await openReport(created.id)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-petrol-700">
            BORROWWISE AI
          </p>
          <h1 className="mt-2 text-3xl font-semibold">
            AI assessment and audit
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
            Review the financial impact of a proposed loan, examine evidence,
            and compare alternatives before deciding.
          </p>
        </div>
        <button
          onClick={loadHistory}
          className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-4 py-2 text-sm font-medium"
        >
          <RefreshCw size={16} /> Refresh history
        </button>
      </header>

      {error && (
        <div
          role="alert"
          className="flex gap-3 rounded-xl border border-risk/30 bg-risk-soft p-4 text-sm text-risk-ink"
        >
          <AlertCircle size={20} className="shrink-0" />
          <div>
            <p className="font-semibold">Assessment request failed</p>
            <p className="mt-1">{error}</p>
          </div>
        </div>
      )}

      <section className="grid gap-6 lg:grid-cols-[minmax(0,1.2fr)_minmax(280px,0.8fr)]">
        <form
          onSubmit={runAssessment}
          className="rounded-2xl border border-line bg-white p-6"
        >
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-petrol-50 p-3 text-petrol-800">
              <Play size={20} />
            </div>
            <div>
              <h2 className="text-xl font-semibold">Start an assessment</h2>
              <p className="text-sm text-muted">
                Enter the proposed loan details.
              </p>
            </div>
          </div>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            {[
              ['principal', 'Loan amount (INR)', 'number'],
              ['annual_interest_rate', 'Annual interest rate (%)', 'number'],
              ['tenure_months', 'Tenure (months)', 'number'],
              ['processing_fee', 'Processing fee (INR)', 'number'],
            ].map(([key, label, type]) => (
              <label key={key} className="block text-sm font-medium">
                {label}
                <input
                  required
                  type={type}
                  min="0"
                  step={key === 'tenure_months' ? '1' : '0.01'}
                  max={
                    key === 'annual_interest_rate'
                      ? '100'
                      : key === 'tenure_months'
                        ? '480'
                        : undefined
                  }
                  value={proposal[key]}
                  onChange={(event) =>
                    setProposal({ ...proposal, [key]: event.target.value })
                  }
                  className="mt-2 w-full rounded-xl border border-line bg-white px-3 py-3 outline-none focus:border-petrol-600"
                />
              </label>
            ))}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="mt-6 inline-flex items-center justify-center gap-2 rounded-xl bg-petrol-800 px-5 py-3 font-semibold text-white disabled:opacity-60"
          >
            {loading ? (
              <><LoaderCircle className="animate-spin" size={18} /> Running...</>
            ) : (
              <><Activity size={18} /> Run assessment</>
            )}
          </button>
          <p className="mt-3 text-xs leading-5 text-muted">
            The assessment uses your saved profile and recorded repayment
            history. It does not approve or reject a loan.
          </p>
        </form>

        <section className="rounded-2xl border border-line bg-white p-6">
          <div className="flex items-center gap-3">
            <Clock3 size={21} className="text-petrol-700" />
            <h2 className="text-xl font-semibold">Agent workflow</h2>
          </div>
          <p className="mt-2 text-sm text-muted">
            The backend runs these stages in order. Once complete, their
            recorded events appear in the report's audit trail.
          </p>
          <ol className="mt-5 space-y-4">
            {[
              ['Financial health', 'Load saved profile and monthly budget.'],
              ['Borrowing behaviour', 'Summarise recorded repayments.'],
              ['Affordability', 'Use the deterministic finance engine.'],
              ['Scenario planning', 'Calculate alternative loan structures.'],
              ['Policy review', 'Apply explicit review prompts.'],
              ['Explainability and audit', 'Save findings and evidence.'],
            ].map(([title, detail], index) => (
              <li key={title} className="flex gap-3">
                <span className="flex size-7 shrink-0 items-center justify-center rounded-full bg-petrol-50 text-sm font-semibold text-petrol-800">
                  {index + 1}
                </span>
                <div>
                  <p className="font-medium">{title}</p>
                  <p className="text-sm text-muted">{detail}</p>
                </div>
              </li>
            ))}
          </ol>
        </section>
      </section>

      <section className="rounded-2xl border border-line bg-white p-6">
        <div className="flex items-center gap-3">
          <History size={21} className="text-petrol-700" />
          <h2 className="text-xl font-semibold">Assessment history</h2>
        </div>

        <div className="mt-4 divide-y divide-line">
          {history.map((item) => (
            <button
              key={item.id}
              onClick={() => openReport(item.id)}
              className="flex w-full flex-wrap items-center justify-between gap-3 py-4 text-left hover:bg-paper"
            >
              <span>
                <span className="block font-semibold">
                  Assessment #{item.id}
                </span>
                <span className="mt-1 block text-sm text-muted">
                  {dateTime(item.created_at)}
                </span>
              </span>
              <span className="rounded-full bg-petrol-50 px-3 py-1 text-xs font-semibold text-petrol-800">
                {item.status}
              </span>
            </button>
          ))}
          {history.length === 0 && (
            <p className="py-5 text-sm text-muted">
              No saved assessments yet. Run your first assessment above.
            </p>
          )}
        </div>
      </section>

      {report && (
        <AssessmentReport
          report={report}
          findings={findings}
          audit={audit}
        />
      )}
    </div>
  )
}

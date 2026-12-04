import Button from '../../../components/common/Button'
import ModuleStatus from '../../../components/common/ModuleStatus'
import PageHeader from '../../../components/common/PageHeader'
import Panel from '../../../components/common/Panel'

export default function DashboardPage() {
  return (
    <>
      <PageHeader
        title="Your finances"
        description="See what comes in, what goes out, and what is left each month."
        action={<Button>Update finances</Button>}
      />

      <div className="grid gap-6 md:grid-cols-2">
        <Panel title="Left each month">
          <p className="font-display text-5xl font-semibold tabular-nums">₹11,470</p>
          <p className="mt-2 text-muted">
            Sample figure. Real numbers appear once the profile module is built.
          </p>
        </Panel>

        <Panel title="Backend connection">
          <ModuleStatus module="profile" />
        </Panel>
      </div>
    </>
  )
}
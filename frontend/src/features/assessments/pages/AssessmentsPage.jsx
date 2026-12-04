import Button from '../../../components/common/Button'
import ModuleStatus from '../../../components/common/ModuleStatus'
import PageHeader from '../../../components/common/PageHeader'
import Panel from '../../../components/common/Panel'

export default function AssessmentsPage() {
  return (
    <>
      <PageHeader
        title="AI assessment"
        description="Run a full check on a loan before you decide."
        action={<Button>Run assessment</Button>}
      />

      <Panel title="Backend connection">
        <ModuleStatus module="assessments" />
      </Panel>
    </>
  )
}
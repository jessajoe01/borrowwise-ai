import Button from '../../../components/common/Button'
import ModuleStatus from '../../../components/common/ModuleStatus'
import PageHeader from '../../../components/common/PageHeader'
import Panel from '../../../components/common/Panel'

export default function LoansPage() {
  return (
    <>
      <PageHeader
        title="Your loans"
        description="Keep track of what you owe, then test a new loan before you take it."
        action={<Button>Add loan</Button>}
      />

      <Panel title="Backend connection">
        <ModuleStatus module="loans" />
      </Panel>
    </>
  )
}
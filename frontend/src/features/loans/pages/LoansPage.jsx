import ModuleStatus from '../../../components/common/ModuleStatus'

export default function LoansPage() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-semibold">Loans</h1>
      <ModuleStatus module="loans" />
    </div>
  )
}
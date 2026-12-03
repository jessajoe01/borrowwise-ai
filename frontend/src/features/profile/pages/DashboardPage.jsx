import ModuleStatus from '../../../components/common/ModuleStatus'

export default function DashboardPage() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-semibold">Dashboard</h1>
      <ModuleStatus module="profile" />
    </div>
  )
}
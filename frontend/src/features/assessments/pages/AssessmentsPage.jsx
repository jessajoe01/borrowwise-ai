import ModuleStatus from '../../../components/common/ModuleStatus'

export default function AssessmentsPage() {
  return (
    <div className="p-8">
      <h1 className="text-2xl font-semibold">AI Assessment</h1>
      <ModuleStatus module="assessments" />
    </div>
  )
}
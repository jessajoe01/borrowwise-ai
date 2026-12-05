import { Navigate, Route, Routes } from 'react-router-dom'
import DashboardPage from '../features/profile/pages/DashboardPage'
import LoansPage from '../features/loans/pages/LoansPage'
import SimulatorPage from '../features/loans/pages/SimulatorPage'
import AssessmentsPage from '../features/assessments/pages/AssessmentsPage'

export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/loans" element={<LoansPage />} />
      <Route path="/simulator" element={<SimulatorPage />} />
      <Route path="/assessments" element={<AssessmentsPage />} />
    </Routes>
  )
}
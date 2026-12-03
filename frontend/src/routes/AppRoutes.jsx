import { Navigate, Route, Routes } from 'react-router-dom'
import DashboardPage from '../features/profile/pages/DashboardPage'
import LoansPage from '../features/loans/pages/LoansPage'
import AssessmentsPage from '../features/assessments/pages/AssessmentsPage'

export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/loans" element={<LoansPage />} />
      <Route path="/assessments" element={<AssessmentsPage />} />
    </Routes>
  )
}
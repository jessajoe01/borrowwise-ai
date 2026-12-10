import { Navigate, Route, Routes } from 'react-router-dom'
import LoginPage from '../features/profile/pages/LoginPage'
import RegisterPage from '../features/profile/pages/RegisterPage'
import DashboardPage from '../features/profile/pages/DashboardPage'
import MyFinancesPage from '../features/profile/pages/MyFinancesPage'
import { authService } from '../features/profile/services/authService'
import LoansPage from '../features/loans/pages/LoansPage'
import SimulatorPage from '../features/loans/pages/SimulatorPage'
import AssessmentsPage from '../features/assessments/pages/AssessmentsPage'

function ProtectedRoute({ children }) {
  const token = authService.getToken()
  return token ? children : <Navigate to="/login" replace />
}

export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <DashboardPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/my-finances"
        element={
          <ProtectedRoute>
            <MyFinancesPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/loans"
        element={
          <ProtectedRoute>
            <LoansPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/simulator"
        element={
          <ProtectedRoute>
            <SimulatorPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/assessments"
        element={
          <ProtectedRoute>
            <AssessmentsPage />
          </ProtectedRoute>
        }
      />
    </Routes>
  )
}
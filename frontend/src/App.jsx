import { useLocation } from 'react-router-dom'
import AppShell from './components/layout/AppShell'
import AppRoutes from './routes/AppRoutes'

const AUTH_PATHS = ['/login', '/register']

export default function App() {
  const { pathname } = useLocation()
  const isAuthPage = AUTH_PATHS.includes(pathname)

  if (isAuthPage) {
    return <AppRoutes />
  }

  return (
    <AppShell>
      <AppRoutes />
    </AppShell>
  )
}
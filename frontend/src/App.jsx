import { NavLink } from 'react-router-dom'
import AppRoutes from './routes/AppRoutes'

const links = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/loans', label: 'Loans' },
  { to: '/assessments', label: 'AI Assessment' },
]

export default function App() {
  return (
    <div className="min-h-screen bg-stone-50 text-stone-900">
      <nav className="flex gap-6 border-b border-stone-200 px-8 py-4 text-sm font-medium">
        <span className="font-semibold">BorrowWise AI</span>
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              isActive ? 'text-emerald-700' : 'text-stone-500 hover:text-stone-900'
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
      <AppRoutes />
    </div>
  )
}
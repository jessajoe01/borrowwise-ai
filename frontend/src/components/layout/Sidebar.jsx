import { NavLink } from 'react-router-dom'
import Logo from './Logo'
import { navItems } from './navItems'

export default function Sidebar({ onNavigate }) {
  return (
    <div className="flex h-full flex-col bg-petrol-800 px-4 py-6">
      <div className="px-2">
        <Logo onDark />
      </div>

      <nav className="mt-10 flex flex-1 flex-col gap-1" aria-label="Main">
        {navItems.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onNavigate}
            className={({ isActive }) =>
              `relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium focus-visible:outline-marigold-400 ${
                isActive
                  ? 'bg-petrol-700 text-white'
                  : 'text-petrol-100/80 hover:bg-petrol-700/60 hover:text-white'
              }`
            }
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <span className="absolute inset-y-2 left-0 w-1 rounded-r bg-marigold-400" />
                )}
                <Icon size={18} aria-hidden="true" />
                {label}
              </>
            )}
          </NavLink>
        ))}
      </nav>

      <p className="px-2 text-xs leading-relaxed text-petrol-100/60">
        Estimates to help you decide. Not a lender's approval or financial advice.
      </p>
    </div>
  )
}
import { Calculator, Landmark, LayoutDashboard, ShieldCheck } from 'lucide-react'

export const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/loans', label: 'Loans', icon: Landmark },
  { to: '/simulator', label: 'Simulator', icon: Calculator },
  { to: '/assessments', label: 'AI assessment', icon: ShieldCheck },
]
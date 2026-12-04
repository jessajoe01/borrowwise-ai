import { CircleAlert, CircleCheck, TriangleAlert } from 'lucide-react'

const tones = {
  good: { icon: CircleCheck, classes: 'bg-good-soft text-good-ink' },
  watch: { icon: TriangleAlert, classes: 'bg-watch-soft text-watch-ink' },
  risk: { icon: CircleAlert, classes: 'bg-risk-soft text-risk-ink' },
}

export default function StatusChip({ tone = 'good', children }) {
  const { icon: Icon, classes } = tones[tone]

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${classes}`}
    >
      <Icon size={16} aria-hidden="true" />
      {children}
    </span>
  )
}
export default function Logo({ onDark = false }) {
  return (
    <div className="flex items-center gap-2.5">
      <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
        <rect width="28" height="28" rx="8" className="fill-marigold-400" />
        <rect x="6" y="8" width="16" height="4" rx="2" className="fill-petrol-900" />
        <rect x="6" y="16" width="9" height="4" rx="2" className="fill-petrol-900" />
      </svg>
      <span
        className={`font-display text-lg font-semibold tracking-tight ${
          onDark ? 'text-white' : 'text-ink'
        }`}
      >
        BorrowWise
      </span>
    </div>
  )
}
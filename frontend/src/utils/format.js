// Shared display helpers. Indian digit grouping: 12,34,567
export function formatINR(value, decimals = 0) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value)
}

// Whole rupees when there are no paise (₹4,500), otherwise two decimals (₹4,328.61)
export function formatINRAuto(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return formatINR(value, Number.isInteger(value) ? 0 : 2)
}

export function formatPercent(value, decimals = 1) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${value.toFixed(decimals)}%`
}

export function formatMonths(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  const rounded = Number(value.toFixed(1))
  return `${rounded} ${rounded === 1 ? 'month' : 'months'}`
}

// "2025-01-15" -> "15 Jan 2025"
export function formatDate(iso) {
  if (!iso) return '—'
  const date = new Date(`${iso}T00:00:00`)
  return new Intl.DateTimeFormat('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  }).format(date)
}

// plural(1, 'loan') -> "1 loan", plural(3, 'loan') -> "3 loans"
export function plural(count, word) {
  return `${count} ${word}${count === 1 ? '' : 's'}`
}
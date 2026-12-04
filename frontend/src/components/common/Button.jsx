const variants = {
  primary: 'bg-petrol-700 text-white hover:bg-petrol-800',
  secondary: 'border border-line bg-surface text-ink hover:bg-paper',
}

export default function Button({ variant = 'primary', className = '', ...props }) {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2.5 text-sm font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-50 ${variants[variant]} ${className}`}
      {...props}
    />
  )
}
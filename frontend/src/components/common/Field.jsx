import { useId } from 'react'

export default function Field({
  label,
  hint,
  error,
  prefix,
  suffix,
  optional = false,
  ...inputProps
}) {
  const id = useId()
  const messageId = `${id}-message`

  return (
    <div>
      <label
        htmlFor={id}
        className="mb-1.5 flex items-baseline justify-between text-sm font-medium"
      >
        <span>{label}</span>
        {optional && <span className="text-xs font-normal text-muted">Optional</span>}
      </label>

      <div
        className={`flex items-center rounded-lg border bg-surface focus-within:ring-2 ${
          error
            ? 'border-risk focus-within:ring-risk/20'
            : 'border-line focus-within:border-petrol-600 focus-within:ring-petrol-600/20'
        }`}
      >
        {prefix && <span className="pl-3 text-muted">{prefix}</span>}
        <input
          id={id}
          inputMode="decimal"
          autoComplete="off"
          aria-invalid={Boolean(error)}
          aria-describedby={error || hint ? messageId : undefined}
          className="w-full bg-transparent px-3 py-2.5 tabular-nums outline-none"
          {...inputProps}
        />
        {suffix && <span className="pr-3 text-sm whitespace-nowrap text-muted">{suffix}</span>}
      </div>

      {error ? (
        <p id={messageId} className="mt-1.5 text-sm text-risk-ink">
          {error}
        </p>
      ) : hint ? (
        <p id={messageId} className="mt-1.5 text-sm text-muted">
          {hint}
        </p>
      ) : null}
    </div>
  )
}
import { useCallback, useEffect, useState } from 'react'
import { getRepaymentSummary, listLoans } from '../services/loansApi'

export default function useLoans() {
  const [state, setState] = useState({
    status: 'loading',
    loans: [],
    summary: null,
    error: null,
  })

  // Reloading does not flash a loading state, so the page doesn't jump
  const load = useCallback(async () => {
    try {
      const [loans, summary] = await Promise.all([
        listLoans(),
        getRepaymentSummary(),
      ])
      setState({ status: 'ready', loans, summary, error: null })
    } catch (error) {
      setState((previous) => ({ ...previous, status: 'error', error: error.message }))
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  return { ...state, reload: load }
}
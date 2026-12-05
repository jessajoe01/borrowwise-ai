import { useEffect, useMemo, useState } from 'react'
import { compareLoans, simulateLoan } from '../services/loansApi'
import { buildRequests } from '../utils/simulatorInputs'
import useDebouncedValue from './useDebouncedValue'

const IDLE = {
  status: 'idle',
  result: null,
  comparison: null,
  context: null,
  error: null,
}

export default function useSimulation(loanForm, financeForm) {
  // A string compares by value, so the debounce only fires on real changes
  const requestKey = useMemo(
    () => JSON.stringify(buildRequests(loanForm, financeForm)),
    [loanForm, financeForm]
  )
  const debouncedKey = useDebouncedValue(requestKey, 400)
  const [state, setState] = useState(IDLE)

  useEffect(() => {
    const { simulate, compare } = JSON.parse(debouncedKey)

    if (!simulate) {
      setState(IDLE)
      return
    }

    // If the inputs change again before the answer arrives, ignore the old answer
    let cancelled = false
    setState((previous) => ({ ...previous, status: 'loading', error: null }))

    Promise.all([simulateLoan(simulate), compareLoans(compare)])
      .then(([result, comparison]) => {
        if (cancelled) return
        setState({
          status: 'ready',
          result,
          comparison,
          context: simulate.financial_context ?? null,
          error: null,
        })
      })
      .catch((error) => {
        if (cancelled) return
        setState({ ...IDLE, status: 'error', error: error.message })
      })

    return () => {
      cancelled = true
    }
  }, [debouncedKey])

  return state
}
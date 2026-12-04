import { useEffect, useState } from 'react'
import { apiRequest } from '../../services/api'
import StatusChip from './StatusChip'

export default function ModuleStatus({ module }) {
  const [state, setState] = useState({ loading: true, data: null, error: null })

  useEffect(() => {
    apiRequest(`/${module}/ping`)
      .then((data) => setState({ loading: false, data, error: null }))
      .catch((error) =>
        setState({ loading: false, data: null, error: error.message })
      )
  }, [module])

  if (state.loading) {
    return <p className="text-muted">Connecting to the backend...</p>
  }

  if (state.error) {
    return (
      <StatusChip tone="risk">
        Can't reach the backend. Check that the API server is running.
      </StatusChip>
    )
  }

  return (
    <StatusChip tone="good">
      Backend module "{state.data.module}" is {state.data.status}
    </StatusChip>
  )
}
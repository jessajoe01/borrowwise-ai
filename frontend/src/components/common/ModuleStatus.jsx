import { useEffect, useState } from 'react'
import { apiRequest } from '../../services/api'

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
    return <p className="mt-4 text-stone-500">Connecting to backend...</p>
  }

  if (state.error) {
    return (
      <p className="mt-4 rounded-lg bg-red-50 px-4 py-3 text-red-700">
        Could not reach the backend: {state.error}
      </p>
    )
  }

  return (
    <p className="mt-4 rounded-lg bg-emerald-50 px-4 py-3 text-emerald-800">
      Backend module "{state.data.module}" is {state.data.status}.
    </p>
  )
}
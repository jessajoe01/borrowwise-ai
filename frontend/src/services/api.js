const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'

async function readErrorMessage(response) {
  try {
    const body = await response.json()
    if (typeof body.detail === 'string') return body.detail
    if (Array.isArray(body.detail) && body.detail[0]?.msg) {
      // FastAPI prefixes custom validation messages with "Value error, "
      return body.detail[0].msg.replace(/^Value error, /, '')
    }
  } catch {
    // The response had no readable JSON body. Fall through.
  }
  return `Request failed with status ${response.status}`
}

export async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  if (!response.ok) {
    throw new Error(await readErrorMessage(response))
  }

  // DELETE answers with "204 No Content": there is no body to read
  if (response.status === 204) return null

  return response.json()
}
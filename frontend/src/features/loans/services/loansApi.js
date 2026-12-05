import { apiRequest } from '../../../services/api'

function post(path, body) {
  return apiRequest(path, { method: 'POST', body: JSON.stringify(body) })
}

export function simulateLoan(payload) {
  return post('/loans/simulate', payload)
}

export function compareLoans(payload) {
  return post('/loans/compare', payload)
}
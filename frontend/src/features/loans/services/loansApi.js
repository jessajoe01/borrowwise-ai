import { apiRequest } from '../../../services/api'

function send(method, path, body) {
  return apiRequest(path, {
    method,
    ...(body !== undefined && { body: JSON.stringify(body) }),
  })
}

// Simulator
export const simulateLoan = (payload) => send('POST', '/loans/simulate', payload)
export const compareLoans = (payload) => send('POST', '/loans/compare', payload)

// Loan records
export const listLoans = () => send('GET', '/loans')
export const createLoan = (payload) => send('POST', '/loans', payload)
export const updateLoan = (id, payload) => send('PUT', `/loans/${id}`, payload)
export const deleteLoan = (id) => send('DELETE', `/loans/${id}`)
export const getRepaymentSummary = () => send('GET', '/loans/repayment-summary')

// Repayments
export const listRepayments = (loanId) =>
  send('GET', `/loans/${loanId}/repayments`)
export const createRepayment = (loanId, payload) =>
  send('POST', `/loans/${loanId}/repayments`, payload)
export const updateRepayment = (loanId, repaymentId, payload) =>
  send('PUT', `/loans/${loanId}/repayments/${repaymentId}`, payload)
export const deleteRepayment = (loanId, repaymentId) =>
  send('DELETE', `/loans/${loanId}/repayments/${repaymentId}`)
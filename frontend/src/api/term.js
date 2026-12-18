import request from './request'

export function listTerms() {
  return request({ url: '/terms', method: 'get' })
}
export function createTerm(data) {
  return request({ url: '/terms', method: 'post', data })
}
export function updateTerm(id, data) {
  return request({ url: `/terms/${id}`, method: 'put', data })
}
export function deleteTerm(id) {
  return request({ url: `/terms/${id}`, method: 'delete' })
}
export function changeTermStatus(id, status) {
  return request({ url: `/terms/${id}/status`, method: 'post', data: { status } })
}

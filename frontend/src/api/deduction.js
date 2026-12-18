import request from './request'

export function listDeductions(params) {
  return request({ url: '/deductions', method: 'get', params })
}
export function createDeduction(data) {
  return request({ url: '/deductions', method: 'post', data })
}
export function deleteDeduction(id) {
  return request({ url: `/deductions/${id}`, method: 'delete' })
}

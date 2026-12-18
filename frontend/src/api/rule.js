import request from './request'

export function listRules(params) {
  return request({ url: '/rules', method: 'get', params })
}
export function createRule(data) {
  return request({ url: '/rules', method: 'post', data })
}
export function updateRule(id, data) {
  return request({ url: `/rules/${id}`, method: 'put', data })
}
export function deleteRule(id) {
  return request({ url: `/rules/${id}`, method: 'delete' })
}

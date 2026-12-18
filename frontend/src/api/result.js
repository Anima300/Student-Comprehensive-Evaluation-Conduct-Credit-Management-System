import request from './request'

export function calculateResults(termId) {
  return request({ url: '/results/calculate', method: 'post', params: { termId } })
}
export function getRanking(params) {
  return request({ url: '/results/ranking', method: 'get', params })
}
export function getMyResult(params, config = {}) {
  return request({ url: '/results/me', method: 'get', params, ...config })
}
export function getStudentResult(studentId, params) {
  return request({ url: `/results/${studentId}`, method: 'get', params })
}

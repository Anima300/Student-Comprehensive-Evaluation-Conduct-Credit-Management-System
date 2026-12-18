import request from './request'

export function getReviewQueue(params) {
  return request({ url: '/reviews/queue', method: 'get', params })
}
export function getReviewStats(params) {
  return request({ url: '/reviews/stats', method: 'get', params })
}
export function approveApplication(id, data) {
  return request({ url: `/reviews/${id}/approve`, method: 'post', data })
}
export function rejectApplication(id, data) {
  return request({ url: `/reviews/${id}/reject`, method: 'post', data })
}
export function returnApplication(id, data) {
  return request({ url: `/reviews/${id}/return`, method: 'post', data })
}
export function batchApproveApplications(data) {
  return request({ url: '/reviews/batch-approve', method: 'post', data })
}

import request from './request'

export function listMyApplications(params) {
  return request({ url: '/applications/my', method: 'get', params })
}
export function getApplication(id) {
  return request({ url: `/applications/${id}`, method: 'get' })
}
export function createApplication(data) {
  return request({ url: '/applications', method: 'post', data })
}
export function resubmitApplication(id, data) {
  return request({ url: `/applications/${id}/resubmit`, method: 'post', data })
}

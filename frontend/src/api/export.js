import request from './request'

export function downloadRanking(params) {
  return request({ url: '/export/ranking', method: 'get', params, responseType: 'blob', timeout: 60000 })
}
export function downloadStudentReport(studentId, params) {
  return request({
    url: `/export/student/${studentId}`,
    method: 'get',
    params,
    responseType: 'blob',
    timeout: 60000
  })
}

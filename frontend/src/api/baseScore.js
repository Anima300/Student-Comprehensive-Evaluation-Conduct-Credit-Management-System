import request from './request'

export function listBaseScores(params) {
  return request({ url: '/base-scores', method: 'get', params })
}
export function saveBaseScore(data) {
  return request({ url: '/base-scores', method: 'post', data })
}
export function downloadBaseTemplate(params) {
  return request({ url: '/base-scores/template', method: 'get', params, responseType: 'blob' })
}
export function importBaseScores(termId, file) {
  const form = new FormData()
  form.append('file', file)
  return request({
    url: '/base-scores/import',
    method: 'post',
    params: { termId },
    data: form,
    timeout: 60000
  })
}

import request from './request'

export function uploadFile(file) {
  const form = new FormData()
  form.append('file', file)
  return request({
    url: '/files/upload',
    method: 'post',
    data: form,
    timeout: 60000
  })
}

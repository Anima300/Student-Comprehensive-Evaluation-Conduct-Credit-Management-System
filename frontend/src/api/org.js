import request from './request'

// Majors
export function listMajors() {
  return request({ url: '/majors', method: 'get' })
}
export function createMajor(data) {
  return request({ url: '/majors', method: 'post', data })
}
export function updateMajor(id, data) {
  return request({ url: `/majors/${id}`, method: 'put', data })
}
export function deleteMajor(id) {
  return request({ url: `/majors/${id}`, method: 'delete' })
}

// Classes
export function listClasses(params) {
  return request({ url: '/classes', method: 'get', params })
}
export function createClass(data) {
  return request({ url: '/classes', method: 'post', data })
}
export function updateClass(id, data) {
  return request({ url: `/classes/${id}`, method: 'put', data })
}
export function deleteClass(id) {
  return request({ url: `/classes/${id}`, method: 'delete' })
}
export function listClassStudents(id) {
  return request({ url: `/classes/${id}/students`, method: 'get' })
}

// Accounts
export function listUsers(params) {
  return request({ url: '/users', method: 'get', params })
}
export function createUser(data) {
  return request({ url: '/users', method: 'post', data })
}
export function updateUser(id, data) {
  return request({ url: `/users/${id}`, method: 'put', data })
}
export function deleteUser(id) {
  return request({ url: `/users/${id}`, method: 'delete' })
}

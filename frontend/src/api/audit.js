import request from './request'

export function listAuditLogs(params) {
  return request({ url: '/audit-logs', method: 'get', params })
}

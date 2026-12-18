import request from './request'

export function getStatsOverview(params) {
  return request({ url: '/stats/overview', method: 'get', params })
}

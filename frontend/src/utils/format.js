import {
  ACTION_LABELS,
  APP_STATUS_LABELS,
  APP_STATUS_TYPES,
  CATEGORY_TYPE_LABELS,
  CATEGORY_TYPE_TYPES,
  ROLE_LABELS,
  TERM_STATUS_LABELS,
  TERM_STATUS_TYPES
} from './constants'

export function formatDateTime(value) {
  if (!value) return '—'
  const text = String(value).replace('T', ' ')
  return text.length > 16 ? text.slice(0, 16) : text
}

export function formatDate(value) {
  if (!value) return '—'
  return String(value).slice(0, 10)
}

export function formatScore(value) {
  if (value === null || value === undefined || value === '') return '—'
  const number = Number(value)
  if (Number.isNaN(number)) return value
  return number.toFixed(2)
}

export function formatPoints(value) {
  if (value === null || value === undefined || value === '') return '—'
  const number = Number(value)
  if (Number.isNaN(number)) return value
  return number.toFixed(2).replace(/\.00$/, '').replace(/(\.\d)0$/, '$1')
}

export function appStatusLabel(status) {
  return APP_STATUS_LABELS[status] || status || '—'
}

export function appStatusType(status) {
  return APP_STATUS_TYPES[status] || 'info'
}

export function termStatusLabel(status) {
  return TERM_STATUS_LABELS[status] || status || '—'
}

export function termStatusType(status) {
  return TERM_STATUS_TYPES[status] || 'info'
}

export function actionLabel(action) {
  return ACTION_LABELS[action] || action || '—'
}

export function roleLabel(role) {
  return ROLE_LABELS[role] || role || '—'
}

export function categoryTypeLabel(type) {
  return CATEGORY_TYPE_LABELS[type] || type || '—'
}

export function categoryTypeType(type) {
  return CATEGORY_TYPE_TYPES[type] || 'info'
}

export function isImageAttachment(type, name) {
  if (type && type.startsWith('image/')) return true
  return /\.(png|jpe?g|gif|webp)$/i.test(name || '')
}

export function isPdfAttachment(type, name) {
  if (type === 'application/pdf') return true
  return /\.pdf$/i.test(name || '')
}

export const TOKEN_KEY = 'evaluation_token'
export const USER_KEY = 'evaluation_user'

export const ROLE_LABELS = {
  STUDENT: 'Student',
  REP: 'Class Representative',
  ADVISOR: 'Advisor',
  ADMIN: 'Administrator'
}

export const ROLE_SHORT_LABELS = {
  STUDENT: 'Student',
  REP: 'Class Rep',
  ADVISOR: 'Advisor',
  ADMIN: 'Admin'
}

export const APP_STATUS_LABELS = {
  PENDING_L1: 'Pending L1',
  PENDING_L2: 'Pending L2',
  APPROVED: 'Approved',
  REJECTED_L1: 'Rejected L1',
  REJECTED_L2: 'Rejected L2',
  RETURNED_L1: 'Returned L1',
  RETURNED_L2: 'Returned L2'
}

export const APP_STATUS_TYPES = {
  PENDING_L1: 'warning',
  PENDING_L2: 'warning',
  APPROVED: 'success',
  REJECTED_L1: 'danger',
  REJECTED_L2: 'danger',
  RETURNED_L1: 'info',
  RETURNED_L2: 'info'
}

export const TERM_STATUS_LABELS = {
  OPEN: 'Open',
  REVIEW_L1: 'Review L1',
  REVIEW_L2: 'Review L2',
  CALCULATED: 'Calculated',
  PUBLISHED: 'Published',
  ARCHIVED: 'Archived'
}

export const TERM_STATUS_TYPES = {
  OPEN: 'success',
  REVIEW_L1: 'warning',
  REVIEW_L2: 'warning',
  CALCULATED: 'primary',
  PUBLISHED: 'info',
  ARCHIVED: 'info'
}

export const TERM_STATUS_ACTIONS = {
  OPEN: 'Reopen submissions',
  REVIEW_L1: 'Open Tier-1 review',
  REVIEW_L2: 'Open Tier-2 review',
  CALCULATED: 'Calculate results',
  PUBLISHED: 'Publish',
  ARCHIVED: 'Archive'
}

export const CATEGORY_TYPE_LABELS = {
  BASE: 'Base',
  BONUS: 'Bonus',
  DEDUCTION: 'Deduction'
}

export const CATEGORY_TYPE_TYPES = {
  BASE: '',
  BONUS: 'success',
  DEDUCTION: 'danger'
}

export const ACTION_LABELS = {
  APPROVE: 'Approve',
  REJECT: 'Reject',
  RETURN: 'Return for revision'
}

export const APP_STATUS_OPTIONS = [
  'PENDING_L1',
  'PENDING_L2',
  'APPROVED',
  'REJECTED_L1',
  'REJECTED_L2',
  'RETURNED_L1',
  'RETURNED_L2'
].map((value) => ({ value, label: APP_STATUS_LABELS[value] }))

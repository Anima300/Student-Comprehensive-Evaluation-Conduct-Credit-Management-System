// Mid-term change checks for topic 6 (CR-6A and CR-6B).
// Run against the seeded, running application.
const BASE = process.env.API_BASE || 'http://127.0.0.1:8080'
let checks = 0

function check(name, condition, detail = '') {
  if (!condition) throw new Error(`${name} ${detail}`)
  checks += 1
  console.log(`PASS ${String(checks).padStart(2, '0')} ${name}${detail ? ' — ' + detail : ''}`)
}

async function request(url, { method = 'GET', token, body } = {}) {
  const headers = {}
  if (token) headers.Authorization = `Bearer ${token}`
  let payload
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  const response = await fetch(BASE + url, { method, headers, body: payload })
  return { status: response.status, data: await response.json() }
}

async function login(username) {
  const response = await request('/api/auth/login', { method: 'POST', body: { username, password: '123456' } })
  if (response.status !== 200) throw new Error(`login ${username}: ${response.data.msg}`)
  return response.data.data
}

async function main() {
  const admin = await login('admin')
  const student = await login('student1')

  // CR-6A: category caps exist for bonus categories and are applied in stored breakdowns.
  const categories = await request('/api/categories', { token: admin.token })
  check('categories are readable by admin', categories.status === 200)
  const bonusCategories = categories.data.data.filter((row) => row.type === 'BONUS')
  check('three bonus categories have configurable numeric caps',
    bonusCategories.length === 3 && bonusCategories.every((row) => Number.isFinite(Number(row.maxScore))),
    bonusCategories.map((row) => `${row.name}=${row.maxScore}`).join(', '))

  const result = await request('/api/results/me?termId=1', { token: student.token })
  check('student can read the published-term result', result.status === 200)
  const breakdown = result.data.data.breakdown
  const cappedRows = breakdown.filter((row) => row.type === 'BASE' || row.type === 'BONUS')
  const cappedRuleOk = cappedRows.every((row) =>
    row.capped !== null && row.capped !== undefined &&
    Math.abs(Number(row.capped) - Math.min(Number(row.raw), Number(row.cap))) < 0.001)
  check('CR-6A: raw, cap and capped are stored and capped = min(raw, cap)', cappedRuleOk,
    `rows=${cappedRows.length}`)
  const bonusRow = breakdown.find((row) => row.categoryName === 'Volunteer Service')
  check('CR-6A: bonus row exposes raw and capped independently', bonusRow !== undefined &&
    bonusRow.raw !== undefined && bonusRow.capped !== undefined,
    bonusRow ? `raw=${bonusRow.raw}, cap=${bonusRow.cap}, capped=${bonusRow.capped}` : '')

  // CR-6B: the student-visible application detail contains both review tiers.
  const application = await request('/api/applications/1', { token: student.token })
  check('student can read application 1 detail', application.status === 200)
  const logs = application.data.data.reviewLogs || []
  check('CR-6B: application 1 has a two-decision review history', logs.length === 2)
  check('CR-6B: both class representative and advisor tiers are present',
    logs.some((log) => log.tier === 1) && logs.some((log) => log.tier === 2))
  check('CR-6B: every decision stores reviewer, action, comment and timestamp',
    logs.every((log) => log.reviewerName && log.action && log.comment !== undefined && log.createdAt),
    logs.map((log) => `T${log.tier} ${log.action} by ${log.reviewerName}`).join('; '))
  check('CR-6B: review history is ordered oldest to newest',
    logs.every((log, index) => index === 0 || Date.parse(logs[index - 1].createdAt) <= Date.parse(log.createdAt)))

  console.log(`\nALL ${checks} MIDTERM CHECKS PASSED (CR-6A / CR-6B)`)
}

main().catch((error) => {
  console.error('MIDTERM VERIFICATION FAILED:', error.message)
  process.exit(1)
})

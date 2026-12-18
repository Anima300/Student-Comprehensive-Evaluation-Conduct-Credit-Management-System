// End-to-end smoke test for work packages 1-4 against a freshly seeded database.
// Usage: node tools/smoke_review.mjs  (backend on http://127.0.0.1:8080, DB freshly seeded)
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'

const BASE = process.env.API_BASE || 'http://127.0.0.1:8080'
const OUT = path.resolve('tools/out')
fs.mkdirSync(OUT, { recursive: true })
let checks = 0

function pass(name, extra = '') {
  checks++
  console.log(`PASS ${String(checks).padStart(2, '0')} ${name}${extra ? ' — ' + extra : ''}`)
}

async function api(url, { method = 'GET', token, body } = {}) {
  const headers = {}
  if (token) headers.Authorization = `Bearer ${token}`
  let payload
  if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  const response = await fetch(BASE + url, { method, headers, body: payload })
  const contentType = response.headers.get('content-type') || ''
  let data
  if (contentType.includes('application/json')) {
    data = await response.json()
  } else {
    data = Buffer.from(await response.arrayBuffer())
  }
  return { status: response.status, data, headers: response.headers }
}

const payload = (r) => r.data?.data
const message = (r) => r.data?.msg || ''
function expectStatus(name, r, expected) {
  assert.equal(r.status, expected, `${name}: expected HTTP ${expected}, got ${r.status} ${message(r)}`)
  pass(name, `HTTP ${expected}`)
}

async function login(username) {
  const r = await api('/api/auth/login', {
    method: 'POST',
    body: { username, password: '123456' }
  })
  assert.equal(r.status, 200, `login ${username}: ${r.status} ${message(r)}`)
  return payload(r).token
}

async function waitForBackend() {
  for (let i = 0; i < 30; i++) {
    try {
      const r = await api('/api/auth/login', { method: 'POST', body: { username: 'admin', password: '123456' } })
      if (r.status === 200) return
    } catch (error) {
      // retry
    }
    await new Promise((resolve) => setTimeout(resolve, 1000))
  }
  throw new Error('Backend did not start')
}

async function main() {
  await waitForBackend()
  const admin = await login('admin')
  const advisor1 = await login('advisor1')
  const advisor2 = await login('advisor2')
  const rep1 = await login('rep1')
  const rep2 = await login('rep2')
  const rep3 = await login('rep3')
  const student1 = await login('student1')
  const student2 = await login('student2')
  pass('demo accounts authenticate', 'admin, advisor1/2, rep1/2/3, student1/2')

  // ---------------------------------------------------------------
  // WP1: data isolation and the review queue
  // ---------------------------------------------------------------
  let r = await api('/api/auth/me', { token: rep1 })
  expectStatus('GET /api/auth/me', r, 200)
  assert.equal(payload(r).role, 'REP')

  r = await api('/api/reviews/queue?tier=1', { token: rep1 })
  expectStatus('rep1 tier-1 queue', r, 200)
  let ids = payload(r).records.map((x) => x.id)
  assert.ok(ids.includes(5), 'class 1 pending application 5 should be visible')
  assert.ok(!ids.includes(6), 'class 2 application 6 must not be visible to rep1')
  assert.ok(!ids.includes(7), 'class 3 application 7 must not be visible to rep1')
  assert.ok(!ids.includes(10), 'returned application 10 is not pending')
  pass('rep1 sees only own-class pending applications', `ids=${ids.join(',')}`)

  r = await api('/api/reviews/queue?tier=2', { token: rep1 })
  expectStatus('rep cannot query tier 2', r, 403)

  r = await api('/api/reviews/queue?tier=2', { token: advisor1 })
  expectStatus('advisor1 tier-2 queue', r, 200)
  ids = payload(r).records.map((x) => x.id)
  assert.deepEqual(ids.sort((a, b) => a - b), [8, 9])
  assert.ok(payload(r).records.every((x) => [1, 2].includes(x.classId)))
  pass('advisor1 sees only advised classes in tier 2')

  r = await api('/api/reviews/queue?tier=2', { token: advisor2 })
  expectStatus('advisor2 tier-2 queue', r, 200)
  assert.equal(payload(r).records.length, 0)
  pass('advisor2 sees no applications from classes 1/2')

  r = await api('/api/reviews/queue?tier=1', { token: student1 })
  expectStatus('student cannot query review queue', r, 403)

  r = await api('/api/reviews/stats', { token: rep1 })
  expectStatus('GET /api/reviews/stats', r, 200)
  assert.equal(payload(r).tier1Pending, 1)
  assert.equal(payload(r).tier2Pending, 1)
  assert.equal(payload(r).returned, 1)
  assert.equal(payload(r).approved, 2)
  pass('rep1 stats match the seeded data', JSON.stringify(payload(r)))

  // comment validation and points validation on PENDING_L1 app 5
  r = await api('/api/reviews/5/reject', { method: 'POST', token: rep1, body: { comment: '   ' } })
  expectStatus('reject without comment is a validation error', r, 400)
  r = await api('/api/reviews/5/return', { method: 'POST', token: rep1, body: { comment: '' } })
  expectStatus('return without comment is a validation error', r, 400)
  r = await api('/api/reviews/5/approve', { method: 'POST', token: rep1, body: { points: 99, comment: 'too many' } })
  expectStatus('points outside rule range are rejected', r, 400)

  r = await api('/api/reviews/5/approve', { method: 'POST', token: rep1, body: { points: 2, comment: 'Tier-1 verified' } })
  expectStatus('rep1 approves application 5 at tier 1', r, 200)
  assert.equal(payload(r).status, 'PENDING_L2')
  assert.equal(Number(payload(r).awardedPoints), 2)
  assert.equal(payload(r).version, 2)
  pass('tier-1 approval forwards PENDING_L2 with recommended points')

  r = await api('/api/reviews/6/approve', { method: 'POST', token: rep1, body: { points: 2, comment: 'cross class' } })
  expectStatus('rep1 cannot approve class 2 application 6', r, 403)
  r = await api('/api/applications/6', { token: rep1 })
  expectStatus('rep1 cannot view class 2 application detail', r, 403)

  // advisor immediate class reassignment
  r = await api('/api/classes', { token: advisor1 })
  expectStatus('advisor1 class list', r, 200)
  assert.deepEqual(payload(r).map((c) => c.id).sort((a, b) => a - b), [1, 2])
  r = await api('/api/users/2', { method: 'PUT', token: admin, body: { advisorClassIds: [1] } })
  expectStatus('admin removes class 2 from advisor1', r, 200)
  r = await api('/api/reviews/queue?tier=2', { token: advisor1 })
  expectStatus('advisor1 queue after reassignment', r, 200)
  assert.deepEqual(payload(r).records.map((x) => x.id).sort((a, b) => a - b), [5, 8])
  pass('class reassignment takes effect immediately')
  r = await api('/api/users/2', { method: 'PUT', token: admin, body: { advisorClassIds: [1, 2] } })
  expectStatus('admin restores class 2', r, 200)
  r = await api('/api/reviews/queue?tier=2', { token: advisor1 })
  assert.deepEqual(payload(r).records.map((x) => x.id).sort((a, b) => a - b), [5, 8, 9])
  pass('advisor1 sees class 2 again after restore')

  // ---------------------------------------------------------------
  // WP1: duplicate submission, resubmission and batch rollback
  // ---------------------------------------------------------------
  r = await api('/api/applications', {
    method: 'POST',
    token: student1,
    body: { termId: 2, ruleId: 1, reason: 'duplicate attempt' }
  })
  expectStatus('duplicate award item is rejected', r, 400)
  r = await api('/api/applications', {
    method: 'POST',
    token: student2,
    body: { termId: 2, ruleId: 1, reason: 'duplicate of returned application' }
  })
  expectStatus('duplicate of a returned item tells the student to resubmit', r, 400)
  r = await api('/api/applications/10/resubmit', {
    method: 'POST',
    token: student2,
    body: { reason: 'Resubmitted with an updated evidence summary.' }
  })
  expectStatus('returned application can be resubmitted', r, 200)
  assert.equal(payload(r).status, 'PENDING_L1')
  assert.equal(payload(r).version, 3)
  pass('resubmission increments version')

  // student1 creates a fresh tier-1 application for batch testing
  r = await api('/api/applications', {
    method: 'POST',
    token: student1,
    body: { termId: 2, ruleId: 4, reason: 'National contest certificate.' }
  })
  expectStatus('student1 creates a new application (rule 4)', r, 200)
  const newAppId = payload(r).id
  assert.equal(payload(r).status, 'PENDING_L1')

  r = await api('/api/reviews/batch-approve', {
    method: 'POST',
    token: rep1,
    body: { ids: [newAppId, 9], comment: 'must roll back' }
  })
  expectStatus('batch with an out-of-scope tier-2 id fails', r, 403)
  assert.ok(message(r).includes(String(9)), 'error should identify the failing id')
  r = await api(`/api/applications/${newAppId}`, { token: rep1 })
  expectStatus('application from failed batch is readable', r, 200)
  assert.equal(payload(r).status, 'PENDING_L1')
  assert.equal(payload(r).version, 1)
  pass('failed batch is rolled back as a whole')

  r = await api(`/api/reviews/${newAppId}/reject`, { method: 'POST', token: rep1, body: { comment: 'Certificate is not legible.' } })
  expectStatus('rep1 rejects the test application with a comment', r, 200)
  assert.equal(payload(r).status, 'REJECTED_L1')

  // concurrent approvals by rep2 of application 6 (PENDING_L1, class 2)
  const concurrent = await Promise.all([
    api('/api/reviews/6/approve', { method: 'POST', token: rep2, body: { points: 2, comment: 'concurrent A' } }),
    api('/api/reviews/6/approve', { method: 'POST', token: rep2, body: { points: 2, comment: 'concurrent B' } })
  ])
  const concurrentStatuses = concurrent.map((x) => x.status).sort((a, b) => a - b)
  assert.deepEqual(concurrentStatuses, [200, 409])
  pass('two concurrent approvals: one success and one 409', `statuses=${concurrentStatuses.join(',')}`)
  r = await api('/api/applications/6', { token: rep2 })
  expectStatus('application 6 after concurrent approvals', r, 200)
  assert.equal(payload(r).status, 'PENDING_L2')
  assert.equal(payload(r).version, 2)
  assert.equal(payload(r).reviewLogs.filter((log) => log.tier === 1 && log.action === 'APPROVE').length, 1)
  pass('concurrent approvals produced exactly one tier-1 review row')

  // ---------------------------------------------------------------
  // WP1: term stage gating for tier 2
  // ---------------------------------------------------------------
  r = await api('/api/reviews/8/approve', { method: 'POST', token: advisor1, body: { points: 3, comment: 'trying before review stage' } })
  expectStatus('advisor1 tier-2 approval is blocked while the term is OPEN', r, 409)

  r = await api('/api/terms/2/status', { method: 'POST', token: admin, body: { status: 'REVIEW_L1' } })
  expectStatus('admin opens tier-1 review (OPEN -> REVIEW_L1)', r, 200)
  r = await api('/api/reviews/8/approve', { method: 'POST', token: advisor1, body: { points: 3, comment: 'Tier-2 confirmed' } })
  expectStatus('advisor1 approves application 8 in REVIEW_L1', r, 200)
  assert.equal(payload(r).status, 'APPROVED')
  assert.equal(Number(payload(r).awardedPoints), 3)
  assert.equal(payload(r).version, 3)
  pass('tier-2 approval freezes awarded points')

  // ---------------------------------------------------------------
  // WP2: base scores and deductions
  // ---------------------------------------------------------------
  r = await api('/api/base-scores?termId=2&classId=1', { token: advisor1 })
  expectStatus('GET /api/base-scores', r, 200)
  assert.equal(payload(r).length, 12)
  pass('base score grid returns 4 students x 3 base categories')

  r = await api('/api/base-scores', {
    method: 'POST',
    token: advisor1,
    body: { studentId: 9, termId: 2, categoryId: 1, score: 92 }
  })
  expectStatus('POST /api/base-scores upsert', r, 200)
  assert.equal(Number(payload(r).score), 92)

  r = await api('/api/deductions', {
    method: 'POST',
    token: advisor1,
    body: {
      studentId: 9,
      termId: 2,
      categoryId: 7,
      ruleId: 8,
      points: 1,
      reason: 'Temporary verification deduction'
    }
  })
  expectStatus('POST /api/deductions', r, 200)
  const deductionId = payload(r).id
  r = await api('/api/deductions?termId=2&classId=1', { token: advisor1 })
  expectStatus('GET /api/deductions', r, 200)
  assert.ok(payload(r).some((d) => d.id === deductionId))
  r = await api(`/api/deductions/${deductionId}`, { method: 'DELETE', token: advisor1 })
  expectStatus('DELETE /api/deductions/{id}', r, 200)
  pass('deduction create/list/delete works')

  // ---------------------------------------------------------------
  // WP3: calculation, ranking and breakdowns
  // ---------------------------------------------------------------
  r = await api('/api/terms/2/status', { method: 'POST', token: admin, body: { status: 'REVIEW_L2' } })
  expectStatus('admin opens tier-2 review (REVIEW_L1 -> REVIEW_L2)', r, 200)
  r = await api('/api/results/calculate?termId=2', { method: 'POST', token: admin })
  expectStatus('POST /api/results/calculate', r, 200)
  r = await api('/api/terms/2', { token: admin })
  expectStatus('GET /api/terms/2', r, 200)
  assert.equal(payload(r).status, 'CALCULATED')
  assert.equal(payload(r).resultCount, 8)
  pass('calculation moves REVIEW_L2 -> CALCULATED and writes 8 results')

  r = await api('/api/results/ranking?termId=2&classId=1', { token: student1 })
  expectStatus('student can view own-class ranking', r, 200)
  let ranking = payload(r)
  assert.equal(ranking.length, 4)
  assert.deepEqual(ranking.map((x) => x.rank), [1, 2, 3, 4])
  pass('class ranking is ordered and scoped')

  r = await api('/api/results/ranking?termId=2&classId=2', { token: student1 })
  expectStatus('student cannot view another class ranking', r, 403)
  r = await api('/api/results/ranking?termId=2&majorId=1', { token: advisor1 })
  expectStatus('advisor can view major ranking for advised classes', r, 200)
  assert.equal(payload(r).length, 6)
  r = await api('/api/results/ranking?termId=2&majorId=1', { token: student1 })
  expectStatus('student cannot view major ranking', r, 403)
  r = await api('/api/results/me?termId=2', { token: student1 })
  expectStatus('GET /api/results/me', r, 200)
  assert.equal(Number(payload(r).finalScore), 91.2)
  assert.ok(payload(r).breakdown.length >= 7)
  pass('student breakdown returned with final score')
  r = await api('/api/results/13?termId=2', { token: rep1 })
  expectStatus('rep1 cannot view a class 3 student result', r, 403)

  // ---------------------------------------------------------------
  // WP4: export before publish (and capture files for later inspection)
  // ---------------------------------------------------------------
  r = await api('/api/export/ranking?termId=2&classId=1', { token: advisor1 })
  expectStatus('advisor1 exports class 1 ranking', r, 200)
  assert.ok(r.headers.get('content-disposition')?.includes('ranking_'))
  fs.writeFileSync(path.join(OUT, 'ranking_class1_before_publish.xlsx'), r.data)
  r = await api('/api/export/ranking?termId=2&classId=3', { token: advisor1 })
  expectStatus('advisor1 cannot export class 3 ranking', r, 403)
  r = await api('/api/export/student/7?termId=2', { token: advisor1 })
  expectStatus('advisor1 exports a student report', r, 200)
  assert.ok(r.headers.get('content-disposition')?.includes('report_'))
  fs.writeFileSync(path.join(OUT, 'report_student7.xlsx'), r.data)
  r = await api('/api/base-scores?termId=2&classId=1', { token: student1 })
  expectStatus('student cannot access base scores', r, 403)

  // ---------------------------------------------------------------
  // Acceptance 8: published term is frozen and blocked attempts are audited
  // ---------------------------------------------------------------
  r = await api('/api/terms/2/status', { method: 'POST', token: admin, body: { status: 'PUBLISHED' } })
  expectStatus('admin publishes calculated term', r, 200)

  r = await api('/api/applications', {
    method: 'POST',
    token: student1,
    body: { termId: 2, ruleId: 2, reason: 'attempt while published' }
  })
  expectStatus('submission on a published term is blocked', r, 409)
  r = await api('/api/reviews/7/approve', { method: 'POST', token: rep3, body: { points: 20, comment: 'attempt while published' } })
  expectStatus('review on a published term is blocked', r, 409)
  r = await api('/api/results/calculate?termId=2', { method: 'POST', token: admin })
  expectStatus('recalculation on a published term is blocked', r, 409)

  r = await api('/api/audit-logs?action=SUBMIT_BLOCKED&size=50', { token: admin })
  expectStatus('audit query for blocked submission', r, 200)
  assert.ok(payload(r).total >= 1)
  r = await api('/api/audit-logs?action=APPROVE_BLOCKED&size=50', { token: admin })
  expectStatus('audit query for blocked review', r, 200)
  assert.ok(payload(r).total >= 1)
  r = await api('/api/audit-logs?action=CALCULATE_BLOCKED&size=50', { token: admin })
  expectStatus('audit query for blocked calculation', r, 200)
  assert.ok(payload(r).total >= 1)
  pass('blocked attempts on a published term were audited')

  // ---------------------------------------------------------------
  // Reopen, batch approve, recalculate and verify the deterministic tie
  // ---------------------------------------------------------------
  r = await api('/api/terms/2/status', { method: 'POST', token: admin, body: { status: 'REVIEW_L2' } })
  expectStatus('admin reopens published term at REVIEW_L2', r, 200)
  r = await api('/api/results/12?termId=2', { token: admin })
  expectStatus('result 12 before the new approval', r, 200)
  const beforeBonus = Number(payload(r).finalScore)

  r = await api('/api/reviews/batch-approve', {
    method: 'POST',
    token: advisor1,
    body: { ids: [5, 9], comment: 'Batch confirmed after reopening' }
  })
  expectStatus('advisor1 batch-approves applications 5 and 9', r, 200)
  assert.equal(payload(r).length, 2)
  assert.ok(payload(r).every((x) => x.status === 'APPROVED'))
  pass('all-or-nothing batch approval succeeds for a valid batch')

  r = await api('/api/results/calculate?termId=2', { method: 'POST', token: admin })
  expectStatus('recalculate after the new approvals', r, 200)
  r = await api('/api/results/12?termId=2', { token: admin })
  expectStatus('result 12 after recalc', r, 200)
  assert.equal(Number(payload(r).finalScore), Number((beforeBonus + 2).toFixed(2)))
  pass('recalculation reflects the newly approved bonus points')

  r = await api('/api/results/ranking?termId=2&classId=1', { token: admin })
  expectStatus('final class 1 ranking', r, 200)
  ranking = payload(r)
  const liWei = ranking.find((x) => x.studentId === 7)
  const zhangMin = ranking.find((x) => x.studentId === 9)
  assert.equal(Number(liWei.finalScore), Number(zhangMin.finalScore))
  assert.equal(Number(liWei.baseTotal), Number(zhangMin.baseTotal))
  assert.ok(liWei.rank < zhangMin.rank)
  pass('tie is broken deterministically by student id', `scores=${liWei.finalScore}, ranks=${liWei.rank}/${zhangMin.rank}`)

  fs.writeFileSync(path.join(OUT, 'ranking_class1_final.xlsx'), (await api('/api/export/ranking?termId=2&classId=1', { token: admin })).data)
  fs.writeFileSync(path.join(OUT, 'report_student1_final.xlsx'), (await api('/api/export/student/7?termId=2', { token: student1 })).data)
  fs.writeFileSync(path.join(OUT, 'base_scores_template_class1.xlsx'), (await api('/api/base-scores/template?termId=2&classId=1', { token: admin })).data)
  fs.writeFileSync(path.join(OUT, 'ranking_class1.json'), JSON.stringify(ranking, null, 2))
  console.log(`\nALL ${checks} CHECKS PASSED`)
}

main().catch((error) => {
  console.error('SMOKE TEST FAILED:', error.message)
  console.error(error.stack)
  process.exit(1)
})

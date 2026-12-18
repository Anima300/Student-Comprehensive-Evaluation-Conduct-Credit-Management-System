// Smoke test for organization/rules CRUD, class-student lookup and file upload.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'

const BASE = process.env.API_BASE || 'http://127.0.0.1:8080'
const stamp = Date.now().toString().slice(-8)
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
  const data = contentType.includes('application/json')
    ? await response.json()
    : Buffer.from(await response.arrayBuffer())
  return { status: response.status, data, headers: response.headers }
}

const payload = (r) => r.data?.data
const message = (r) => r.data?.msg || ''
function ok(name, r, expected) {
  assert.equal(r.status, expected, `${name}: got ${r.status} ${message(r)}`)
  pass(name, `HTTP ${expected}`)
}

async function login(username) {
  return (await api('/api/auth/login', { method: 'POST', body: { username, password: '123456' } })).data.data.token
}

async function main() {
  const admin = await login('admin')
  const advisor = await login('advisor1')
  const student = await login('student1')

  let r = await api('/api/majors', { token: admin })
  ok('GET /api/majors', r, 200)
  assert.ok(payload(r).length >= 2)

  r = await api('/api/classes', { token: admin })
  ok('GET /api/classes as admin', r, 200)
  assert.ok(payload(r).length >= 3)
  r = await api('/api/classes', { token: advisor })
  ok('GET /api/classes as advisor (scoped)', r, 200)
  assert.deepEqual(payload(r).map((c) => c.id).sort((a, b) => a - b), [1, 2])
  r = await api('/api/classes', { token: student })
  ok('GET /api/classes as student (own class)', r, 200)
  assert.deepEqual(payload(r).map((c) => c.id), [1])

  r = await api('/api/classes/1/students', { token: advisor })
  ok('GET /api/classes/1/students as advisor', r, 200)
  assert.equal(payload(r).length, 4)
  r = await api('/api/classes/3/students', { token: advisor })
  ok('advisor cannot list students of an unadvised class', r, 403)
  r = await api('/api/classes/1/students', { token: student })
  ok('student cannot list class students', r, 403)
  r = await api('/api/users', { token: advisor })
  ok('advisor cannot list accounts', r, 403)

  r = await api('/api/users?role=STUDENT&keyword=20240101', { token: admin })
  ok('GET /api/users search', r, 200)
  assert.ok(payload(r).records.some((u) => u.username === 'student1'))

  // ---- temporary organization entities --------------------------------
  r = await api('/api/majors', { method: 'POST', token: admin, body: { name: `Test Major ${stamp}`, code: `TM${stamp}` } })
  ok('POST /api/majors', r, 200)
  const majorId = payload(r).id
  r = await api('/api/classes', { method: 'POST', token: admin, body: { name: `Test Class ${stamp}`, majorId, grade: 2024 } })
  ok('POST /api/classes', r, 200)
  const classId = payload(r).id

  r = await api('/api/users', {
    method: 'POST',
    token: admin,
    body: {
      username: `teststudent${stamp}`,
      realName: 'Test Student',
      role: 'STUDENT',
      studentNo: `T${stamp}`,
      classId,
      enrollmentYear: 2024
    }
  })
  ok('POST /api/users (student)', r, 200)
  const studentId = payload(r).id
  r = await api('/api/users', {
    method: 'POST',
    token: admin,
    body: { username: `testadvisor${stamp}`, realName: 'Test Advisor', role: 'ADVISOR', advisorClassIds: [classId] }
  })
  ok('POST /api/users (advisor)', r, 200)
  const advisorId = payload(r).id
  r = await api(`/api/users/${studentId}`, {
    method: 'PUT',
    token: admin,
    body: { realName: 'Test Student Updated', classId, studentNo: `T${stamp}` }
  })
  ok('PUT /api/users/{id}', r, 200)
  assert.equal(payload(r).realName, 'Test Student Updated')

  // ---- temporary rules and term ----------------------------------------
  r = await api('/api/categories', {
    method: 'POST',
    token: admin,
    body: { name: `Test Bonus ${stamp}`, code: `TB${stamp}`, type: 'BONUS', weight: 1, maxScore: 20, sortOrder: 99, status: 'ACTIVE' }
  })
  ok('POST /api/categories', r, 200)
  const categoryId = payload(r).id
  r = await api('/api/rules', {
    method: 'POST',
    token: admin,
    body: { categoryId, name: 'Test Rule', points: 2, minPoints: 0, maxPoints: 5, description: 'Temporary rule', status: 'ACTIVE' }
  })
  ok('POST /api/rules', r, 200)
  const ruleId = payload(r).id
  r = await api(`/api/rules/${ruleId}`, {
    method: 'PUT',
    token: admin,
    body: { categoryId, name: 'Test Rule Updated', points: 3, minPoints: 0, maxPoints: 5, description: 'Temporary rule', status: 'ACTIVE' }
  })
  ok('PUT /api/rules/{id}', r, 200)

  r = await api('/api/terms', {
    method: 'POST',
    token: admin,
    body: { name: `Test Term ${stamp}`, startDate: '2027-02-01', endDate: '2027-06-30' }
  })
  ok('POST /api/terms', r, 200)
  const termId = payload(r).id
  r = await api(`/api/terms/${termId}`, { method: 'GET', token: admin })
  ok('GET /api/terms/{id}', r, 200)
  assert.equal(payload(r).status, 'OPEN')

  // ---- file upload and public serving ----------------------------------
  const pngBase64 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9ZQmcAAAAASUVORK5CYII='
  const form = new FormData()
  form.append('file', new Blob([Buffer.from(pngBase64, 'base64')], { type: 'image/png' }), 'evidence.png')
  const uploadResponse = await fetch(`${BASE}/api/files/upload`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${student}` },
    body: form
  })
  const uploadJson = await uploadResponse.json()
  assert.equal(uploadResponse.status, 200, JSON.stringify(uploadJson))
  const fileUrl = uploadJson.data.url
  assert.ok(fileUrl.startsWith('/uploads/'))
  const fileResponse = await fetch(BASE + fileUrl)
  assert.equal(fileResponse.status, 200)
  assert.equal(fileResponse.headers.get('content-type'), 'image/png')
  pass('POST /api/files/upload and GET /uploads/{name}', fileUrl)
  const storedFile = path.resolve('backend', 'uploads', path.basename(fileUrl))
  if (fs.existsSync(storedFile)) fs.unlinkSync(storedFile)

  // ---- clean up --------------------------------------------------------
  r = await api(`/api/users/${studentId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary student', r, 200)
  r = await api(`/api/users/${advisorId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary advisor', r, 200)
  r = await api(`/api/classes/${classId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary class', r, 200)
  r = await api(`/api/majors/${majorId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary major', r, 200)
  r = await api(`/api/rules/${ruleId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary rule', r, 200)
  r = await api(`/api/categories/${categoryId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary category', r, 200)
  r = await api(`/api/terms/${termId}`, { method: 'DELETE', token: admin })
  ok('DELETE temporary term', r, 200)

  console.log(`\nALL ${checks} CRUD/UPLOAD CHECKS PASSED`)
}

main().catch((error) => {
  console.error('CRUD SMOKE FAILED:', error.message)
  console.error(error.stack)
  process.exit(1)
})

// Excel template/import checks. Run after tools/smoke_review.mjs and
// tools/prepare_excel_tests.py, against the same running backend.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'

const BASE = process.env.API_BASE || 'http://127.0.0.1:8080'
const OUT = path.resolve('tools/out')

async function jsonRequest(url, { method = 'GET', token, body } = {}) {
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

async function upload(filePath, token, termId) {
  const form = new FormData()
  const buffer = fs.readFileSync(filePath)
  form.append(
    'file',
    new Blob([buffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }),
    path.basename(filePath)
  )
  const response = await fetch(`${BASE}/api/base-scores/import?termId=${termId}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` },
    body: form
  })
  return { status: response.status, data: await response.json() }
}

async function main() {
  const login = await jsonRequest('/api/auth/login', {
    method: 'POST',
    body: { username: 'admin', password: '123456' }
  })
  assert.equal(login.status, 200)
  const token = login.data.data.token

  const mixed = await upload(path.join(OUT, 'import_mixed.xlsx'), token, 2)
  assert.equal(mixed.status, 200, JSON.stringify(mixed.data))
  assert.equal(mixed.data.data.success, 2)
  assert.equal(mixed.data.data.failed.length, 2)
  const messages = mixed.data.data.failed.map((row) => row.message)
  assert.ok(messages.some((msg) => msg.includes('out of range 0-100')), messages.join(' | '))
  assert.ok(messages.some((msg) => msg.includes('unknown student number')), messages.join(' | '))
  console.log('PASS import mixed workbook: 2 success / 2 row errors', JSON.stringify(mixed.data.data))

  const bad = await upload(path.join(OUT, 'import_bad_header.xlsx'), token, 2)
  assert.equal(bad.status, 400, JSON.stringify(bad.data))
  assert.ok(bad.data.msg.toLowerCase().includes('header'), bad.data.msg)
  console.log('PASS wrong header rejected: ' + bad.data.msg)

  const scores = await jsonRequest('/api/base-scores?termId=2&classId=1', { token })
  assert.equal(scores.status, 200)
  const liuYang = scores.data.data.find((row) => row.studentNo === '20240104' && row.categoryId === 1)
  assert.equal(Number(liuYang.score), 75)
  const zhangMin = scores.data.data.find((row) => row.studentNo === '20240103' && row.categoryId === 1)
  assert.equal(Number(zhangMin.score), 92)
  console.log('PASS rejected rows did not modify stored scores')
}

main().catch((error) => {
  console.error('EXCEL SMOKE TEST FAILED:', error.message)
  console.error(error.stack)
  process.exit(1)
})

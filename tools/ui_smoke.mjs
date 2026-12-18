// Headless-Chrome UI verification via the Chrome DevTools Protocol.
// Prerequisites:
//   - backend on :8080 with the final demo data
//   - `npm run dev` / Vite on :5173
//   - Chrome headless with --remote-debugging-port=9222
// Usage: node tools/ui_smoke.mjs
import fs from 'node:fs'
import path from 'node:path'

const FRONT = process.env.FRONT_BASE || 'http://127.0.0.1:5173'
const API = process.env.API_BASE || 'http://127.0.0.1:8080'
const CDP = process.env.CDP_BASE || 'http://127.0.0.1:9222'
const OUT = path.resolve('tools/out/ui')
fs.mkdirSync(OUT, { recursive: true })

async function loginApi(username) {
  const response = await fetch(`${API}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password: '123456' })
  })
  const json = await response.json()
  if (response.status !== 200) throw new Error(`login ${username}: ${json.msg}`)
  return json.data
}

class Cdp {
  constructor(ws) {
    this.ws = ws
    this.id = 0
    this.pending = new Map()
    this.exceptions = []
    this.consoleErrors = []
    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      if (message.id && this.pending.has(message.id)) {
        const { resolve, reject } = this.pending.get(message.id)
        this.pending.delete(message.id)
        if (message.error) reject(new Error(JSON.stringify(message.error)))
        else resolve(message.result)
        return
      }
      if (message.method === 'Runtime.exceptionThrown') {
        this.exceptions.push(message.params.exceptionDetails?.exception?.description || message.params.exceptionDetails?.text || 'exception')
      }
      if (message.method === 'Runtime.consoleAPICalled' && message.params.type === 'error') {
        this.consoleErrors.push(message.params.args?.map((a) => a.value ?? a.description ?? '').join(' '))
      }
    }
  }

  send(method, params = {}) {
    return new Promise((resolve, reject) => {
      const id = ++this.id
      this.pending.set(id, { resolve, reject })
      this.ws.send(JSON.stringify({ id, method, params }))
    })
  }

  async evaluate(expression) {
    const result = await this.send('Runtime.evaluate', {
      expression,
      awaitPromise: true,
      returnByValue: true
    })
    if (result.exceptionDetails) {
      throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text)
    }
    return result.result?.value
  }

  async waitFor(expression, timeoutMs = 20000) {
    const deadline = Date.now() + timeoutMs
    while (Date.now() < deadline) {
      try {
        if (await this.evaluate(expression)) return true
      } catch (error) {
        // page may still be navigating
      }
      await new Promise((resolve) => setTimeout(resolve, 350))
    }
    throw new Error(`Timed out waiting for: ${expression}`)
  }

  async screenshot(name) {
    const result = await this.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false })
    fs.writeFileSync(path.join(OUT, name), Buffer.from(result.data, 'base64'))
    console.log('screenshot', name)
  }
}

async function main() {
  const targets = await (await fetch(`${CDP}/json/list`)).json()
  const page = targets.find((target) => target.type === 'page' && target.url === 'about:blank')
    || targets.find((target) => target.type === 'page')
  if (!page) throw new Error('No Chrome page target found')
  const ws = new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((resolve, reject) => {
    ws.onopen = resolve
    ws.onerror = reject
  })
  const cdp = new Cdp(ws)
  await cdp.send('Page.enable')
  await cdp.send('Runtime.enable')
  await cdp.send('Emulation.setDeviceMetricsOverride', {
    width: 1440,
    height: 1000,
    deviceScaleFactor: 1,
    mobile: false
  })

  // Login page: clear a previous run's token first so the router does not redirect.
  await cdp.send('Page.navigate', { url: `${FRONT}/#/login` })
  await new Promise((resolve) => setTimeout(resolve, 1200))
  try {
    await cdp.evaluate('localStorage.clear()')
  } catch (error) {
    // about:blank or a still-loading document; reload below clears the session anyway
  }
  await cdp.send('Page.reload')
  await cdp.waitFor("document.querySelector('.login-card') !== null")
  await new Promise((resolve) => setTimeout(resolve, 600))
  await cdp.screenshot('01_login.png')
  const loginTitle = await cdp.evaluate('document.title')
  console.log('login page title:', loginTitle)

  const roles = {
    admin: await loginApi('admin'),
    advisor1: await loginApi('advisor1'),
    student1: await loginApi('student1')
  }

  async function go(role, route, ready, name, settle = 1200) {
    const auth = roles[role]
    await cdp.evaluate(`localStorage.setItem('evaluation_token', ${JSON.stringify(auth.token)}); localStorage.setItem('evaluation_user', ${JSON.stringify(JSON.stringify(auth.user))});`)
    const url = `${FRONT}/?ui=${Date.now()}#${route}`
    await cdp.send('Page.navigate', { url })
    await cdp.waitFor(ready)
    await new Promise((resolve) => setTimeout(resolve, settle))
    await cdp.screenshot(name)
  }

  await go('admin', '/dashboard', "document.querySelectorAll('.stat-card').length >= 4 && document.querySelectorAll('canvas').length >= 2", '02_admin_dashboard.png', 2000)
  await go('admin', '/ranking', "document.querySelectorAll('.el-table__row').length >= 1", '03_admin_ranking.png')
  await go('admin', '/base-scores', "document.querySelectorAll('.el-table__row').length >= 1", '04_admin_base_scores.png')
  await go('admin', '/rules/terms', "document.querySelectorAll('.el-table__row').length >= 1", '05_admin_terms.png')
  await go('advisor1', '/reviews', "document.querySelectorAll('.el-table__row').length >= 1", '06_advisor_review_queue.png', 1600)
  // Open the first detail drawer to verify the tier-1 decision block.
  try {
    await cdp.evaluate(`
      (() => {
        const rows = [...document.querySelectorAll('.el-table__row')];
        for (const row of rows) {
          const buttons = [...row.querySelectorAll('button')];
          const view = buttons.find((b) => b.textContent.includes('View'));
          if (view) { view.click(); return true; }
        }
        return false;
      })()
    `)
    await cdp.waitFor("document.querySelector('.el-drawer') !== null")
    await new Promise((resolve) => setTimeout(resolve, 900))
    await cdp.screenshot('07_advisor_review_drawer.png')
  } catch (error) {
    console.log('drawer screenshot skipped:', error.message)
  }
  await go('student1', '/student/result', "document.querySelector('.result-hero') !== null", '08_student_result.png')
  await go('student1', '/student/applications', "document.querySelectorAll('.el-table__row').length >= 1", '09_student_applications.png')

  if (cdp.exceptions.length) {
    console.log('UNCAUGHT PAGE EXCEPTIONS:')
    cdp.exceptions.forEach((item) => console.log(' -', item))
  } else {
    console.log('No uncaught page exceptions captured')
  }
  if (cdp.consoleErrors.length) {
    console.log('CONSOLE ERRORS:')
    cdp.consoleErrors.forEach((item) => console.log(' -', item))
  } else {
    console.log('No console errors captured')
  }
  ws.close()
  console.log('UI SMOKE COMPLETE')
  process.exit(0)
}

main().catch((error) => {
  console.error('UI SMOKE FAILED:', error.message)
  console.error(error.stack)
  process.exit(1)
})

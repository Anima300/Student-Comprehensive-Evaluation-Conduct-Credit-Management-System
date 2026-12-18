<template>
  <div class="login-page">
    <div class="login-card">
      <div class="login-brand">
        <div class="brand-mark">CE</div>
        <h1>Student Comprehensive Evaluation &amp; Conduct Credit Management</h1>
        <p>
          A two-tier review workflow, configurable scoring rules, deterministic ranking,
          itemised score breakdowns and Excel-ready class reports for every term.
        </p>
        <div class="brand-points">
          <div><span class="dot"></span> Class representative reviews first</div>
          <div><span class="dot"></span> Advisor confirms or overturns</div>
          <div><span class="dot"></span> Weighted totals with category caps</div>
          <div><span class="dot"></span> Published terms are frozen and audited</div>
        </div>
      </div>

      <div class="login-form">
        <h2>Sign in</h2>
        <p class="sub">Use one of the demo accounts below or your assigned account.</p>
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @keyup.enter="submit">
          <el-form-item label="Username" prop="username">
            <el-input v-model="form.username" size="large" placeholder="e.g. admin" autocomplete="username">
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item label="Password" prop="password">
            <el-input
              v-model="form.password"
              size="large"
              type="password"
              show-password
              placeholder="Demo password: 123456"
              autocomplete="current-password"
            >
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="large" class="full-width" :loading="loading" @click="submit">
              Sign in
            </el-button>
          </el-form-item>
        </el-form>

        <div class="demo-accounts">
          <div class="demo-title">Demo accounts (password: 123456)</div>
          <span
            v-for="account in demoAccounts"
            :key="account.username"
            class="demo-account"
            @click="fill(account.username)"
          >
            {{ account.label }} · {{ account.username }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: 'Username is required', trigger: 'blur' }],
  password: [{ required: true, message: 'Password is required', trigger: 'blur' }]
}

const demoAccounts = [
  { label: 'Administrator', username: 'admin' },
  { label: 'Advisor', username: 'advisor1' },
  { label: 'Class Rep', username: 'rep1' },
  { label: 'Student', username: 'student1' }
]

function fill(username) {
  form.username = username
  form.password = '123456'
}

async function submit() {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
  } catch (error) {
    return
  }
  loading.value = true
  try {
    await auth.login({ username: form.username.trim(), password: form.password })
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/dashboard'
    router.push(redirect)
  } catch (error) {
    // The axios interceptor displays the server message.
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.brand-points {
  margin-top: 26px;
  display: grid;
  gap: 12px;
  color: #d6e2fa;
  font-size: 13px;
}
.brand-points .dot {
  display: inline-block;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #8fb8ff;
  margin-right: 9px;
  vertical-align: middle;
}
</style>

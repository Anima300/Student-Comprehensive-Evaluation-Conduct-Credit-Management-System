<template>
  <el-container class="layout">
    <el-aside class="sidebar" width="232px">
      <div class="brand">
        <div class="brand-mark">CE</div>
        <div>
          <div class="brand-title">Comprehensive Evaluation</div>
          <div class="brand-sub">Conduct Credit System</div>
        </div>
      </div>
      <el-scrollbar class="menu-scroll">
        <el-menu
          :default-active="route.path"
          router
          class="side-menu"
          background-color="#16233f"
          text-color="#b8c6e4"
          active-text-color="#ffffff"
        >
          <el-menu-item index="/dashboard">
            <el-icon><DataBoard /></el-icon>
            <span>Dashboard</span>
          </el-menu-item>

          <template v-if="auth.isStudent">
            <el-menu-item index="/student/applications">
              <el-icon><Document /></el-icon>
              <span>My Applications</span>
            </el-menu-item>
            <el-menu-item index="/student/result">
              <el-icon><Medal /></el-icon>
              <span>My Result</span>
            </el-menu-item>
          </template>

          <el-menu-item v-if="auth.isStaff" index="/reviews">
            <el-icon><Finished /></el-icon>
            <span>Review Queue</span>
          </el-menu-item>

          <el-menu-item v-if="auth.isAdvisor || auth.isAdmin" index="/base-scores">
            <el-icon><Notebook /></el-icon>
            <span>Base Scores</span>
          </el-menu-item>
          <el-menu-item v-if="auth.isAdvisor || auth.isAdmin" index="/deductions">
            <el-icon><Warning /></el-icon>
            <span>Deductions</span>
          </el-menu-item>

          <el-menu-item index="/ranking">
            <el-icon><TrendCharts /></el-icon>
            <span>Ranking</span>
          </el-menu-item>

          <el-sub-menu v-if="auth.isAdmin" index="org">
            <template #title>
              <el-icon><School /></el-icon>
              <span>Organization</span>
            </template>
            <el-menu-item index="/org/majors">Majors</el-menu-item>
            <el-menu-item index="/org/classes">Classes</el-menu-item>
            <el-menu-item index="/org/users">Accounts</el-menu-item>
          </el-sub-menu>

          <el-sub-menu v-if="auth.isAdmin" index="rules">
            <template #title>
              <el-icon><Setting /></el-icon>
              <span>Evaluation Setup</span>
            </template>
            <el-menu-item index="/rules/terms">Terms</el-menu-item>
            <el-menu-item index="/rules/categories">Categories</el-menu-item>
            <el-menu-item index="/rules/awards">Award Items</el-menu-item>
          </el-sub-menu>

          <el-menu-item v-if="auth.isAdmin" index="/audit-logs">
            <el-icon><List /></el-icon>
            <span>Audit Logs</span>
          </el-menu-item>
        </el-menu>
      </el-scrollbar>
      <div class="sidebar-foot">
        <div class="foot-dot"></div>
        <span>Four-role data isolation</span>
      </div>
    </el-aside>

    <el-container class="main-shell">
      <el-header class="topbar">
        <div class="topbar-left">
          <span class="context-title">{{ route.meta.title || 'Dashboard' }}</span>
        </div>
        <div class="topbar-right">
          <el-tag effect="plain" round>{{ roleLabel(auth.user?.role) }}</el-tag>
          <span class="user-name">{{ auth.user?.realName || auth.user?.username }}</span>
          <el-button link type="primary" @click="handleLogout">
            <el-icon><SwitchButton /></el-icon>
            <span>Sign out</span>
          </el-button>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { roleLabel } from '@/utils/format'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

async function handleLogout() {
  try {
    await ElMessageBox.confirm('Sign out of the system?', 'Sign out', {
      type: 'warning',
      confirmButtonText: 'Sign out',
      cancelButtonText: 'Cancel'
    })
  } catch (error) {
    return
  }
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: var(--app-bg);
}
.sidebar {
  height: 100vh;
  position: sticky;
  top: 0;
  background: linear-gradient(180deg, #16233f 0%, #14203a 100%);
  display: flex;
  flex-direction: column;
  color: #dfe8fb;
}
.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 22px 18px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.brand-mark {
  width: 40px;
  height: 40px;
  border-radius: 11px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 14px;
  letter-spacing: 0.5px;
  color: #16233f;
  background: linear-gradient(135deg, #9cc0ff 0%, #ffffff 100%);
}
.brand-title {
  font-size: 14px;
  font-weight: 700;
  line-height: 1.3;
}
.brand-sub {
  font-size: 11px;
  color: #8fa3cb;
  margin-top: 2px;
}
.menu-scroll {
  flex: 1;
}
.side-menu {
  border-right: 0;
  padding: 10px 8px 16px;
}
.side-menu :deep(.el-menu-item),
.side-menu :deep(.el-sub-menu__title) {
  border-radius: 8px;
  margin: 3px 0;
  height: 42px;
  line-height: 42px;
  font-size: 13px;
}
.side-menu :deep(.el-menu-item:hover),
.side-menu :deep(.el-sub-menu__title:hover) {
  background-color: #1e2f52;
}
.side-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(47, 111, 237, 0.48), rgba(47, 111, 237, 0.14));
  font-weight: 650;
}
.side-menu :deep(.el-menu--inline .el-menu-item) {
  min-width: auto;
  padding-left: 48px !important;
  height: 36px;
  line-height: 36px;
  font-size: 12px;
  color: #a9bada;
}
.sidebar-foot {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 18px;
  font-size: 11px;
  color: #8396be;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}
.foot-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #63d29b;
  box-shadow: 0 0 0 3px rgba(99, 210, 155, 0.15);
}
.main-shell {
  min-width: 0;
}
.topbar {
  height: 62px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #fff;
  border-bottom: 1px solid var(--app-border);
  padding: 0 24px;
  position: sticky;
  top: 0;
  z-index: 10;
}
.context-title {
  font-weight: 650;
  font-size: 15px;
}
.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 13px;
}
.user-name {
  font-weight: 600;
  color: var(--app-text);
}
.main-content {
  padding: 0;
  min-height: calc(100vh - 62px);
  overflow: auto;
}
</style>

import { createRouter, createWebHashHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import MainLayout from '@/layout/MainLayout.vue'
import Login from '@/views/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { public: true, title: 'Sign in' }
  },
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: 'Dashboard' }
      },
      {
        path: 'student/applications',
        name: 'MyApplications',
        component: () => import('@/views/student/MyApplications.vue'),
        meta: { title: 'My Applications', roles: ['STUDENT'] }
      },
      {
        path: 'student/applications/:id',
        name: 'ApplicationDetail',
        component: () => import('@/views/student/ApplicationDetail.vue'),
        meta: { title: 'Application Detail' }
      },
      {
        path: 'student/result',
        name: 'MyResult',
        component: () => import('@/views/student/MyResult.vue'),
        meta: { title: 'My Result', roles: ['STUDENT'] }
      },
      {
        path: 'reviews',
        name: 'ReviewQueue',
        component: () => import('@/views/review/ReviewQueue.vue'),
        meta: { title: 'Review Queue', roles: ['REP', 'ADVISOR', 'ADMIN'] }
      },
      {
        path: 'base-scores',
        name: 'BaseScores',
        component: () => import('@/views/data/BaseScores.vue'),
        meta: { title: 'Base Scores', roles: ['ADVISOR', 'ADMIN'] }
      },
      {
        path: 'deductions',
        name: 'Deductions',
        component: () => import('@/views/data/Deductions.vue'),
        meta: { title: 'Deductions', roles: ['ADVISOR', 'ADMIN'] }
      },
      {
        path: 'ranking',
        name: 'Ranking',
        component: () => import('@/views/result/Ranking.vue'),
        meta: { title: 'Ranking' }
      },
      {
        path: 'org/majors',
        name: 'Majors',
        component: () => import('@/views/org/Majors.vue'),
        meta: { title: 'Majors', roles: ['ADMIN'] }
      },
      {
        path: 'org/classes',
        name: 'Classes',
        component: () => import('@/views/org/Classes.vue'),
        meta: { title: 'Classes', roles: ['ADMIN'] }
      },
      {
        path: 'org/users',
        name: 'Users',
        component: () => import('@/views/org/Users.vue'),
        meta: { title: 'Accounts', roles: ['ADMIN'] }
      },
      {
        path: 'rules/terms',
        name: 'Terms',
        component: () => import('@/views/rules/Terms.vue'),
        meta: { title: 'Evaluation Terms', roles: ['ADMIN'] }
      },
      {
        path: 'rules/categories',
        name: 'Categories',
        component: () => import('@/views/rules/Categories.vue'),
        meta: { title: 'Categories', roles: ['ADMIN'] }
      },
      {
        path: 'rules/awards',
        name: 'AwardItems',
        component: () => import('@/views/rules/AwardItems.vue'),
        meta: { title: 'Award Items', roles: ['ADMIN'] }
      },
      {
        path: 'audit-logs',
        name: 'AuditLogs',
        component: () => import('@/views/AuditLogs.vue'),
        meta: { title: 'Audit Logs', roles: ['ADMIN'] }
      }
    ]
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.public) {
    if (auth.token && to.path === '/login') {
      return '/dashboard'
    }
    return true
  }
  if (!auth.token) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (!auth.initialized) {
    try {
      await auth.fetchMe(true)
    } catch (error) {
      auth.logout()
      return { path: '/login', query: { redirect: to.fullPath } }
    }
  }
  if (to.meta.roles && !to.meta.roles.includes(auth.user?.role)) {
    ElMessage.warning('You do not have access to that page')
    return '/dashboard'
  }
  return true
})

router.afterEach((to) => {
  document.title = to.meta.title
    ? `${to.meta.title} · Comprehensive Evaluation`
    : 'Student Comprehensive Evaluation System'
})

export default router

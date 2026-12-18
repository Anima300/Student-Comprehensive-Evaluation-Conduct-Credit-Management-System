import { defineStore } from 'pinia'
import { getMe, login as loginApi } from '@/api/auth'
import { TOKEN_KEY, USER_KEY } from '@/utils/constants'

function readStoredUser() {
  try {
    return JSON.parse(localStorage.getItem(USER_KEY) || 'null')
  } catch (error) {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(TOKEN_KEY) || '',
    user: readStoredUser(),
    initialized: false
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    role: (state) => state.user?.role || '',
    isStudent: (state) => state.user?.role === 'STUDENT',
    isRep: (state) => state.user?.role === 'REP',
    isAdvisor: (state) => state.user?.role === 'ADVISOR',
    isAdmin: (state) => state.user?.role === 'ADMIN',
    isStaff: (state) => ['REP', 'ADVISOR', 'ADMIN'].includes(state.user?.role)
  },
  actions: {
    async login(payload) {
      const result = await loginApi(payload)
      this.token = result.token
      this.user = result.user
      this.initialized = true
      localStorage.setItem(TOKEN_KEY, result.token)
      localStorage.setItem(USER_KEY, JSON.stringify(result.user))
      return result
    },
    async fetchMe(force = false) {
      if (!this.token) {
        this.initialized = true
        return null
      }
      if (this.initialized && !force) {
        return this.user
      }
      try {
        const user = await getMe()
        this.user = user
        localStorage.setItem(USER_KEY, JSON.stringify(user))
        return user
      } finally {
        this.initialized = true
      }
    },
    logout() {
      this.token = ''
      this.user = null
      this.initialized = true
      localStorage.removeItem(TOKEN_KEY)
      localStorage.removeItem(USER_KEY)
    }
  }
})

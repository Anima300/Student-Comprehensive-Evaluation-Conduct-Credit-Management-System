import axios from 'axios'
import { ElMessage } from 'element-plus'
import { TOKEN_KEY } from '@/utils/constants'

const service = axios.create({
  baseURL: '/api',
  timeout: 30000
})

service.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) {
    config.headers = config.headers || {}
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

service.interceptors.response.use(
  (response) => {
    if (response.config.responseType === 'blob') {
      return response
    }
    const result = response.data
    if (result && result.code === 200) {
      return result.data
    }
    const message = result?.msg || 'Request failed'
    if (!response.config.silent) {
      ElMessage.error(message)
    }
    return Promise.reject(Object.assign(new Error(message), { code: result?.code, data: result?.data }))
  },
  async (error) => {
    const response = error.response
    let message = error.message || 'Network error'
    let code = response?.status
    let data
    if (response) {
      if (response.data instanceof Blob) {
        try {
          const text = await response.data.text()
          const json = JSON.parse(text)
          message = json.msg || message
          code = json.code || code
          data = json.data
        } catch (parseError) {
          // keep the generic message when the error body cannot be parsed
        }
      } else if (response.data && typeof response.data === 'object') {
        message = response.data.msg || message
        code = response.data.code || code
        data = response.data.data
      }
      if (response.status === 401) {
        localStorage.removeItem(TOKEN_KEY)
        localStorage.removeItem('evaluation_user')
        if (!window.location.hash.startsWith('#/login')) {
          window.location.hash = '#/login'
        }
      }
    }
    if (!error.config?.silent) {
      ElMessage.error(message)
    }
    return Promise.reject(Object.assign(new Error(message), { code, data }))
  }
)

export default service

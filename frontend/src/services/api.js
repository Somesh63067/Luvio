import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 20000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('luvio_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && !error.config?.url?.includes('/auth/login')) {
      localStorage.removeItem('luvio_token')
      localStorage.removeItem('luvio_user')
      if (window.location.pathname !== '/login' && window.location.pathname !== '/') {
        window.dispatchEvent(new CustomEvent('luvio:unauthorized'))
      }
    }
    return Promise.reject(error)
  }
)

export default api

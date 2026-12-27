import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('luvio_token') || null)
  const user = ref(null)
  const loading = ref(false)
  const initialized = ref(false)
  const serverHealth = ref(null)

  try {
    const cached = localStorage.getItem('luvio_user')
    if (cached) user.value = JSON.parse(cached)
  } catch {
    user.value = null
  }

  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')

  function setSession(newToken, newUser) {
    token.value = newToken
    user.value = newUser
    localStorage.setItem('luvio_token', newToken)
    localStorage.setItem('luvio_user', JSON.stringify(newUser))
  }

  function setUser(updatedUser) {
    user.value = updatedUser
    if (updatedUser) {
      localStorage.setItem('luvio_user', JSON.stringify(updatedUser))
    }
  }

  function clearSession() {
    token.value = null
    user.value = null
    localStorage.removeItem('luvio_token')
    localStorage.removeItem('luvio_user')
  }

  async function fetchHealth() {
    try {
      const { data } = await api.get('/health')
      serverHealth.value = data
      return data
    } catch {
      serverHealth.value = null
      return null
    }
  }

  async function fetchMe() {
    if (!token.value) {
      initialized.value = true
      return null
    }
    try {
      const { data } = await api.get('/auth/me')
      setUser(data.user)
      return data.user
    } catch {
      clearSession()
      return null
    } finally {
      initialized.value = true
    }
  }

  async function login(email, password) {
    loading.value = true
    try {
      const { data } = await api.post('/auth/login', { email, password })
      setSession(data.token, data.user)
      return data
    } finally {
      loading.value = false
    }
  }

  async function register(payload) {
    loading.value = true
    try {
      const { data } = await api.post('/auth/register', payload)
      setSession(data.token, data.user)
      return data
    } finally {
      loading.value = false
    }
  }

  async function logout() {
    try {
      if (token.value) {
        await api.post('/auth/logout')
      }
    } catch {
      // Ignore network errors on logout
    } finally {
      clearSession()
    }
  }

  return {
    token,
    user,
    loading,
    initialized,
    serverHealth,
    isAuthenticated,
    isAdmin,
    setSession,
    setUser,
    clearSession,
    fetchHealth,
    fetchMe,
    login,
    register,
    logout,
  }
})

import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api'
import { useAuthStore } from './auth'
import { useToastStore } from './toast'

export const useRealtimeStore = defineStore('realtime', () => {
  const unreadNotifications = ref(0)
  const unreadMessages = ref(0)
  const incomingCall = ref(null)
  const activeCall = ref(null)
  const connected = ref(false)
  let source = null
  const listeners = new Map()

  function on(eventName, handler) {
    if (!listeners.has(eventName)) listeners.set(eventName, new Set())
    listeners.get(eventName).add(handler)
    return () => listeners.get(eventName)?.delete(handler)
  }

  function emit(eventName, payload) {
    const set = listeners.get(eventName)
    if (!set) return
    for (const fn of set) {
      try {
        fn(payload)
      } catch {
        // Keep stream healthy
      }
    }
  }

  async function refreshCounts() {
    const auth = useAuthStore()
    if (!auth.isAuthenticated) return
    try {
      const [notifRes, convRes] = await Promise.all([
        api.get('/notifications'),
        api.get('/conversations'),
      ])
      unreadNotifications.value = notifRes.data.unread_count || 0
      unreadMessages.value = (convRes.data.conversations || []).reduce(
        (sum, c) => sum + (c.unread_count || 0),
        0
      )
    } catch {
      // Ignore background count errors
    }
  }

  function connect() {
    const auth = useAuthStore()
    if (!auth.token || source) return

    const base = import.meta.env.VITE_API_BASE_URL || '/api'
    const url = `${base}/stream?token=${encodeURIComponent(auth.token)}`
    source = new EventSource(url)

    source.addEventListener('connected', () => {
      connected.value = true
    })

    source.addEventListener('notification', (e) => {
      try {
        const data = JSON.parse(e.data)
        unreadNotifications.value += 1
        emit('notification', data)
        const toast = useToastStore()
        if (data.type === 'match') {
          toast.match(data.body || "It's a mutual match!")
        } else if (data.type === 'like') {
          toast.info(data.title || 'Someone liked your profile')
        }
      } catch { /* ignore */ }
    })

    for (const ev of ['message', 'message_deleted', 'typing', 'read_receipt', 'match', 'call_signal', 'call_status']) {
      source.addEventListener(ev, (e) => {
        try {
          const data = JSON.parse(e.data)
          emit(ev, data)
          if (ev === 'message' && data.sender_id !== auth.user?.id) {
            refreshCounts()
          }
        } catch { /* ignore */ }
      })
    }

    source.addEventListener('call_incoming', (e) => {
      try {
        const data = JSON.parse(e.data)
        incomingCall.value = data
        emit('call_incoming', data)
      } catch { /* ignore */ }
    })

    source.onerror = () => {
      connected.value = false
    }
  }

  function disconnect() {
    if (source) {
      source.close()
      source = null
    }
    connected.value = false
    unreadNotifications.value = 0
    unreadMessages.value = 0
    incomingCall.value = null
  }

  return {
    unreadNotifications,
    unreadMessages,
    incomingCall,
    activeCall,
    connected,
    on,
    connect,
    disconnect,
    refreshCounts,
  }
})

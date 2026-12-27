<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 760px">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h3 class="fw-bold mb-1">Notifications</h3>
          <p class="text-muted small mb-0">{{ unreadCount }} unread</p>
        </div>
        <button class="btn btn-sm btn-luvio-outline" :disabled="unreadCount === 0" @click="markAll">
          Mark all as read
        </button>
      </div>

      <div v-if="loading" class="d-flex flex-column gap-2">
        <div v-for="n in 4" :key="n" class="skeleton" style="height: 70px"></div>
      </div>

      <div v-else-if="items.length === 0" class="luvio-card p-5 text-center text-muted">
        <i class="bi bi-bell display-4 text-gradient d-block mb-2"></i>
        No notifications yet.
      </div>

      <div v-else class="d-flex flex-column gap-2">
        <div
          v-for="n in items"
          :key="n.id"
          class="luvio-card p-3 d-flex align-items-start gap-3"
          :class="{ 'bg-luvio-soft': !n.is_read }"
          style="cursor: pointer"
          @click="openNotif(n)"
        >
          <div class="rounded-circle bg-white shadow-sm d-flex align-items-center justify-content-center flex-shrink-0" style="width: 42px; height: 42px">
            <i :class="iconFor(n.type)" class="fs-5"></i>
          </div>
          <div class="flex-grow-1 min-w-0">
            <div class="d-flex justify-content-between align-items-center gap-2">
              <span class="fw-semibold small">{{ n.title }}</span>
              <span class="text-muted" style="font-size: 0.72rem">{{ formatRelativeTime(n.created_at) }}</span>
            </div>
            <div class="small text-muted">{{ n.body }}</div>
          </div>
          <span v-if="!n.is_read" class="rounded-circle mt-2" style="width: 9px; height: 9px; background: var(--luvio-pink); flex-shrink: 0"></span>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useRealtimeStore } from '@/stores/realtime'
import { formatRelativeTime } from '@/utils/format'

const realtime = useRealtimeStore()
const router = useRouter()

const loading = ref(true)
const items = ref([])
const unreadCount = ref(0)

function iconFor(type) {
  if (type === 'match') return 'bi bi-heart-fill text-danger'
  if (type === 'like') return 'bi bi-suit-heart text-primary'
  if (type === 'message') return 'bi bi-chat-dots-fill text-primary'
  if (type === 'incoming_call') return 'bi bi-telephone-fill text-success'
  if (type === 'verification_update') return 'bi bi-patch-check-fill text-info'
  return 'bi bi-shield-exclamation text-warning'
}

async function load() {
  loading.value = true
  try {
    const { data } = await api.get('/notifications')
    items.value = data.notifications || []
    unreadCount.value = data.unread_count || 0
    realtime.unreadNotifications = unreadCount.value
  } finally {
    loading.value = false
  }
}

async function openNotif(n) {
  if (!n.is_read) {
    await api.put(`/notifications/${n.id}/read`)
    n.is_read = true
    unreadCount.value = Math.max(0, unreadCount.value - 1)
    realtime.unreadNotifications = unreadCount.value
  }
  if (n.data?.conversation_id) {
    router.push({ path: '/app/chat', query: { c: n.data.conversation_id } })
  } else if (n.type === 'like') {
    router.push('/app/matches')
  }
}

async function markAll() {
  await api.put('/notifications/read-all')
  items.value.forEach((n) => (n.is_read = true))
  unreadCount.value = 0
  realtime.unreadNotifications = 0
}

onMounted(load)
</script>

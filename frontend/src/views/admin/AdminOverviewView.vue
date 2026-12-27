<template>
  <AdminLayout>
    <h3 class="fw-bold mb-1">Platform Overview</h3>
    <p class="text-muted small mb-4">Real-time metrics pulled directly from the database.</p>

    <div v-if="loading" class="row g-3">
      <div v-for="n in 8" :key="n" class="col-6 col-xl-3"><div class="skeleton" style="height: 110px"></div></div>
    </div>

    <div v-else class="row g-3 mb-4">
      <div v-for="kpi in kpis" :key="kpi.label" class="col-6 col-xl-3">
        <div class="luvio-card p-4 h-100">
          <div class="d-flex justify-content-between align-items-start mb-2">
            <span class="small text-muted fw-medium">{{ kpi.label }}</span>
            <i :class="kpi.icon" class="fs-5" :style="{ color: kpi.color }"></i>
          </div>
          <div class="display-6 fw-bold">{{ kpi.value }}</div>
        </div>
      </div>
    </div>

    <div class="row g-3">
      <div class="col-md-4">
        <router-link to="/admin/reports" class="luvio-card p-4 d-block text-dark">
          <h6 class="fw-bold mb-1"><i class="bi bi-flag text-danger me-2"></i>Review Reports</h6>
          <p class="small text-muted mb-0">Handle flagged profiles, messages, and photos.</p>
        </router-link>
      </div>
      <div class="col-md-4">
        <router-link to="/admin/verifications" class="luvio-card p-4 d-block text-dark">
          <h6 class="fw-bold mb-1"><i class="bi bi-patch-check text-primary me-2"></i>Pending Verifications</h6>
          <p class="small text-muted mb-0">Approve or decline member verification requests.</p>
        </router-link>
      </div>
      <div class="col-md-4">
        <router-link to="/admin/users" class="luvio-card p-4 d-block text-dark">
          <h6 class="fw-bold mb-1"><i class="bi bi-people text-success me-2"></i>Manage Users</h6>
          <p class="small text-muted mb-0">Search members, suspend/ban accounts, or update test plans.</p>
        </router-link>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import AdminLayout from '@/layouts/AdminLayout.vue'
import api from '@/services/api'

const loading = ref(true)
const stats = ref({})

const kpis = computed(() => [
  { label: 'Total Users', value: stats.value.total_users ?? 0, icon: 'bi bi-people-fill', color: '#8057E5' },
  { label: 'Active Users (24h)', value: stats.value.active_users ?? 0, icon: 'bi bi-broadcast', color: '#22c55e' },
  { label: 'New (7 days)', value: stats.value.new_registrations ?? 0, icon: 'bi bi-person-plus-fill', color: '#FF4D8D' },
  { label: 'Total Matches', value: stats.value.total_matches ?? 0, icon: 'bi bi-heart-fill', color: '#FF4D8D' },
  { label: 'Total Messages', value: stats.value.total_messages ?? 0, icon: 'bi bi-chat-dots-fill', color: '#3b82f6' },
  { label: 'Pending Reports', value: stats.value.reported_profiles ?? 0, icon: 'bi bi-flag-fill', color: '#ef4444' },
  { label: 'Pending Verifications', value: stats.value.pending_verifications ?? 0, icon: 'bi bi-patch-check-fill', color: '#0ea5e9' },
  { label: 'Paid / Test Plans', value: stats.value.premium_subscriptions ?? 0, icon: 'bi bi-gem', color: '#a855f7' },
])

onMounted(async () => {
  try {
    const { data } = await api.get('/admin/analytics')
    stats.value = data.analytics || {}
  } finally {
    loading.value = false
  }
})
</script>

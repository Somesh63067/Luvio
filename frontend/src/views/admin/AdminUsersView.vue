<template>
  <AdminLayout>
    <div class="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
      <h3 class="fw-bold mb-0">Manage Users</h3>
      <form class="d-flex gap-2" @submit.prevent="load">
        <input v-model="search" class="form-control form-control-sm luvio-input" placeholder="Search name, email, city..." />
        <select v-model="statusFilter" class="form-select form-select-sm luvio-input" style="width: 140px">
          <option value="">All status</option>
          <option value="active">Active</option>
          <option value="suspended">Suspended</option>
          <option value="banned">Banned</option>
        </select>
        <button class="btn btn-sm btn-luvio" type="submit">Filter</button>
      </form>
    </div>

    <div class="luvio-card overflow-hidden">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0 small">
          <thead class="bg-light">
            <tr>
              <th class="ps-3">User</th>
              <th>City</th>
              <th>Role</th>
              <th>Plan</th>
              <th>Status</th>
              <th class="text-end pe-3">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="u in users" :key="u.id">
              <td class="ps-3">
                <div class="fw-semibold">{{ u.full_name }}</div>
                <div class="text-muted" style="font-size: 0.75rem">{{ u.email }}</div>
              </td>
              <td>{{ u.city || '—' }}</td>
              <td><span class="badge bg-light text-dark border">{{ u.role }}</span></td>
              <td>
                <select class="form-select form-select-sm" style="width: 110px" :value="u.plan" @change="setPlan(u.id, $event.target.value)">
                  <option value="free">free</option>
                  <option value="plus">plus</option>
                  <option value="premium">premium</option>
                </select>
              </td>
              <td>
                <span class="badge rounded-pill" :class="statusBadge(u.account_status)">{{ u.account_status }}</span>
              </td>
              <td class="text-end pe-3">
                <div class="btn-group btn-group-sm" v-if="u.id !== auth.user?.id">
                  <button v-if="u.account_status !== 'active'" class="btn btn-outline-success" @click="setStatus(u, 'active')">Activate</button>
                  <button v-if="u.account_status !== 'suspended'" class="btn btn-outline-warning" @click="setStatus(u, 'suspended')">Suspend</button>
                  <button v-if="u.account_status !== 'banned'" class="btn btn-outline-danger" @click="setStatus(u, 'banned')">Ban</button>
                </div>
                <span v-else class="text-muted">You</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AdminLayout from '@/layouts/AdminLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()
const users = ref([])
const search = ref('')
const statusFilter = ref('')

function statusBadge(s) {
  if (s === 'active') return 'bg-success'
  if (s === 'suspended') return 'bg-warning text-dark'
  if (s === 'banned') return 'bg-danger'
  return 'bg-secondary'
}

async function load() {
  const params = {}
  if (search.value.trim()) params.search = search.value.trim()
  if (statusFilter.value) params.status = statusFilter.value
  const { data } = await api.get('/admin/users', { params })
  users.value = data.users || []
}

async function setStatus(user, account_status) {
  const reason = account_status === 'active' ? '' : (prompt(`Reason for setting ${user.full_name} to ${account_status}:`) || 'Moderation action')
  try {
    const { data } = await api.put(`/admin/users/${user.id}/status`, { account_status, reason })
    user.account_status = data.user.account_status
    toast.success(`Updated ${user.full_name} to ${account_status}.`)
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function setPlan(userId, plan) {
  try {
    await api.post('/admin/subscriptions', { user_id: userId, plan })
    toast.success(`Assigned ${plan} (test mode).`)
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(load)
</script>

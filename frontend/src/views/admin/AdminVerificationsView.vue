<template>
  <AdminLayout>
    <h3 class="fw-bold mb-4">Verification Requests</h3>
    <div v-if="items.length === 0" class="luvio-card p-5 text-center text-muted">No verification requests yet.</div>
    <div v-else class="d-flex flex-column gap-3">
      <div v-for="vr in items" :key="vr.id" class="luvio-card p-4 d-flex flex-wrap justify-content-between align-items-center gap-3">
        <div>
          <div class="fw-bold">{{ vr.user_name }} <span class="text-muted small fw-normal">({{ vr.user_email }})</span></div>
          <div class="small text-muted">{{ vr.note || 'No note provided.' }}</div>
          <span class="badge bg-light text-dark border mt-1">{{ vr.status }}</span>
        </div>
        <div v-if="vr.status === 'pending'" class="d-flex gap-2">
          <button class="btn btn-sm btn-success" @click="review(vr, 'approved')">Approve</button>
          <button class="btn btn-sm btn-danger" @click="review(vr, 'rejected')">Reject</button>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AdminLayout from '@/layouts/AdminLayout.vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()
const items = ref([])

async function load() {
  const { data } = await api.get('/admin/verifications')
  items.value = data.verifications || []
}

async function review(vr, status) {
  await api.put(`/admin/verifications/${vr.id}`, { status })
  vr.status = status
  toast.success(`Verification ${status}.`)
}

onMounted(load)
</script>

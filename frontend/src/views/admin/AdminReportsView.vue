<template>
  <AdminLayout>
    <h3 class="fw-bold mb-4">Safety Reports</h3>
    <div v-if="reports.length === 0" class="luvio-card p-5 text-center text-muted">No reports in queue.</div>
    <div v-else class="d-flex flex-column gap-3">
      <div v-for="r in reports" :key="r.id" class="luvio-card p-4">
        <div class="d-flex flex-wrap justify-content-between align-items-start gap-2 mb-2">
          <div>
            <span class="badge bg-danger me-2 text-uppercase">{{ r.target_type }}</span>
            <span class="fw-bold">{{ r.reason }}</span>
          </div>
          <span class="badge rounded-pill bg-light text-dark border">{{ r.status }}</span>
        </div>
        <div class="small text-muted mb-2">
          Reported by <strong>{{ r.reporter_name }}</strong> against <strong>{{ r.reported_user_name }}</strong>
        </div>
        <p v-if="r.details" class="small mb-2">{{ r.details }}</p>
        <div v-if="r.reported_message_content" class="small bg-light p-2 rounded-3 mb-2">
          Message: “{{ r.reported_message_content }}”
        </div>
        <div v-if="r.status === 'pending' || r.status === 'reviewing'" class="d-flex gap-2 mt-2">
          <button class="btn btn-sm btn-success" @click="update(r, 'resolved')">Mark Resolved</button>
          <button class="btn btn-sm btn-outline-secondary" @click="update(r, 'dismissed')">Dismiss</button>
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
const reports = ref([])

async function load() {
  const { data } = await api.get('/admin/reports')
  reports.value = data.reports || []
}

async function update(report, status) {
  const note = prompt('Optional resolution note:') || ''
  await api.put(`/admin/reports/${report.id}`, { status, resolution_note: note })
  report.status = status
  toast.success(`Report marked ${status}.`)
}

onMounted(load)
</script>

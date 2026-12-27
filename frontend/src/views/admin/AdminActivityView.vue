<template>
  <AdminLayout>
    <h3 class="fw-bold mb-4">Platform Activity Log</h3>
    <div class="luvio-card overflow-hidden">
      <div class="table-responsive">
        <table class="table align-middle mb-0 small">
          <thead class="bg-light">
            <tr>
              <th class="ps-3">Time</th>
              <th>Actor</th>
              <th>Action</th>
              <th>Resource</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in rows" :key="row.id">
              <td class="ps-3 text-muted">{{ formatRelativeTime(row.created_at) }}</td>
              <td class="fw-semibold">{{ row.user_name }}</td>
              <td><code>{{ row.action }}</code></td>
              <td>{{ row.resource_type }}</td>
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
import { formatRelativeTime } from '@/utils/format'

const rows = ref([])
onMounted(async () => {
  const { data } = await api.get('/admin/activity')
  rows.value = data.activity || []
})
</script>

<template>
  <AdminLayout>
    <h3 class="fw-bold mb-1">Subscriptions</h3>
    <p class="text-muted small mb-4">All local overrides are recorded strictly with <code>payment_mode = test</code>.</p>
    <div class="luvio-card overflow-hidden">
      <div class="table-responsive">
        <table class="table align-middle mb-0 small">
          <thead class="bg-light">
            <tr>
              <th class="ps-3">User</th>
              <th>Plan</th>
              <th>Status</th>
              <th>Mode</th>
              <th>Provider</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in subs" :key="s.id">
              <td class="ps-3"><div class="fw-semibold">{{ s.user_name }}</div><div class="text-muted">{{ s.user_email }}</div></td>
              <td class="text-uppercase fw-semibold">{{ s.plan }}</td>
              <td>{{ s.status }}</td>
              <td><span class="badge bg-warning text-dark">{{ s.payment_mode }}</span></td>
              <td>{{ s.provider }}</td>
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

const subs = ref([])
onMounted(async () => {
  const { data } = await api.get('/admin/subscriptions')
  subs.value = data.subscriptions || []
})
</script>

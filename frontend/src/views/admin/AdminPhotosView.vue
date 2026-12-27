<template>
  <AdminLayout>
    <h3 class="fw-bold mb-4">Photo Moderation</h3>
    <div v-if="photos.length === 0" class="luvio-card p-5 text-center text-muted">No uploaded photos yet.</div>
    <div v-else class="row g-3">
      <div v-for="ph in photos" :key="ph.id" class="col-sm-6 col-md-4 col-lg-3">
        <div class="luvio-card overflow-hidden h-100">
          <img :src="ph.photo_url" class="w-100 object-fit-cover" style="height: 200px" />
          <div class="p-3 small">
            <div class="fw-bold mb-1">{{ ph.owner_name }}</div>
            <div class="mb-2">
              <span class="badge" :class="ph.moderation_status === 'approved' ? 'bg-success' : ph.moderation_status === 'rejected' ? 'bg-danger' : 'bg-warning text-dark'">
                {{ ph.moderation_status }}
              </span>
            </div>
            <div class="d-flex gap-2">
              <button class="btn btn-sm btn-outline-success flex-grow-1" @click="moderate(ph, 'approved')">Approve</button>
              <button class="btn btn-sm btn-outline-danger flex-grow-1" @click="moderate(ph, 'rejected')">Reject</button>
            </div>
          </div>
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
const photos = ref([])

async function load() {
  const { data } = await api.get('/admin/photos')
  photos.value = data.photos || []
}

async function moderate(ph, moderation_status) {
  await api.put(`/admin/photos/${ph.id}/moderate`, { moderation_status })
  ph.moderation_status = moderation_status
  toast.success(`Photo ${moderation_status}.`)
}

onMounted(load)
</script>

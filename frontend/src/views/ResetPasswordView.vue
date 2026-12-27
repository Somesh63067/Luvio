<template>
  <PublicLayout>
    <div class="container py-5">
      <div class="row justify-content-center">
        <div class="col-md-6 col-lg-5">
          <div class="luvio-card-elevated p-4 p-md-5">
            <h3 class="fw-bold mb-2">Reset Password</h3>
            <p class="text-muted small mb-4">Enter your reset token and choose a new strong password.</p>
            <div v-if="error" class="alert alert-danger small rounded-3">{{ error }}</div>
            <div v-if="done" class="alert alert-success small rounded-3">
              Password updated. <router-link to="/login" class="fw-semibold">Log in now</router-link>.
            </div>
            <form v-if="!done" @submit.prevent="submit">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Reset Token</label>
                <input v-model="token" class="form-control luvio-input" required />
              </div>
              <div class="mb-3">
                <label class="form-label small fw-semibold">New Password</label>
                <input v-model="password" type="password" class="form-control luvio-input" required minlength="8" />
              </div>
              <button type="submit" class="btn btn-luvio w-100 py-2" :disabled="loading">Update Password</button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import PublicLayout from '@/layouts/PublicLayout.vue'
import api from '@/services/api'
import { apiError } from '@/utils/format'

const route = useRoute()
const token = ref(String(route.query.token || ''))
const password = ref('')
const error = ref('')
const done = ref(false)
const loading = ref(false)

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await api.post('/auth/reset-password', { token: token.value, password: password.value })
    done.value = true
  } catch (err) {
    error.value = apiError(err)
  } finally {
    loading.value = false
  }
}
</script>

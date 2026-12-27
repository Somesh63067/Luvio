<template>
  <PublicLayout>
    <div class="container py-5">
      <div class="row justify-content-center">
        <div class="col-md-6 col-lg-5">
          <div class="luvio-card-elevated p-4 p-md-5">
            <h3 class="fw-bold mb-2">Forgot Password</h3>
            <p class="text-muted small mb-4">Enter your email address to request a password reset link.</p>

            <div v-if="notice" class="alert alert-info small rounded-3">{{ notice }}</div>
            <div v-if="error" class="alert alert-danger small rounded-3">{{ error }}</div>

            <form @submit.prevent="submit">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email address</label>
                <input v-model="email" type="email" class="form-control luvio-input" required placeholder="you@example.com" />
              </div>
              <button type="submit" class="btn btn-luvio w-100 py-2" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm"></span>
                Request Reset Link
              </button>
            </form>

            <div class="text-center mt-4 small">
              <router-link to="/login">Back to login</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { ref } from 'vue'
import PublicLayout from '@/layouts/PublicLayout.vue'
import api from '@/services/api'
import { apiError } from '@/utils/format'

const email = ref('')
const notice = ref('')
const error = ref('')
const loading = ref(false)

async function submit() {
  notice.value = ''
  error.value = ''
  loading.value = true
  try {
    const { data } = await api.post('/auth/forgot-password', { email: email.value })
    notice.value = data.message
  } catch (err) {
    error.value = apiError(err)
  } finally {
    loading.value = false
  }
}
</script>

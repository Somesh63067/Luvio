<template>
  <PublicLayout>
    <div class="container py-5">
      <div class="row justify-content-center">
        <div class="col-md-7 col-lg-5">
          <div class="luvio-card-elevated p-4 p-md-5 fade-in-up">
            <div class="text-center mb-4">
              <LuvioLogo :size="44" :text-size="26" class="mb-2" />
              <h3 class="fw-bold mt-2 mb-1">Welcome Back</h3>
              <p class="text-muted small mb-0">Log in to continue your conversations on Luvio.</p>
            </div>

            <div v-if="error" class="alert alert-danger small rounded-3 py-2">{{ error }}</div>

            <form @submit.prevent="handleLogin">
              <div class="mb-3">
                <label class="form-label small fw-semibold">Email address</label>
                <input
                  v-model="email"
                  type="email"
                  class="form-control luvio-input"
                  placeholder="you@example.com"
                  required
                  autocomplete="email"
                />
              </div>
              <div class="mb-2">
                <div class="d-flex justify-content-between align-items-center mb-1">
                  <label class="form-label small fw-semibold mb-0">Password</label>
                  <router-link to="/forgot-password" class="small">Forgot password?</router-link>
                </div>
                <input
                  v-model="password"
                  type="password"
                  class="form-control luvio-input"
                  placeholder="Enter your password"
                  required
                  autocomplete="current-password"
                />
              </div>

              <button type="submit" class="btn btn-luvio w-100 py-3 mt-3" :disabled="auth.loading">
                <span v-if="auth.loading" class="spinner-border spinner-border-sm"></span>
                Sign In
              </button>
            </form>

            <div v-if="oauthEnabled" class="mt-3">
              <button class="btn btn-luvio-outline w-100 py-2" @click="handleGoogle">
                <i class="bi bi-google text-danger"></i> Continue with Google
              </button>
            </div>
            <div v-else class="text-center small text-muted mt-3">
              Google OAuth is not configured on this environment.
            </div>

            <hr class="my-4 opacity-10" />
            <div class="text-center small text-muted">
              New to Luvio?
              <router-link to="/register" class="fw-semibold">Create an account</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import LuvioLogo from '@/components/LuvioLogo.vue'
import PublicLayout from '@/layouts/PublicLayout.vue'
import { supabase } from '@/services/supabase'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()
const router = useRouter()
const route = useRoute()

const email = ref('')
const password = ref('')
const error = ref('')

const oauthEnabled = computed(() =>
  Boolean(auth.serverHealth?.features?.google_oauth && supabase)
)

async function handleLogin() {
  error.value = ''
  try {
    const data = await auth.login(email.value, password.value)
    toast.success(`Welcome back, ${data.user.full_name}!`)
    const redirect = route.query.redirect
    if (redirect && typeof redirect === 'string') {
      router.push(redirect)
    } else if (!data.user.onboarding_completed && data.user.role !== 'admin') {
      router.push('/onboarding')
    } else if (data.user.role === 'admin') {
      router.push('/admin')
    } else {
      router.push('/app/discover')
    }
  } catch (err) {
    error.value = apiError(err, 'Invalid email or password.')
  }
}

async function handleGoogle() {
  if (!supabase) return
  await supabase.auth.signInWithOAuth({ provider: 'google' })
}
</script>

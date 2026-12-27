<template>
  <PublicLayout>
    <div class="container py-5">
      <div class="row justify-content-center">
        <div class="col-md-8 col-lg-6">
          <div class="luvio-card-elevated p-4 p-md-5 fade-in-up">
            <div class="text-center mb-4">
              <LuvioLogo :size="44" :text-size="26" class="mb-2" />
              <h3 class="fw-bold mt-2 mb-1">Join Luvio</h3>
              <p class="text-muted small mb-0">Adults 18+ only. Meet genuine friends and compatible matches.</p>
            </div>

            <div v-if="error" class="alert alert-danger small rounded-3 py-2">{{ error }}</div>

            <form @submit.prevent="handleRegister">
              <div class="row g-3">
                <div class="col-12">
                  <label class="form-label small fw-semibold">Full Name</label>
                  <input v-model="form.full_name" type="text" class="form-control luvio-input" placeholder="Your full name" required minlength="2" />
                </div>
                <div class="col-12">
                  <label class="form-label small fw-semibold">Email Address</label>
                  <input v-model="form.email" type="email" class="form-control luvio-input" placeholder="you@example.com" required />
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-semibold">Password</label>
                  <input v-model="form.password" type="password" class="form-control luvio-input" placeholder="8+ chars, letter & number" required minlength="8" />
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-semibold">Date of Birth (18+)</label>
                  <input v-model="form.date_of_birth" type="date" class="form-control luvio-input" :max="maxAdultDob" required />
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-semibold">Gender</label>
                  <select v-model="form.gender" class="form-select luvio-input" required>
                    <option value="" disabled>Select gender</option>
                    <option value="woman">Woman</option>
                    <option value="man">Man</option>
                    <option value="non_binary">Non-binary</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label small fw-semibold">Looking For</label>
                  <select v-model="form.connection_preference" class="form-select luvio-input" required>
                    <option value="friendship">Friendship</option>
                    <option value="serious_relationship">Serious Relationship</option>
                    <option value="casual_dating">Casual Dating</option>
                    <option value="long_term_relationship">Long-term Relationship</option>
                  </select>
                </div>
                <div class="col-12">
                  <div class="form-check small text-muted">
                    <input id="agree" v-model="agreed" class="form-check-input" type="checkbox" required />
                    <label class="form-check-label" for="agree">
                      I confirm I am at least 18 years old and agree to Luvio's
                      <router-link to="/legal/terms">Terms</router-link>,
                      <router-link to="/legal/privacy">Privacy Policy</router-link>, and
                      <router-link to="/legal/guidelines">Community Guidelines</router-link>.
                    </label>
                  </div>
                </div>
              </div>

              <button type="submit" class="btn btn-luvio w-100 py-3 mt-4" :disabled="auth.loading">
                <span v-if="auth.loading" class="spinner-border spinner-border-sm"></span>
                Create Account
              </button>
            </form>

            <hr class="my-4 opacity-10" />
            <div class="text-center small text-muted">
              Already have an account?
              <router-link to="/login" class="fw-semibold">Sign in</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import LuvioLogo from '@/components/LuvioLogo.vue'
import PublicLayout from '@/layouts/PublicLayout.vue'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()
const router = useRouter()

const form = reactive({
  full_name: '',
  email: '',
  password: '',
  date_of_birth: '',
  gender: '',
  connection_preference: 'friendship',
})
const agreed = ref(false)
const error = ref('')

const maxAdultDob = computed(() => {
  const d = new Date()
  d.setFullYear(d.getFullYear() - 18)
  return d.toISOString().split('T')[0]
})

async function handleRegister() {
  error.value = ''
  if (!agreed.value) {
    error.value = 'Please confirm you are 18+ and accept our terms.'
    return
  }
  try {
    const res = await auth.register({ ...form })
    toast.success(res.message || 'Account created!')
    router.push('/onboarding')
  } catch (err) {
    error.value = apiError(err, 'Could not create your account.')
  }
}
</script>

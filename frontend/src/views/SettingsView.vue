<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 820px">
      <h3 class="fw-bold mb-1">Safety &amp; Settings</h3>
      <p class="text-muted small mb-4">Manage discovery preferences, privacy controls, blocked accounts, and your account.</p>

      <!-- Privacy & Preferences -->
      <div class="luvio-card p-4 mb-4">
        <h5 class="fw-bold mb-3">Discovery &amp; Privacy Controls</h5>
        <form @submit.prevent="savePrefs" class="row g-3">
          <div class="col-6 col-md-3">
            <label class="form-label small fw-semibold">Min Age</label>
            <input v-model.number="prefs.min_age" type="number" min="18" max="99" class="form-control luvio-input" />
          </div>
          <div class="col-6 col-md-3">
            <label class="form-label small fw-semibold">Max Age</label>
            <input v-model.number="prefs.max_age" type="number" min="18" max="100" class="form-control luvio-input" />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Who can message me</label>
            <select v-model="prefs.who_can_message" class="form-select luvio-input">
              <option value="matches_only">All active mutual matches</option>
              <option value="verified_matches">Verified mutual matches only</option>
            </select>
          </div>
          <div class="col-12">
            <div class="form-check form-switch mb-2">
              <input id="showOnline" v-model="prefs.show_online_status" class="form-check-input" type="checkbox" />
              <label class="form-check-label small" for="showOnline">Show when I am online</label>
            </div>
            <div class="form-check form-switch mb-2">
              <input id="showLastSeen" v-model="prefs.show_last_seen" class="form-check-input" type="checkbox" />
              <label class="form-check-label small" for="showLastSeen">Show my last seen timestamp</label>
            </div>
            <div class="form-check form-switch">
              <input id="hideProfile" v-model="prefs.hide_profile" class="form-check-input" type="checkbox" />
              <label class="form-check-label small" for="hideProfile">Hide my profile from Discover</label>
            </div>
          </div>
          <div class="col-12">
            <button type="submit" class="btn btn-luvio btn-sm px-4" :disabled="saving">Save Privacy Settings</button>
          </div>
        </form>
      </div>

      <!-- Blocked Users -->
      <div class="luvio-card p-4 mb-4">
        <h5 class="fw-bold mb-3">Blocked Users ({{ blocks.length }})</h5>
        <div v-if="blocks.length === 0" class="small text-muted">You haven't blocked anyone.</div>
        <div v-else class="d-flex flex-column gap-2">
          <div v-for="b in blocks" :key="b.id" class="d-flex align-items-center justify-content-between p-2 rounded-3 bg-light">
            <div class="d-flex align-items-center gap-2">
              <UserAvatar :src="b.blocked_user.primary_photo_url" :name="b.blocked_user.full_name" :seed="b.blocked_user.id" :size="36" />
              <span class="small fw-semibold">{{ b.blocked_user.full_name }}</span>
            </div>
            <button class="btn btn-sm btn-luvio-outline py-1" @click="unblock(b.blocked_user.id)">Unblock</button>
          </div>
        </div>
      </div>

      <!-- Legal Links -->
      <div class="luvio-card p-4 mb-4">
        <h6 class="fw-bold mb-2">Policies</h6>
        <div class="d-flex flex-wrap gap-2">
          <router-link to="/legal/guidelines" class="btn btn-sm btn-luvio-outline">Community Guidelines</router-link>
          <router-link to="/legal/terms" class="btn btn-sm btn-luvio-outline">Terms &amp; Conditions</router-link>
          <router-link to="/legal/privacy" class="btn btn-sm btn-luvio-outline">Privacy Policy</router-link>
        </div>
      </div>

      <!-- Delete Account -->
      <div class="luvio-card p-4 border-danger border-opacity-25">
        <h5 class="fw-bold text-danger mb-2">Danger Zone: Delete Account</h5>
        <p class="small text-muted mb-3">
          This permanently anonymizes your profile and disables login immediately.
        </p>
        <form @submit.prevent="deleteAccount" class="d-flex flex-wrap gap-2">
          <input v-model="confirmPassword" type="password" class="form-control luvio-input" style="max-width: 260px" placeholder="Confirm password" required />
          <button type="submit" class="btn btn-danger rounded-pill px-4">Delete My Account</button>
        </form>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import UserAvatar from '@/components/UserAvatar.vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useRealtimeStore } from '@/stores/realtime'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const realtime = useRealtimeStore()
const toast = useToastStore()
const router = useRouter()

const prefs = reactive({
  min_age: 18,
  max_age: 60,
  who_can_message: 'matches_only',
  show_online_status: true,
  show_last_seen: true,
  hide_profile: false,
})
const blocks = ref([])
const saving = ref(false)
const confirmPassword = ref('')

async function load() {
  const [pRes, bRes] = await Promise.all([api.get('/profiles/me/preferences'), api.get('/safety/blocks')])
  Object.assign(prefs, pRes.data.preferences || {})
  blocks.value = bRes.data.blocks || []
}

async function savePrefs() {
  saving.value = true
  try {
    await api.put('/profiles/me/preferences', { ...prefs })
    toast.success('Privacy settings updated.')
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    saving.value = false
  }
}

async function unblock(userId) {
  try {
    await api.delete(`/safety/blocks/${userId}`)
    blocks.value = blocks.value.filter((b) => b.blocked_user.id !== userId)
    toast.info('User unblocked.')
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function deleteAccount() {
  if (!confirm('Are you sure you want to permanently delete your Luvio account?')) return
  try {
    await api.delete('/auth/account', { data: { password: confirmPassword.value } })
    realtime.disconnect()
    auth.clearSession()
    toast.info('Your account has been deleted.')
    router.push('/')
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(load)
</script>

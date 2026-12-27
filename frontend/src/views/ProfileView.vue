<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 980px">
      <div class="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 class="fw-bold mb-1">My Profile</h3>
          <p class="text-muted small mb-0">Keep your details fresh to find better matches and friends.</p>
        </div>
        <div class="d-flex align-items-center gap-2">
          <span v-if="form.is_verified" class="badge rounded-pill bg-primary px-3 py-2">
            <i class="bi bi-patch-check-fill me-1"></i> Verified
          </span>
          <span class="badge rounded-pill bg-luvio-soft text-dark px-3 py-2">
            {{ completion }}% complete
          </span>
        </div>
      </div>

      <div class="progress mb-4" style="height: 8px; border-radius: 999px; background: #f2e4ee">
        <div class="progress-bar bg-luvio-gradient" :style="{ width: completion + '%' }"></div>
      </div>

      <div class="row g-4">
        <!-- Photos Column -->
        <div class="col-lg-5">
          <div class="luvio-card p-4 mb-4">
            <h5 class="fw-bold mb-3">Photos ({{ photos.length }}/6)</h5>
            <div class="row g-2">
              <div v-for="ph in photos" :key="ph.id" class="col-6">
                <div class="position-relative rounded-4 overflow-hidden border" style="aspect-ratio: 4/5">
                  <img :src="ph.photo_url" class="w-100 h-100 object-fit-cover" alt="Profile photo" />
                  <span v-if="ph.is_primary" class="badge bg-luvio-gradient position-absolute top-0 start-0 m-2">Primary</span>
                  <span v-if="ph.moderation_status === 'rejected'" class="badge bg-danger position-absolute top-0 end-0 m-2">Rejected</span>
                  <div class="position-absolute bottom-0 end-0 m-2 d-flex gap-1">
                    <button v-if="!ph.is_primary" class="btn btn-sm btn-light rounded-circle" title="Set primary" @click="setPrimary(ph.id)">
                      <i class="bi bi-star"></i>
                    </button>
                    <button class="btn btn-sm btn-danger rounded-circle" title="Delete photo" @click="deletePhoto(ph.id)">
                      <i class="bi bi-trash"></i>
                    </button>
                  </div>
                </div>
              </div>
              <div v-if="photos.length < 6" class="col-6">
                <label
                  class="w-100 rounded-4 border border-2 border-dashed d-flex flex-column align-items-center justify-content-center text-muted bg-luvio-soft"
                  style="aspect-ratio: 4/5; cursor: pointer"
                >
                  <i class="bi bi-plus-circle fs-2 mb-1"></i>
                  <span class="small fw-semibold">{{ uploading ? 'Uploading...' : 'Upload Photo' }}</span>
                  <input type="file" accept="image/jpeg,image/png,image/webp" class="d-none" :disabled="uploading" @change="uploadPhoto" />
                </label>
              </div>
            </div>
          </div>

          <!-- Verification Request -->
          <div class="luvio-card p-4">
            <h6 class="fw-bold mb-2"><i class="bi bi-patch-check text-primary me-1"></i>Profile Verification</h6>
            <p v-if="form.is_verified" class="small text-success mb-0">
              Your profile is verified and displays the verified badge.
            </p>
            <template v-else>
              <p class="small text-muted mb-2">Request a verification review from our moderation team.</p>
              <div v-if="pendingVerif" class="alert alert-info small py-2 mb-0">
                Verification request pending review.
              </div>
              <form v-else @submit.prevent="submitVerification">
                <input v-model="verifNote" class="form-control luvio-input mb-2" placeholder="Optional note for reviewers" />
                <button type="submit" class="btn btn-sm btn-luvio-outline w-100">Request Verification</button>
              </form>
            </template>
          </div>
        </div>

        <!-- Details Column -->
        <div class="col-lg-7">
          <div class="luvio-card p-4">
            <h5 class="fw-bold mb-3">Profile Details</h5>
            <form @submit.prevent="saveProfile" class="row g-3">
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Full Name</label>
                <input v-model="form.full_name" class="form-control luvio-input" required />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Looking For</label>
                <select v-model="form.connection_preference" class="form-select luvio-input">
                  <option value="friendship">Friendship</option>
                  <option value="serious_relationship">Serious Relationship</option>
                  <option value="casual_dating">Casual Dating</option>
                  <option value="long_term_relationship">Long-term Relationship</option>
                </select>
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold">Headline</label>
                <input v-model="form.headline" maxlength="120" class="form-control luvio-input" placeholder="A short line about you" />
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold">Bio</label>
                <textarea v-model="form.bio" rows="4" maxlength="1000" class="form-control luvio-input"></textarea>
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">City</label>
                <input v-model="form.city" class="form-control luvio-input" />
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">State</label>
                <input v-model="form.state" class="form-control luvio-input" />
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">Country</label>
                <input v-model="form.country" class="form-control luvio-input" />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Education</label>
                <input v-model="form.education" class="form-control luvio-input" />
              </div>
              <div class="col-md-6">
                <label class="form-label small fw-semibold">Profession</label>
                <input v-model="form.profession" class="form-control luvio-input" />
              </div>
              <div class="col-md-8">
                <label class="form-label small fw-semibold">Hobbies</label>
                <input v-model="form.hobbies" class="form-control luvio-input" />
              </div>
              <div class="col-md-4">
                <label class="form-label small fw-semibold">Visibility</label>
                <select v-model="form.profile_visibility" class="form-select luvio-input">
                  <option value="public">Public</option>
                  <option value="matches_only">Matches Only</option>
                  <option value="hidden">Hidden</option>
                </select>
              </div>
              <div class="col-12">
                <label class="form-label small fw-semibold d-block">Interests</label>
                <div class="d-flex flex-wrap gap-2">
                  <button
                    v-for="intr in allInterests"
                    :key="intr.id"
                    type="button"
                    class="luvio-chip luvio-chip-selectable"
                    :class="{ active: form.interest_ids.includes(intr.id) }"
                    @click="toggleInterest(intr.id)"
                  >
                    <i :class="intr.icon"></i> {{ intr.name }}
                  </button>
                </div>
              </div>
              <div class="col-12 pt-2">
                <button type="submit" class="btn btn-luvio px-4" :disabled="saving">
                  <span v-if="saving" class="spinner-border spinner-border-sm"></span>
                  Save Profile Changes
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()

const allInterests = ref([])
const photos = ref([])
const completion = ref(0)
const saving = ref(false)
const uploading = ref(false)
const pendingVerif = ref(false)
const verifNote = ref('')

const form = reactive({
  full_name: '',
  connection_preference: 'friendship',
  headline: '',
  bio: '',
  city: '',
  state: '',
  country: '',
  education: '',
  profession: '',
  hobbies: '',
  profile_visibility: 'public',
  is_verified: false,
  interest_ids: [],
})

function applyProfile(p) {
  Object.assign(form, {
    full_name: p.full_name || '',
    connection_preference: p.connection_preference || 'friendship',
    headline: p.headline || '',
    bio: p.bio || '',
    city: p.city || '',
    state: p.state || '',
    country: p.country || '',
    education: p.education || '',
    profession: p.profession || '',
    hobbies: p.hobbies || '',
    profile_visibility: p.profile_visibility || 'public',
    is_verified: Boolean(p.is_verified),
    interest_ids: (p.interests || []).map((i) => i.id),
  })
  photos.value = p.photos || []
  completion.value = p.completion_percentage || 0
  auth.setUser(p)
}

function toggleInterest(id) {
  const idx = form.interest_ids.indexOf(id)
  if (idx >= 0) form.interest_ids.splice(idx, 1)
  else form.interest_ids.push(id)
}

async function load() {
  try {
    const [intrRes, meRes, vrRes] = await Promise.all([
      api.get('/interests'),
      api.get('/profiles/me'),
      api.get('/profiles/me/verification'),
    ])
    allInterests.value = intrRes.data.interests || []
    applyProfile(meRes.data.profile)
    pendingVerif.value = (vrRes.data.requests || []).some((r) => r.status === 'pending')
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function saveProfile() {
  saving.value = true
  try {
    const { data } = await api.put('/profiles/me', { ...form })
    applyProfile(data.profile)
    toast.success('Profile updated!')
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    saving.value = false
  }
}

async function uploadPhoto(e) {
  const file = e.target.files?.[0]
  if (!file) return
  uploading.value = true
  try {
    const fd = new FormData()
    fd.append('photo', file)
    const { data } = await api.post('/profiles/me/photos', fd)
    applyProfile(data.profile)
    toast.success('Photo uploaded!')
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    uploading.value = false
    e.target.value = ''
  }
}

async function setPrimary(id) {
  try {
    const { data } = await api.put(`/profiles/me/photos/${id}/primary`)
    applyProfile(data.profile)
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function deletePhoto(id) {
  try {
    const { data } = await api.delete(`/profiles/me/photos/${id}`)
    applyProfile(data.profile)
    toast.info('Photo removed.')
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function submitVerification() {
  try {
    await api.post('/profiles/me/verification', { note: verifNote.value })
    pendingVerif.value = true
    verifNote.value = ''
    toast.success('Verification request submitted!')
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(load)
</script>

<template>
  <PublicLayout>
    <div class="container py-5" style="max-width: 720px">
      <div class="luvio-card-elevated p-4 p-md-5 fade-in-up">
        <div class="d-flex justify-content-between align-items-center mb-3">
          <div>
            <span class="small fw-bold text-uppercase" style="color: var(--luvio-pink)">Step {{ step }} of 5</span>
            <h3 class="fw-bold mb-0">{{ stepTitles[step - 1] }}</h3>
          </div>
          <span class="badge rounded-pill bg-luvio-soft text-dark px-3 py-2">{{ step * 20 }}%</span>
        </div>

        <div class="progress mb-4" style="height: 8px; border-radius: 999px; background: #f2e4ee">
          <div class="progress-bar bg-luvio-gradient" :style="{ width: step * 20 + '%' }"></div>
        </div>

        <!-- Step 1: Basic Info -->
        <div v-if="step === 1" class="row g-3">
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Full Name</label>
            <input v-model="form.full_name" class="form-control luvio-input" required />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Date of Birth</label>
            <input v-model="form.date_of_birth" type="date" class="form-control luvio-input" required />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Gender</label>
            <select v-model="form.gender" class="form-select luvio-input">
              <option value="woman">Woman</option>
              <option value="man">Man</option>
              <option value="non_binary">Non-binary</option>
              <option value="other">Other</option>
            </select>
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">City</label>
            <input v-model="form.city" class="form-control luvio-input" placeholder="e.g. Bengaluru" />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">State / Province</label>
            <input v-model="form.state" class="form-control luvio-input" placeholder="e.g. Karnataka" />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Country</label>
            <input v-model="form.country" class="form-control luvio-input" placeholder="e.g. India" />
          </div>
          <div class="col-12 small text-muted">
            <i class="bi bi-lock me-1"></i>We never display your exact street address — only city, state, and country.
          </div>
        </div>

        <!-- Step 2: Interests -->
        <div v-else-if="step === 2">
          <p class="text-muted small mb-3">Pick the topics you enjoy so we can calculate compatibility with others.</p>
          <div class="d-flex flex-wrap gap-2">
            <button
              v-for="intr in allInterests"
              :key="intr.id"
              type="button"
              class="luvio-chip luvio-chip-selectable py-2 px-3"
              :class="{ active: form.interest_ids.includes(intr.id) }"
              @click="toggleInterest(intr.id)"
            >
              <i :class="intr.icon"></i> {{ intr.name }}
            </button>
          </div>
        </div>

        <!-- Step 3: Connection Preferences -->
        <div v-else-if="step === 3" class="d-flex flex-column gap-3">
          <p class="text-muted small mb-1">What kind of connection are you hoping to find?</p>
          <div class="row g-3">
            <div v-for="goal in goalOptions" :key="goal.value" class="col-sm-6">
              <div
                class="p-3 rounded-4 border h-100"
                style="cursor: pointer; transition: all 0.16s ease"
                :style="
                  form.connection_preference === goal.value
                    ? 'border-color: var(--luvio-pink) !important; background: var(--luvio-surface-soft);'
                    : 'border-color: var(--luvio-border) !important;'
                "
                @click="form.connection_preference = goal.value"
              >
                <div class="fw-bold mb-1"><i :class="goal.icon" class="me-2" style="color: var(--luvio-pink)"></i>{{ goal.label }}</div>
                <div class="small text-muted">{{ goal.desc }}</div>
              </div>
            </div>
          </div>
          <div class="row g-3 pt-2">
            <div class="col-6">
              <label class="form-label small fw-semibold">Preferred Min Age</label>
              <input v-model.number="prefs.min_age" type="number" min="18" max="99" class="form-control luvio-input" />
            </div>
            <div class="col-6">
              <label class="form-label small fw-semibold">Preferred Max Age</label>
              <input v-model.number="prefs.max_age" type="number" min="18" max="100" class="form-control luvio-input" />
            </div>
          </div>
        </div>

        <!-- Step 4: Profile Details -->
        <div v-else-if="step === 4" class="row g-3">
          <div class="col-12">
            <label class="form-label small fw-semibold">Profile Headline</label>
            <input v-model="form.headline" maxlength="120" class="form-control luvio-input" placeholder="e.g. Coffee enthusiast who loves weekend hikes" />
          </div>
          <div class="col-12">
            <label class="form-label small fw-semibold">Bio</label>
            <textarea v-model="form.bio" rows="4" maxlength="1000" class="form-control luvio-input" placeholder="Share a bit about yourself and what makes you smile..."></textarea>
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Education</label>
            <input v-model="form.education" class="form-control luvio-input" placeholder="Optional" />
          </div>
          <div class="col-md-6">
            <label class="form-label small fw-semibold">Profession</label>
            <input v-model="form.profession" class="form-control luvio-input" placeholder="Optional" />
          </div>
          <div class="col-12">
            <label class="form-label small fw-semibold">Hobbies</label>
            <input v-model="form.hobbies" class="form-control luvio-input" placeholder="e.g. Hiking, baking, vinyl records" />
          </div>
        </div>

        <!-- Step 5: Photos -->
        <div v-else>
          <p class="text-muted small mb-3">
            Upload up to 6 JPG, PNG, or WEBP photos (max 5 MB each). You can skip and add photos later too.
          </p>
          <div class="row g-3 mb-3">
            <div v-for="ph in photos" :key="ph.id" class="col-4">
              <div class="position-relative rounded-4 overflow-hidden border" style="aspect-ratio: 1/1">
                <img :src="ph.photo_url" class="w-100 h-100 object-fit-cover" alt="Profile photo" />
                <span v-if="ph.is_primary" class="badge bg-luvio-gradient position-absolute top-0 start-0 m-2">Primary</span>
                <div class="position-absolute bottom-0 end-0 m-1 d-flex gap-1">
                  <button v-if="!ph.is_primary" type="button" class="btn btn-sm btn-light rounded-circle" @click="setPrimary(ph.id)" title="Set as primary">
                    <i class="bi bi-star"></i>
                  </button>
                  <button type="button" class="btn btn-sm btn-danger rounded-circle" @click="removePhoto(ph.id)" title="Delete">
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
            </div>
            <div v-if="photos.length < 6" class="col-4">
              <label
                class="w-100 h-100 rounded-4 border border-2 border-dashed d-flex flex-column align-items-center justify-content-center text-muted bg-luvio-soft"
                style="aspect-ratio: 1/1; cursor: pointer"
              >
                <i class="bi bi-cloud-upload fs-3 mb-1"></i>
                <span class="small fw-semibold">{{ uploading ? 'Uploading...' : 'Add Photo' }}</span>
                <input type="file" accept="image/jpeg,image/png,image/webp" class="d-none" :disabled="uploading" @change="uploadPhoto" />
              </label>
            </div>
          </div>
        </div>

        <!-- Navigation -->
        <div class="d-flex justify-content-between align-items-center mt-4 pt-3 border-top">
          <button type="button" class="btn btn-luvio-outline" :disabled="step === 1 || saving" @click="step--">
            <i class="bi bi-arrow-left"></i> Back
          </button>
          <button v-if="step < 5" type="button" class="btn btn-luvio" :disabled="saving" @click="saveAndNext">
            <span v-if="saving" class="spinner-border spinner-border-sm"></span>
            Save &amp; Continue <i class="bi bi-arrow-right"></i>
          </button>
          <button v-else type="button" class="btn btn-luvio" :disabled="saving" @click="finish">
            <span v-if="saving" class="spinner-border spinner-border-sm"></span>
            Finish &amp; Explore <i class="bi bi-stars"></i>
          </button>
        </div>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import PublicLayout from '@/layouts/PublicLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()
const router = useRouter()

const stepTitles = [
  'Basic Information',
  'Your Interests',
  'Connection Preferences',
  'Profile Details',
  'Upload Photos',
]

const goalOptions = [
  { value: 'friendship', label: 'Friendship', icon: 'bi bi-people-fill', desc: 'Genuine friends and activity buddies.' },
  { value: 'serious_relationship', label: 'Serious Relationship', icon: 'bi bi-heart-fill', desc: 'Intentional dating with depth.' },
  { value: 'casual_dating', label: 'Casual Dating', icon: 'bi bi-stars', desc: 'Lighthearted sparks & fun dates.' },
  { value: 'long_term_relationship', label: 'Long-term Relationship', icon: 'bi bi-gem', desc: 'Building something lasting together.' },
]

const step = ref(1)
const saving = ref(false)
const uploading = ref(false)
const allInterests = ref([])
const photos = ref([])

const form = reactive({
  full_name: '',
  date_of_birth: '',
  gender: 'woman',
  city: '',
  state: '',
  country: '',
  connection_preference: 'friendship',
  headline: '',
  bio: '',
  education: '',
  profession: '',
  hobbies: '',
  interest_ids: [],
})

const prefs = reactive({
  min_age: 18,
  max_age: 50,
})

function toggleInterest(id) {
  const idx = form.interest_ids.indexOf(id)
  if (idx >= 0) form.interest_ids.splice(idx, 1)
  else form.interest_ids.push(id)
}

async function loadData() {
  try {
    const [intrRes, meRes] = await Promise.all([api.get('/interests'), api.get('/profiles/me')])
    allInterests.value = intrRes.data.interests || []
    const p = meRes.data.profile
    Object.assign(form, {
      full_name: p.full_name || '',
      date_of_birth: p.date_of_birth || '',
      gender: p.gender || 'woman',
      city: p.city || '',
      state: p.state || '',
      country: p.country || '',
      connection_preference: p.connection_preference || 'friendship',
      headline: p.headline || '',
      bio: p.bio || '',
      education: p.education || '',
      profession: p.profession || '',
      hobbies: p.hobbies || '',
      interest_ids: (p.interests || []).map((i) => i.id),
    })
    if (p.preferences) {
      prefs.min_age = p.preferences.min_age || 18
      prefs.max_age = p.preferences.max_age || 50
    }
    photos.value = p.photos || []
    auth.setUser(p)
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function saveAndNext() {
  saving.value = true
  try {
    const { data } = await api.put('/profiles/me', {
      ...form,
      preferences: { ...prefs },
      onboarding_step: step.value + 1,
    })
    auth.setUser(data.profile)
    step.value += 1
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
    photos.value = data.profile.photos || []
    auth.setUser(data.profile)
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
    photos.value = data.profile.photos || []
    auth.setUser(data.profile)
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function removePhoto(id) {
  try {
    const { data } = await api.delete(`/profiles/me/photos/${id}`)
    photos.value = data.profile.photos || []
    auth.setUser(data.profile)
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function finish() {
  saving.value = true
  try {
    const { data } = await api.put('/profiles/me', {
      ...form,
      preferences: { ...prefs },
      onboarding_completed: true,
      onboarding_step: 5,
    })
    auth.setUser(data.profile)
    toast.success('Welcome to Luvio! Your profile is ready.')
    router.push('/app/discover')
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>

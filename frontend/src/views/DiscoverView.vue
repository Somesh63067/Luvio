<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 1120px">
      <!-- Header -->
      <div class="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 class="fw-bold mb-1">Discover People</h3>
          <p class="text-muted small mb-0">
            {{ dailyLikes.remaining }} of {{ dailyLikes.limit }} daily likes left ({{ dailyLikes.plan }} plan)
          </p>
        </div>
        <div class="d-flex gap-2">
          <button
            class="btn btn-sm"
            :class="viewMode === 'deck' ? 'btn-luvio' : 'btn-luvio-outline'"
            @click="viewMode = 'deck'"
          >
            <i class="bi bi-layers"></i> Swipe
          </button>
          <button
            class="btn btn-sm"
            :class="viewMode === 'grid' ? 'btn-luvio' : 'btn-luvio-outline'"
            @click="viewMode = 'grid'"
          >
            <i class="bi bi-grid"></i> Grid
          </button>
          <button class="btn btn-sm btn-luvio-outline" @click="showFilters = !showFilters">
            <i class="bi bi-sliders"></i> Filters
          </button>
        </div>
      </div>

      <!-- Filters Panel -->
      <div v-if="showFilters" class="luvio-card p-3 p-md-4 mb-4 fade-in-up">
        <div class="row g-3 align-items-end">
          <div class="col-md-3">
            <label class="form-label small fw-semibold">Search</label>
            <input v-model="filters.search" class="form-control luvio-input" placeholder="Name, city, bio..." />
          </div>
          <div class="col-md-2">
            <label class="form-label small fw-semibold">City</label>
            <input v-model="filters.city" class="form-control luvio-input" placeholder="Any city" />
          </div>
          <div class="col-6 col-md-1">
            <label class="form-label small fw-semibold">Min Age</label>
            <input v-model.number="filters.min_age" type="number" min="18" max="99" class="form-control luvio-input" />
          </div>
          <div class="col-6 col-md-1">
            <label class="form-label small fw-semibold">Max Age</label>
            <input v-model.number="filters.max_age" type="number" min="18" max="100" class="form-control luvio-input" />
          </div>
          <div class="col-md-2">
            <label class="form-label small fw-semibold">Goal</label>
            <select v-model="filters.goal" class="form-select luvio-input">
              <option value="">Any goal</option>
              <option value="friendship">Friendship</option>
              <option value="serious_relationship">Serious Relationship</option>
              <option value="casual_dating">Casual Dating</option>
              <option value="long_term_relationship">Long-term Relationship</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label small fw-semibold">Interest</label>
            <select v-model="filters.interest_id" class="form-select luvio-input">
              <option value="">All interests</option>
              <option v-for="i in interests" :key="i.id" :value="i.id">{{ i.name }}</option>
            </select>
          </div>
          <div class="col-md-3">
            <label class="form-label small fw-semibold">Sort By</label>
            <select v-model="filters.sort" class="form-select luvio-input">
              <option value="recommended">Recommended</option>
              <option value="recent">Recently Active</option>
              <option value="newest">Newest</option>
            </select>
          </div>
          <div class="col-md-4">
            <div class="form-check">
              <input id="incSeen" v-model="filters.include_seen" class="form-check-input" type="checkbox" />
              <label class="form-check-label small" for="incSeen">Include previously viewed profiles</label>
            </div>
          </div>
          <div class="col-md-5 text-md-end d-flex gap-2 justify-content-md-end">
            <button class="btn btn-sm btn-luvio-outline" @click="resetFilters">Reset</button>
            <button class="btn btn-sm btn-luvio px-4" @click="loadProfiles">Apply Filters</button>
          </div>
        </div>
      </div>

      <!-- Loading Skeletons -->
      <div v-if="loading" class="row g-4 justify-content-center">
        <div class="col-md-6 col-lg-5">
          <div class="skeleton" style="height: 460px; border-radius: 26px"></div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else-if="profiles.length === 0" class="luvio-card p-5 text-center mx-auto" style="max-width: 520px">
        <div class="rounded-circle bg-luvio-soft mx-auto mb-3 d-flex align-items-center justify-content-center" style="width: 72px; height: 72px">
          <i class="bi bi-compass fs-1 text-gradient"></i>
        </div>
        <h4 class="fw-bold mb-2">No more profiles match right now</h4>
        <p class="text-muted small mb-4">
          Try widening your filters or toggling “Include previously viewed profiles” to browse again.
        </p>
        <button class="btn btn-luvio" @click="filters.include_seen = true; loadProfiles()">
          Refresh Discovery
        </button>
      </div>

      <!-- Swipe Deck Mode -->
      <div v-else-if="viewMode === 'deck'" class="d-flex flex-column align-items-center">
        <div
          class="luvio-card-elevated w-100 overflow-hidden"
          style="max-width: 440px; transition: transform 0.2s ease"
          :style="{ transform: `translateX(${dragOffset}px) rotate(${dragOffset * 0.03}deg)` }"
          @pointerdown="startDrag"
          @pointermove="onDrag"
          @pointerup="endDrag"
          @pointercancel="endDrag"
        >
          <div class="discover-hero-photo">
            <img
              v-if="currentProfile.primary_photo_url"
              :src="currentProfile.primary_photo_url"
              class="w-100 h-100 object-fit-cover"
              :alt="currentProfile.full_name"
            />
            <div
              v-else
              class="w-100 h-100 d-flex align-items-center justify-content-center text-white fw-bold"
              :style="{ background: avatarGradient(currentProfile.id), fontSize: '72px' }"
            >
              {{ initials(currentProfile.full_name) }}
            </div>
            <div class="discover-gradient-overlay"></div>

            <!-- Top badges -->
            <div class="position-absolute top-0 start-0 end-0 p-3 d-flex justify-content-between align-items-start">
              <span class="badge rounded-pill bg-luvio-gradient px-3 py-2 shadow-sm">
                <i class="bi bi-stars me-1"></i> {{ currentProfile.compatibility_score }}% Match
              </span>
              <div class="d-flex gap-2">
                <span v-if="currentProfile.is_boosted" class="badge rounded-pill bg-warning text-dark px-2 py-2">Boosted</span>
                <span v-if="currentProfile.is_online" class="badge rounded-pill bg-success px-2 py-2">Online</span>
              </div>
            </div>

            <!-- Bottom profile info -->
            <div class="position-absolute bottom-0 start-0 end-0 p-4 text-white">
              <h3 class="text-white fw-bold mb-1 d-flex align-items-center gap-2">
                {{ currentProfile.full_name }}, {{ currentProfile.age }}
                <i v-if="currentProfile.is_verified" class="bi bi-patch-check-fill text-info fs-5"></i>
              </h3>
              <div class="small opacity-90 mb-2">
                <i class="bi bi-geo-alt-fill me-1"></i>{{ currentProfile.city || 'Location private' }}
                <span class="mx-2">·</span>
                {{ formatGoal(currentProfile.connection_preference) }}
              </div>
              <p class="small opacity-90 mb-2 line-clamp-2">{{ currentProfile.headline || currentProfile.bio }}</p>
              <div class="d-flex flex-wrap gap-1">
                <span
                  v-for="intr in (currentProfile.interests || []).slice(0, 4)"
                  :key="intr.id"
                  class="badge rounded-pill bg-white bg-opacity-25 text-white fw-normal px-2 py-1"
                >
                  {{ intr.name }}
                </span>
              </div>
            </div>
          </div>

          <!-- Action Controls -->
          <div class="p-3 d-flex justify-content-center align-items-center gap-4 bg-white">
            <button
              class="btn-icon-circle shadow-sm border"
              style="width: 58px; height: 58px; background: #fff; color: #6e6680"
              title="Pass"
              @click="react(currentProfile, 'pass')"
            >
              <i class="bi bi-x-lg fs-4"></i>
            </button>
            <button
              class="btn-icon-circle shadow-sm border"
              style="width: 46px; height: 46px; background: #fff; color: var(--luvio-purple)"
              title="View full profile"
              @click="selectedProfile = currentProfile"
            >
              <i class="bi bi-info-lg fs-5"></i>
            </button>
            <button
              class="btn-icon-circle shadow bg-luvio-gradient text-white"
              style="width: 58px; height: 58px"
              title="Like"
              @click="react(currentProfile, 'like')"
            >
              <i class="bi bi-heart-fill fs-4"></i>
            </button>
          </div>
        </div>
        <div class="small text-muted mt-3">Swipe left to pass, right to like — or use the buttons above.</div>
      </div>

      <!-- Grid Mode -->
      <div v-else class="row g-4">
        <div v-for="p in profiles" :key="p.id" class="col-sm-6 col-xl-4">
          <div class="luvio-card h-100 overflow-hidden d-flex flex-column">
            <div class="position-relative" style="height: 230px; cursor: pointer" @click="selectedProfile = p">
              <img v-if="p.primary_photo_url" :src="p.primary_photo_url" class="w-100 h-100 object-fit-cover" :alt="p.full_name" />
              <div
                v-else
                class="w-100 h-100 d-flex align-items-center justify-content-center text-white fw-bold"
                :style="{ background: avatarGradient(p.id), fontSize: '48px' }"
              >
                {{ initials(p.full_name) }}
              </div>
              <span class="badge rounded-pill bg-luvio-gradient position-absolute top-0 start-0 m-3">
                {{ p.compatibility_score }}%
              </span>
            </div>
            <div class="p-3 d-flex flex-column flex-grow-1">
              <div class="d-flex justify-content-between align-items-center mb-1">
                <h6 class="fw-bold mb-0">
                  {{ p.full_name }}, {{ p.age }}
                  <i v-if="p.is_verified" class="bi bi-patch-check-fill badge-verified ms-1"></i>
                </h6>
                <span v-if="p.is_online" class="online-dot" title="Online"></span>
              </div>
              <div class="small text-muted mb-2">{{ p.city || 'Private' }} · {{ formatGoal(p.connection_preference) }}</div>
              <p class="small text-muted flex-grow-1 mb-3">{{ p.headline || p.bio || 'Say hi and see what you share!' }}</p>
              <div class="d-flex gap-2">
                <button class="btn btn-sm btn-luvio-outline flex-grow-1" @click="react(p, 'pass')">Pass</button>
                <button class="btn btn-sm btn-luvio flex-grow-1" @click="react(p, 'like')">
                  <i class="bi bi-heart-fill"></i> Like
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Full Profile Modal -->
    <div v-if="selectedProfile" class="modal d-block" style="background: rgba(37, 32, 51, 0.6)" @click.self="selectedProfile = null">
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content border-0 rounded-4 overflow-hidden">
          <div class="modal-header border-0">
            <h5 class="modal-title fw-bold">
              {{ selectedProfile.full_name }}, {{ selectedProfile.age }}
              <i v-if="selectedProfile.is_verified" class="bi bi-patch-check-fill badge-verified ms-1"></i>
            </h5>
            <button type="button" class="btn-close" @click="selectedProfile = null"></button>
          </div>
          <div class="modal-body pt-0">
            <div class="row g-4">
              <div class="col-md-5">
                <img v-if="selectedProfile.primary_photo_url" :src="selectedProfile.primary_photo_url" class="w-100 rounded-4 object-fit-cover" style="height: 300px" />
                <div v-else class="w-100 rounded-4 d-flex align-items-center justify-content-center text-white fw-bold" :style="{ background: avatarGradient(selectedProfile.id), height: '260px', fontSize: '64px' }">
                  {{ initials(selectedProfile.full_name) }}
                </div>
              </div>
              <div class="col-md-7">
                <span class="badge rounded-pill bg-luvio-gradient mb-2">{{ formatGoal(selectedProfile.connection_preference) }}</span>
                <p class="fw-semibold mb-2">{{ selectedProfile.headline }}</p>
                <p class="text-muted small">{{ selectedProfile.bio }}</p>
                <div class="small text-muted d-flex flex-column gap-1 mb-3">
                  <div v-if="selectedProfile.city"><i class="bi bi-geo-alt me-2"></i>{{ selectedProfile.city }}, {{ selectedProfile.country }}</div>
                  <div v-if="selectedProfile.profession"><i class="bi bi-briefcase me-2"></i>{{ selectedProfile.profession }}</div>
                  <div v-if="selectedProfile.education"><i class="bi bi-mortarboard me-2"></i>{{ selectedProfile.education }}</div>
                  <div v-if="selectedProfile.hobbies"><i class="bi bi-palette me-2"></i>{{ selectedProfile.hobbies }}</div>
                </div>
                <div class="d-flex flex-wrap gap-1 mb-3">
                  <span v-for="i in selectedProfile.interests" :key="i.id" class="luvio-chip">{{ i.name }}</span>
                </div>
                <div class="d-flex gap-2">
                  <button class="btn btn-sm btn-outline-danger rounded-pill" @click="openReport(selectedProfile.id)">
                    <i class="bi bi-flag"></i> Report
                  </button>
                  <button class="btn btn-sm btn-outline-secondary rounded-pill" @click="blockProfile(selectedProfile)">
                    <i class="bi bi-slash-circle"></i> Block
                  </button>
                </div>
              </div>
            </div>
          </div>
          <div class="modal-footer border-0">
            <button class="btn btn-luvio-outline" @click="react(selectedProfile, 'pass'); selectedProfile = null">Pass</button>
            <button class="btn btn-luvio" @click="react(selectedProfile, 'like'); selectedProfile = null">
              <i class="bi bi-heart-fill"></i> Like
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Mutual Match Celebration Modal -->
    <div v-if="matchedModal" class="modal d-block" style="background: rgba(37, 32, 51, 0.72)">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 rounded-4 overflow-hidden text-center p-4 p-md-5 bg-luvio-gradient text-white">
          <div class="display-4 mb-2"><i class="bi bi-heart-fill"></i></div>
          <h2 class="fw-bold text-white mb-2">It's a Mutual Match!</h2>
          <p class="opacity-90 mb-4">
            You and {{ matchedModal.partner.full_name }} both liked each other ({{ matchedModal.compatibility_score }}% compatibility).
          </p>
          <div class="d-flex justify-content-center mb-4">
            <UserAvatar :src="auth.user?.primary_photo_url" :name="auth.user?.full_name" :seed="auth.user?.id" :size="76" class="me-n2 border border-3 border-white rounded-circle" />
            <UserAvatar :src="matchedModal.partner.primary_photo_url" :name="matchedModal.partner.full_name" :seed="matchedModal.partner.id" :size="76" class="ms-2 border border-3 border-white rounded-circle" />
          </div>
          <div class="d-flex flex-column gap-2">
            <button class="btn bg-white text-dark fw-bold rounded-pill py-2" @click="goToChat(matchedModal.conversation_id)">
              <i class="bi bi-chat-dots-fill me-1"></i> Say Hello Now
            </button>
            <button class="btn btn-link text-white text-decoration-none" @click="matchedModal = null">Keep Discovering</button>
          </div>
        </div>
      </div>
    </div>

    <ReportModal v-model="reportOpen" target-type="user" :reported-user-id="reportTargetId" />
  </AppLayout>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import ReportModal from '@/components/ReportModal.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { apiError, avatarGradient, formatGoal, initials } from '@/utils/format'

const auth = useAuthStore()
const toast = useToastStore()
const router = useRouter()

const loading = ref(true)
const viewMode = ref('deck')
const showFilters = ref(false)
const profiles = ref([])
const interests = ref([])
const dailyLikes = ref({ used: 0, limit: 20, remaining: 20, plan: 'free' })
const selectedProfile = ref(null)
const matchedModal = ref(null)
const reportOpen = ref(false)
const reportTargetId = ref('')

const filters = reactive({
  search: '',
  city: '',
  min_age: 18,
  max_age: 65,
  goal: '',
  interest_id: '',
  sort: 'recommended',
  include_seen: false,
})

const currentProfile = computed(() => profiles.value[0])

// Mobile/pointer swipe state
let dragStartX = null
const dragOffset = ref(0)

function startDrag(e) {
  if (e.target.closest('button')) return
  dragStartX = e.clientX
}
function onDrag(e) {
  if (dragStartX === null) return
  dragOffset.value = e.clientX - dragStartX
}
function endDrag() {
  if (dragStartX === null) return
  const diff = dragOffset.value
  dragStartX = null
  dragOffset.value = 0
  if (Math.abs(diff) > 100 && currentProfile.value) {
    react(currentProfile.value, diff > 0 ? 'like' : 'pass')
  }
}

async function loadProfiles() {
  loading.value = true
  try {
    const params = {}
    for (const [k, v] of Object.entries(filters)) {
      if (v !== '' && v !== null && v !== undefined) params[k] = v
    }
    const { data } = await api.get('/discover', { params })
    profiles.value = data.profiles || []
    if (data.daily_likes) dailyLikes.value = data.daily_likes
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  Object.assign(filters, { search: '', city: '', min_age: 18, max_age: 65, goal: '', interest_id: '', sort: 'recommended', include_seen: false })
  loadProfiles()
}

async function react(profile, action) {
  try {
    const { data } = await api.post('/likes', { target_user_id: profile.id, action })
    profiles.value = profiles.value.filter((p) => p.id !== profile.id)
    if (action === 'like' && dailyLikes.value.remaining > 0) {
      dailyLikes.value.remaining -= 1
      dailyLikes.value.used += 1
    }
    if (data.matched && data.match) {
      matchedModal.value = data.match
    } else if (action === 'like') {
      toast.success(`You liked ${profile.full_name}!`)
    }
  } catch (err) {
    toast.error(apiError(err))
  }
}

function openReport(userId) {
  reportTargetId.value = userId
  reportOpen.value = true
}

async function blockProfile(profile) {
  try {
    await api.post('/safety/blocks', { user_id: profile.id })
    profiles.value = profiles.value.filter((p) => p.id !== profile.id)
    selectedProfile.value = null
    toast.info(`${profile.full_name} has been blocked.`)
  } catch (err) {
    toast.error(apiError(err))
  }
}

function goToChat(conversationId) {
  matchedModal.value = null
  router.push({ path: '/app/chat', query: { c: conversationId } })
}

onMounted(async () => {
  try {
    const { data } = await api.get('/interests')
    interests.value = data.interests || []
  } catch { /* ignore */ }
  await loadProfiles()
})
</script>

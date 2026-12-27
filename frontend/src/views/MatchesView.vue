<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 1080px">
      <div class="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h3 class="fw-bold mb-1">Matches &amp; Likes</h3>
          <p class="text-muted small mb-0">Start real conversations with your mutual connections.</p>
        </div>
        <div class="d-flex gap-2">
          <button class="btn btn-sm" :class="tab === 'matches' ? 'btn-luvio' : 'btn-luvio-outline'" @click="tab = 'matches'">
            Mutual Matches ({{ matches.length }})
          </button>
          <button class="btn btn-sm" :class="tab === 'likes' ? 'btn-luvio' : 'btn-luvio-outline'" @click="tab = 'likes'">
            Who Liked You ({{ incoming.count }})
          </button>
        </div>
      </div>

      <div v-if="loading" class="row g-3">
        <div v-for="n in 3" :key="n" class="col-md-4"><div class="skeleton" style="height: 220px"></div></div>
      </div>

      <!-- Mutual Matches Tab -->
      <template v-else-if="tab === 'matches'">
        <div v-if="matches.length === 0" class="luvio-card p-5 text-center">
          <i class="bi bi-heart display-4 text-gradient mb-3 d-block"></i>
          <h5 class="fw-bold">No mutual matches yet</h5>
          <p class="text-muted small mb-3">Head to Discover to like people who share your vibe.</p>
          <router-link to="/app/discover" class="btn btn-luvio">Discover People</router-link>
        </div>

        <div v-else class="row g-4">
          <div v-for="m in matches" :key="m.id" class="col-md-6 col-lg-4">
            <div class="luvio-card p-4 h-100 d-flex flex-column">
              <div class="d-flex align-items-center gap-3 mb-3">
                <UserAvatar
                  :src="m.partner.primary_photo_url"
                  :name="m.partner.full_name"
                  :seed="m.partner.id"
                  :size="58"
                  :online="Boolean(m.partner.is_online)"
                />
                <div class="min-w-0">
                  <div class="fw-bold text-truncate">
                    {{ m.partner.full_name }}, {{ m.partner.age }}
                    <i v-if="m.partner.is_verified" class="bi bi-patch-check-fill badge-verified"></i>
                  </div>
                  <div class="small text-muted">{{ m.partner.city || 'Private' }} · {{ m.compatibility_score }}% match</div>
                </div>
              </div>
              <p class="small text-muted flex-grow-1 mb-3">{{ m.partner.headline || m.partner.bio || 'Say hello!' }}</p>
              <div class="d-flex gap-2">
                <router-link
                  :to="{ path: '/app/chat', query: { c: m.conversation_id } }"
                  class="btn btn-sm btn-luvio flex-grow-1"
                >
                  <i class="bi bi-chat-dots-fill"></i> Message
                </router-link>
                <button class="btn btn-sm btn-luvio-outline" @click="unmatchUser(m)" title="Unmatch">
                  <i class="bi bi-person-dash"></i>
                </button>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- Who Liked You Tab -->
      <template v-else>
        <div v-if="!incoming.unlocked" class="luvio-card p-4 mb-4 d-flex flex-wrap justify-content-between align-items-center gap-3 bg-luvio-soft">
          <div>
            <h6 class="fw-bold mb-1">
              <i class="bi bi-gem me-1" style="color: var(--luvio-purple)"></i>
              {{ incoming.count }} {{ incoming.count === 1 ? 'person has' : 'people have' }} liked you
            </h6>
            <p class="small text-muted mb-0">Seeing who liked you is a Luvio Plus / Premium feature.</p>
          </div>
          <router-link to="/app/premium" class="btn btn-luvio btn-sm">View Membership Plans</router-link>
        </div>

        <div v-if="incoming.likers.length === 0" class="luvio-card p-5 text-center text-muted">
          No pending likes right now.
        </div>

        <div v-else class="row g-3">
          <div v-for="l in incoming.likers" :key="l.id" class="col-sm-6 col-md-4 col-lg-3">
            <div class="luvio-card p-3 text-center h-100">
              <template v-if="l.blurred">
                <div class="rounded-4 mx-auto mb-3 d-flex align-items-center justify-content-center" style="height: 160px; background: linear-gradient(135deg, #f3d5e5, #dcd1f7); filter: blur(0px)">
                  <i class="bi bi-lock-fill fs-1 text-white"></i>
                </div>
                <div class="fw-semibold small text-muted">Hidden Admirer</div>
              </template>
              <template v-else>
                <UserAvatar :src="l.primary_photo_url" :name="l.full_name" :seed="l.id" :size="72" class="mb-2" />
                <div class="fw-bold">{{ l.full_name }}, {{ l.age }}</div>
                <div class="small text-muted mb-2">{{ l.city }}</div>
                <button class="btn btn-sm btn-luvio w-100" @click="likeBack(l)">
                  <i class="bi bi-heart-fill"></i> Like Back
                </button>
              </template>
            </div>
          </div>
        </div>
      </template>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import UserAvatar from '@/components/UserAvatar.vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const toast = useToastStore()
const router = useRouter()

const tab = ref('matches')
const loading = ref(true)
const matches = ref([])
const incoming = ref({ count: 0, unlocked: false, likers: [] })

async function load() {
  loading.value = true
  try {
    const [mRes, lRes] = await Promise.all([api.get('/matches'), api.get('/likes/received')])
    matches.value = mRes.data.matches || []
    incoming.value = lRes.data
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    loading.value = false
  }
}

async function unmatchUser(m) {
  if (!confirm(`Unmatch with ${m.partner.full_name}?`)) return
  try {
    await api.delete(`/matches/${m.id}`)
    matches.value = matches.value.filter((x) => x.id !== m.id)
    toast.info('Unmatched.')
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function likeBack(person) {
  try {
    const { data } = await api.post('/likes', { target_user_id: person.id, action: 'like' })
    if (data.matched) {
      toast.match(`It's a match with ${person.full_name}!`)
      await load()
      router.push({ path: '/app/chat', query: { c: data.match.conversation_id } })
    }
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(load)
</script>

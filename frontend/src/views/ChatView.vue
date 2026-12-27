<template>
  <AppLayout>
    <div class="luvio-card overflow-hidden d-flex" style="height: calc(100vh - 110px); min-height: 520px">
      <!-- Conversations List -->
      <div
        class="border-end flex-column bg-white"
        :class="activeConv ? 'd-none d-md-flex' : 'd-flex w-100'"
        style="width: 310px; flex-shrink: 0"
      >
        <div class="p-3 border-bottom">
          <h5 class="fw-bold mb-2">Messages</h5>
          <input v-model="convSearch" class="form-control form-control-sm luvio-input" placeholder="Search conversations..." />
        </div>
        <div class="flex-grow-1 overflow-auto">
          <div v-if="loadingConvs" class="p-3 d-flex flex-column gap-2">
            <div v-for="n in 3" :key="n" class="skeleton" style="height: 60px"></div>
          </div>
          <div v-else-if="filteredConversations.length === 0" class="p-4 text-center small text-muted">
            <i class="bi bi-chat-heart fs-1 text-gradient d-block mb-2"></i>
            No conversations yet. Match with someone in Discover to start chatting!
          </div>
          <button
            v-for="c in filteredConversations"
            :key="c.id"
            type="button"
            class="btn w-100 text-start p-3 border-0 border-bottom rounded-0 d-flex align-items-center gap-3"
            :class="activeConv?.id === c.id ? 'bg-luvio-soft' : 'bg-white'"
            @click="selectConversation(c)"
          >
            <UserAvatar
              :src="c.partner.primary_photo_url"
              :name="c.partner.full_name"
              :seed="c.partner.id"
              :size="46"
              :online="Boolean(c.partner.is_online)"
            />
            <div class="flex-grow-1 min-w-0">
              <div class="d-flex justify-content-between align-items-center">
                <span class="fw-bold small text-truncate">{{ c.partner.full_name }}</span>
                <span class="text-muted" style="font-size: 0.7rem">{{ formatRelativeTime(c.last_message_at) }}</span>
              </div>
              <div class="d-flex justify-content-between align-items-center gap-1">
                <span class="small text-muted text-truncate">{{ c.last_message_preview || 'Say hello!' }}</span>
                <span v-if="c.unread_count" class="unread-pill">{{ c.unread_count }}</span>
              </div>
            </div>
          </button>
        </div>
      </div>

      <!-- Active Chat Pane -->
      <div class="flex-grow-1 flex-column min-w-0" :class="activeConv ? 'd-flex' : 'd-none d-md-flex'">
        <div v-if="!activeConv" class="flex-grow-1 d-flex flex-column align-items-center justify-content-center text-muted p-4">
          <i class="bi bi-chat-dots display-3 text-gradient mb-3"></i>
          <h5 class="fw-bold text-dark">Pick a conversation</h5>
          <p class="small mb-0">Your private messages stay strictly between mutual matches.</p>
        </div>

        <template v-else>
          <!-- Chat Header -->
          <div class="px-3 py-2 border-bottom bg-white d-flex align-items-center justify-content-between gap-2">
            <div class="d-flex align-items-center gap-2 min-w-0">
              <button class="btn btn-sm btn-light d-md-none" @click="activeConv = null">
                <i class="bi bi-arrow-left"></i>
              </button>
              <UserAvatar
                :src="activeConv.partner.primary_photo_url"
                :name="activeConv.partner.full_name"
                :seed="activeConv.partner.id"
                :size="40"
                :online="Boolean(activeConv.partner.is_online)"
              />
              <div class="min-w-0">
                <div class="fw-bold small text-truncate">{{ activeConv.partner.full_name }}</div>
                <div class="text-muted" style="font-size: 0.74rem">
                  <span v-if="partnerTyping" class="text-primary fw-semibold">typing...</span>
                  <span v-else-if="activeConv.partner.is_online">Online now</span>
                  <span v-else-if="activeConv.partner.last_seen_at">Last seen {{ formatRelativeTime(activeConv.partner.last_seen_at) }}</span>
                  <span v-else>Private match</span>
                </div>
              </div>
            </div>
            <div class="d-flex align-items-center gap-1">
              <button class="btn btn-sm btn-light rounded-circle" title="Search messages" @click="showMsgSearch = !showMsgSearch">
                <i class="bi bi-search"></i>
              </button>
              <button class="btn btn-sm btn-light rounded-circle" title="Audio call" @click="initiateCall('audio')">
                <i class="bi bi-telephone-fill text-primary"></i>
              </button>
              <button class="btn btn-sm btn-light rounded-circle" title="Video call" @click="initiateCall('video')">
                <i class="bi bi-camera-video-fill text-primary"></i>
              </button>
              <button class="btn btn-sm btn-light rounded-circle text-danger" title="Block user" @click="blockPartner">
                <i class="bi bi-slash-circle"></i>
              </button>
            </div>
          </div>

          <div v-if="showMsgSearch" class="px-3 py-2 border-bottom bg-light d-flex gap-2">
            <input v-model="msgSearchQuery" class="form-control form-control-sm luvio-input" placeholder="Search in this chat..." @keyup.enter="fetchMessages" />
            <button class="btn btn-sm btn-luvio" @click="fetchMessages">Find</button>
            <button class="btn btn-sm btn-luvio-outline" @click="msgSearchQuery = ''; showMsgSearch = false; fetchMessages()">Clear</button>
          </div>

          <!-- Messages Feed -->
          <div ref="feedRef" class="flex-grow-1 overflow-auto p-3 d-flex flex-column gap-2" style="background: #fcf9fc">
            <div v-if="messages.length === 0" class="text-center text-muted small my-auto">
              Say hi to {{ activeConv.partner.full_name }}! Break the ice with a shared interest.
            </div>

            <div
              v-for="msg in messages"
              :key="msg.id"
              class="d-flex flex-column"
              :class="msg.sender_id === auth.user?.id ? 'align-items-end' : 'align-items-start'"
            >
              <div class="chat-bubble position-relative" :class="msg.sender_id === auth.user?.id ? 'chat-bubble-mine' : 'chat-bubble-theirs'">
                <div
                  v-if="msg.reply_preview"
                  class="small mb-1 px-2 py-1 rounded-2 opacity-75"
                  :style="msg.sender_id === auth.user?.id ? 'background: rgba(255,255,255,0.2)' : 'background: rgba(128,87,229,0.08)'"
                >
                  <i class="bi bi-reply me-1"></i>{{ msg.reply_preview.content }}
                </div>

                <!-- Attachments -->
                <div v-for="att in msg.attachments" :key="att.id" class="mb-2">
                  <img
                    v-if="att.mime_type.startsWith('image/')"
                    :src="att.file_url"
                    class="rounded-3 img-fluid"
                    style="max-height: 240px; cursor: pointer"
                    :alt="att.file_name"
                  />
                  <video
                    v-else-if="att.mime_type.startsWith('video/')"
                    :src="att.file_url"
                    controls
                    class="rounded-3 w-100"
                    style="max-height: 240px"
                  ></video>
                </div>

                <div :class="{ 'fst-italic opacity-75': msg.is_deleted }">{{ msg.content }}</div>

                <div class="d-flex align-items-center justify-content-end gap-2 mt-1" style="font-size: 0.68rem; opacity: 0.78">
                  <span>{{ formatMessageTime(msg.created_at) }}</span>
                  <i v-if="msg.sender_id === auth.user?.id && isRead(msg)" class="bi bi-check2-all" title="Read"></i>
                  <i v-else-if="msg.sender_id === auth.user?.id" class="bi bi-check2" title="Sent"></i>
                </div>
              </div>

              <!-- Quick message actions -->
              <div v-if="!msg.is_deleted" class="d-flex gap-2 mt-1 px-1" style="font-size: 0.72rem">
                <button class="btn btn-link btn-sm p-0 text-muted text-decoration-none" @click="replyTo = msg">Reply</button>
                <button v-if="msg.sender_id === auth.user?.id" class="btn btn-link btn-sm p-0 text-danger text-decoration-none" @click="deleteMsg(msg)">Delete</button>
                <button v-else class="btn btn-link btn-sm p-0 text-muted text-decoration-none" @click="reportMsg(msg)">Report</button>
              </div>
            </div>
          </div>

          <!-- Composer -->
          <div class="p-3 border-top bg-white">
            <div v-if="replyTo" class="d-flex align-items-center justify-content-between bg-luvio-soft rounded-3 px-3 py-1 mb-2 small">
              <span class="text-truncate">Replying to: {{ replyTo.content }}</span>
              <button class="btn btn-sm p-0 border-0" @click="replyTo = null"><i class="bi bi-x"></i></button>
            </div>
            <div v-if="pendingFile" class="d-flex align-items-center justify-content-between bg-light rounded-3 px-3 py-1 mb-2 small">
              <span class="text-truncate"><i class="bi bi-paperclip me-1"></i>{{ pendingFile.name }}</span>
              <button class="btn btn-sm p-0 border-0" @click="pendingFile = null"><i class="bi bi-x"></i></button>
            </div>
            <div v-if="showEmojis" class="d-flex flex-wrap gap-1 mb-2 p-2 rounded-3 bg-light">
              <button
                v-for="emoji in EMOJIS"
                :key="emoji"
                type="button"
                class="btn btn-sm btn-light p-1 fs-5"
                @click="draft += emoji; showEmojis = false"
              >
                {{ emoji }}
              </button>
            </div>
            <form class="d-flex align-items-center gap-2" @submit.prevent="sendMessage">
              <button type="button" class="btn btn-light rounded-circle" @click="showEmojis = !showEmojis" title="Emojis">
                <i class="bi bi-emoji-smile"></i>
              </button>
              <label class="btn btn-light rounded-circle mb-0" title="Attach image or video" style="cursor: pointer">
                <i class="bi bi-paperclip"></i>
                <input type="file" accept="image/jpeg,image/png,image/webp,video/mp4,video/webm" class="d-none" @change="onFileSelect" />
              </label>
              <input
                v-model="draft"
                class="form-control luvio-input"
                placeholder="Write a message..."
                @input="emitTyping"
              />
              <button type="submit" class="btn btn-luvio rounded-circle p-0" style="width: 44px; height: 44px; flex-shrink: 0" :disabled="sending">
                <i class="bi bi-send-fill"></i>
              </button>
            </form>
          </div>
        </template>
      </div>
    </div>

    <ReportModal
      v-model="reportOpen"
      target-type="message"
      :reported-message-id="reportMessageId"
      :reported-user-id="activeConv?.partner?.id || ''"
    />
  </AppLayout>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ReportModal from '@/components/ReportModal.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useRealtimeStore } from '@/stores/realtime'
import { useToastStore } from '@/stores/toast'
import { apiError, formatMessageTime, formatRelativeTime } from '@/utils/format'

const EMOJIS = ['😊', '❤️', '😂', '🥰', '✨', '🙌', '🔥', '☕', '🎵', '🌟', '👋', '😍', '🙏', '🎉']

const auth = useAuthStore()
const realtime = useRealtimeStore()
const toast = useToastStore()
const route = useRoute()

const loadingConvs = ref(true)
const conversations = ref([])
const convSearch = ref('')
const activeConv = ref(null)
const messages = ref([])
const partnerLastReadAt = ref(null)
const partnerTyping = ref(false)
const draft = ref('')
const replyTo = ref(null)
const pendingFile = ref(null)
const showEmojis = ref(false)
const showMsgSearch = ref(false)
const msgSearchQuery = ref('')
const sending = ref(false)
const feedRef = ref(null)
const reportOpen = ref(false)
const reportMessageId = ref('')

let typingTimeout = null
let lastTypingSent = 0
let unsubs = []

const filteredConversations = computed(() => {
  const q = convSearch.value.trim().toLowerCase()
  if (!q) return conversations.value
  return conversations.value.filter((c) => c.partner.full_name.toLowerCase().includes(q))
})

function scrollBottom() {
  nextTick(() => {
    if (feedRef.value) feedRef.value.scrollTop = feedRef.value.scrollHeight
  })
}

function isRead(msg) {
  if (!partnerLastReadAt.value || !msg.created_at) return false
  return new Date(partnerLastReadAt.value) >= new Date(msg.created_at)
}

async function fetchConversations() {
  loadingConvs.value = true
  try {
    const { data } = await api.get('/conversations')
    conversations.value = data.conversations || []
    const requestedId = route.query.c
    if (requestedId) {
      const target = conversations.value.find((c) => c.id === requestedId)
      if (target) await selectConversation(target)
    }
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    loadingConvs.value = false
  }
}

async function selectConversation(conv) {
  activeConv.value = conv
  conv.unread_count = 0
  partnerTyping.value = false
  replyTo.value = null
  msgSearchQuery.value = ''
  await fetchMessages()
  realtime.refreshCounts()
}

async function fetchMessages() {
  if (!activeConv.value) return
  try {
    const params = msgSearchQuery.value.trim() ? { q: msgSearchQuery.value.trim() } : {}
    const { data } = await api.get(`/conversations/${activeConv.value.id}/messages`, { params })
    messages.value = data.messages || []
    partnerLastReadAt.value = data.partner_last_read_at
    scrollBottom()
  } catch (err) {
    toast.error(apiError(err))
  }
}

function onFileSelect(e) {
  pendingFile.value = e.target.files?.[0] || null
  e.target.value = ''
}

async function sendMessage() {
  if (!activeConv.value || (!draft.value.trim() && !pendingFile.value)) return
  sending.value = true
  try {
    let res
    if (pendingFile.value) {
      const fd = new FormData()
      fd.append('content', draft.value.trim())
      if (replyTo.value) fd.append('reply_to_id', replyTo.value.id)
      fd.append('attachment', pendingFile.value)
      res = await api.post(`/conversations/${activeConv.value.id}/messages`, fd)
    } else {
      res = await api.post(`/conversations/${activeConv.value.id}/messages`, {
        content: draft.value.trim(),
        reply_to_id: replyTo.value?.id || undefined,
      })
    }
    const msg = res.data.message
    if (!messages.value.some((m) => m.id === msg.id)) {
      messages.value.push(msg)
    }
    activeConv.value.last_message_preview = msg.content || `Sent a ${msg.message_type}`
    activeConv.value.last_message_at = msg.created_at
    draft.value = ''
    replyTo.value = null
    pendingFile.value = null
    scrollBottom()
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    sending.value = false
  }
}

function emitTyping() {
  if (!activeConv.value) return
  const now = Date.now()
  if (now - lastTypingSent < 2500) return
  lastTypingSent = now
  api.post(`/conversations/${activeConv.value.id}/typing`, { is_typing: true }).catch(() => {})
}

async function deleteMsg(msg) {
  try {
    const { data } = await api.delete(`/messages/${msg.id}`)
    const idx = messages.value.findIndex((m) => m.id === msg.id)
    if (idx >= 0) messages.value[idx] = data.message
  } catch (err) {
    toast.error(apiError(err))
  }
}

function reportMsg(msg) {
  reportMessageId.value = msg.id
  reportOpen.value = true
}

async function blockPartner() {
  if (!activeConv.value) return
  if (!confirm(`Block ${activeConv.value.partner.full_name}?`)) return
  try {
    await api.post('/safety/blocks', { user_id: activeConv.value.partner.id })
    conversations.value = conversations.value.filter((c) => c.id !== activeConv.value.id)
    activeConv.value = null
    messages.value = []
    toast.info('User blocked.')
  } catch (err) {
    toast.error(apiError(err))
  }
}

async function initiateCall(callType) {
  if (!activeConv.value) return
  try {
    const { data } = await api.post('/calls', {
      conversation_id: activeConv.value.id,
      call_type: callType,
    })
    realtime.activeCall = { ...data.call, peer: activeConv.value.partner }
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(() => {
  fetchConversations()
  unsubs = [
    realtime.on('message', (msg) => {
      const conv = conversations.value.find((c) => c.id === msg.conversation_id)
      if (conv) {
        conv.last_message_preview = msg.content || `Sent a ${msg.message_type}`
        conv.last_message_at = msg.created_at
      }
      if (activeConv.value?.id === msg.conversation_id) {
        if (!messages.value.some((m) => m.id === msg.id)) {
          messages.value.push(msg)
          scrollBottom()
        }
        if (msg.sender_id !== auth.user?.id) {
          api.post(`/conversations/${activeConv.value.id}/read`).catch(() => {})
        }
      } else if (conv && msg.sender_id !== auth.user?.id) {
        conv.unread_count = (conv.unread_count || 0) + 1
      }
    }),
    realtime.on('message_deleted', (ev) => {
      const idx = messages.value.findIndex((m) => m.id === ev.id)
      if (idx >= 0) {
        messages.value[idx] = { ...messages.value[idx], is_deleted: true, content: 'This message was deleted', attachments: [] }
      }
    }),
    realtime.on('typing', (ev) => {
      if (activeConv.value?.id === ev.conversation_id) {
        partnerTyping.value = Boolean(ev.is_typing)
        clearTimeout(typingTimeout)
        typingTimeout = setTimeout(() => (partnerTyping.value = false), 3000)
      }
    }),
    realtime.on('read_receipt', (ev) => {
      if (activeConv.value?.id === ev.conversation_id) {
        partnerLastReadAt.value = ev.read_at
      }
    }),
  ]
})

onBeforeUnmount(() => {
  unsubs.forEach((fn) => fn())
  clearTimeout(typingTimeout)
})
</script>

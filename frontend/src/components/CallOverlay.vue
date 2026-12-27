<template>
  <div
    v-if="visibleCall"
    class="position-fixed inset-0 top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center p-3"
    style="z-index: 1900; background: rgba(24, 18, 38, 0.9); backdrop-filter: blur(10px)"
  >
    <div class="luvio-card-elevated overflow-hidden w-100" style="max-width: 680px; background: #1d172c; color: #fff">
      <!-- Video Stage -->
      <div class="position-relative d-flex align-items-center justify-content-center" style="height: 360px; background: radial-gradient(circle at top, #3b265c, #181226)">
        <video
          v-show="visibleCall.call_type === 'video' && status === 'connected'"
          ref="remoteVideoRef"
          autoplay
          playsinline
          class="w-100 h-100 object-fit-cover"
        ></video>
        <video
          v-show="visibleCall.call_type === 'video' && localStream && !camOff"
          ref="localVideoRef"
          autoplay
          muted
          playsinline
          class="position-absolute rounded-3 shadow border border-white border-opacity-25"
          style="width: 140px; height: 100px; object-fit: cover; bottom: 14px; right: 14px"
        ></video>

        <div v-if="visibleCall.call_type !== 'video' || status !== 'connected'" class="text-center px-4">
          <UserAvatar
            :src="peer?.primary_photo_url"
            :name="peer?.full_name"
            :seed="peer?.id"
            :size="96"
            class="mb-3"
          />
          <h4 class="text-white fw-bold mb-1">{{ peer?.full_name || 'Luvio Call' }}</h4>
          <p class="small text-white-50 mb-2">
            {{ statusLabel }}
            <span v-if="status === 'connected'"> · {{ formattedDuration }}</span>
          </p>
          <span
            v-if="!turnConfigured"
            class="badge rounded-pill bg-warning text-dark fw-normal px-3 py-1"
            style="font-size: 0.72rem"
          >
            <i class="bi bi-info-circle me-1"></i>STUN only — configure TURN for cross-network calls
          </span>
        </div>
      </div>

      <!-- Controls -->
      <div class="p-4 d-flex flex-column align-items-center gap-3">
        <div v-if="isIncoming && status === 'ringing'" class="d-flex gap-3">
          <button class="btn btn-danger rounded-pill px-4 py-2" @click="rejectCall">
            <i class="bi bi-telephone-x-fill me-2"></i>Reject
          </button>
          <button class="btn btn-success rounded-pill px-4 py-2" @click="acceptCall">
            <i class="bi bi-telephone-fill me-2"></i>Accept {{ visibleCall.call_type === 'video' ? 'Video' : 'Audio' }}
          </button>
        </div>

        <div v-else class="d-flex align-items-center gap-3">
          <button
            class="btn-icon-circle"
            :class="muted ? 'bg-danger text-white' : 'bg-white bg-opacity-10 text-white'"
            @click="toggleMute"
            :title="muted ? 'Unmute microphone' : 'Mute microphone'"
          >
            <i :class="muted ? 'bi bi-mic-mute-fill' : 'bi bi-mic-fill'"></i>
          </button>

          <button
            v-if="visibleCall.call_type === 'video'"
            class="btn-icon-circle"
            :class="camOff ? 'bg-danger text-white' : 'bg-white bg-opacity-10 text-white'"
            @click="toggleCamera"
            :title="camOff ? 'Enable camera' : 'Disable camera'"
          >
            <i :class="camOff ? 'bi bi-camera-video-off-fill' : 'bi bi-camera-video-fill'"></i>
          </button>

          <button class="btn-icon-circle bg-danger text-white" @click="endCall" title="End call">
            <i class="bi bi-telephone-x-fill"></i>
          </button>
        </div>

        <div v-if="mediaError" class="small text-warning text-center">
          {{ mediaError }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import api from '@/services/api'
import { useAuthStore } from '@/stores/auth'
import { useRealtimeStore } from '@/stores/realtime'
import { useToastStore } from '@/stores/toast'
import UserAvatar from './UserAvatar.vue'

const auth = useAuthStore()
const realtime = useRealtimeStore()
const toast = useToastStore()

const remoteVideoRef = ref(null)
const localVideoRef = ref(null)
const status = ref('idle')
const muted = ref(false)
const camOff = ref(false)
const durationSec = ref(0)
const turnConfigured = ref(false)
const mediaError = ref('')

let pc = null
let localStream = null
let timer = null
let unsubSignal = null
let unsubStatus = null

const visibleCall = computed(() => realtime.activeCall || realtime.incomingCall)
const isIncoming = computed(() => Boolean(realtime.incomingCall && !realtime.activeCall))
const peer = computed(() => {
  const c = visibleCall.value
  if (!c) return null
  if (c.caller && c.caller_id !== auth.user?.id) return c.caller
  return c.peer || { id: c.callee_id, full_name: 'Match' }
})

const statusLabel = computed(() => {
  if (status.value === 'ringing') return isIncoming.value ? 'Incoming call...' : 'Calling...'
  if (status.value === 'connecting') return 'Connecting WebRTC peer...'
  if (status.value === 'connected') return 'Connected'
  return 'Call ended'
})

const formattedDuration = computed(() => {
  const m = String(Math.floor(durationSec.value / 60)).padStart(2, '0')
  const s = String(durationSec.value % 60).padStart(2, '0')
  return `${m}:${s}`
})

function startTimer() {
  stopTimer()
  durationSec.value = 0
  timer = setInterval(() => (durationSec.value += 1), 1000)
}

function stopTimer() {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

async function setupPeerConnection(callObj) {
  const { data } = await api.get('/calls/config')
  turnConfigured.value = Boolean(data.turn_configured)
  pc = new RTCPeerConnection({ iceServers: data.ice_servers })

  pc.onicecandidate = (e) => {
    if (e.candidate) {
      api.post(`/calls/${callObj.id}/signal`, { type: 'ice-candidate', payload: e.candidate }).catch(() => {})
    }
  }
  pc.ontrack = (e) => {
    if (remoteVideoRef.value && e.streams[0]) {
      remoteVideoRef.value.srcObject = e.streams[0]
    }
  }
  pc.onconnectionstatechange = () => {
    if (pc.connectionState === 'connected') {
      status.value = 'connected'
      startTimer()
    } else if (['failed', 'disconnected', 'closed'].includes(pc.connectionState)) {
      if (status.value === 'connected') cleanup()
    }
  }

  try {
    localStream = await navigator.mediaDevices.getUserMedia({
      audio: true,
      video: callObj.call_type === 'video',
    })
    localStream.getTracks().forEach((track) => pc.addTrack(track, localStream))
    if (localVideoRef.value) localVideoRef.value.srcObject = localStream
  } catch {
    mediaError.value = 'Camera/microphone permission unavailable in this browser. Signaling still runs.'
  }
}

async function startOutgoing(callObj) {
  status.value = 'ringing'
  mediaError.value = ''
  await setupPeerConnection(callObj)
  const offer = await pc.createOffer()
  await pc.setLocalDescription(offer)
  await api.post(`/calls/${callObj.id}/signal`, { type: 'offer', payload: offer })
}

async function acceptCall() {
  const callObj = realtime.incomingCall
  if (!callObj) return
  realtime.activeCall = callObj
  realtime.incomingCall = null
  status.value = 'connecting'
  mediaError.value = ''
  await setupPeerConnection(callObj)
  await api.put(`/calls/${callObj.id}/status`, { status: 'accepted' })
}

async function rejectCall() {
  const callObj = realtime.incomingCall
  if (callObj) {
    await api.put(`/calls/${callObj.id}/status`, { status: 'rejected' }).catch(() => {})
  }
  cleanup()
}

async function endCall() {
  const callObj = visibleCall.value
  if (callObj) {
    await api.put(`/calls/${callObj.id}/status`, { status: 'ended' }).catch(() => {})
  }
  cleanup()
}

function toggleMute() {
  muted.value = !muted.value
  if (localStream) {
    localStream.getAudioTracks().forEach((t) => (t.enabled = !muted.value))
  }
}

function toggleCamera() {
  camOff.value = !camOff.value
  if (localStream) {
    localStream.getVideoTracks().forEach((t) => (t.enabled = !camOff.value))
  }
}

function cleanup() {
  stopTimer()
  if (pc) {
    pc.close()
    pc = null
  }
  if (localStream) {
    localStream.getTracks().forEach((t) => t.stop())
    localStream = null
  }
  realtime.activeCall = null
  realtime.incomingCall = null
  status.value = 'idle'
  muted.value = false
  camOff.value = false
  mediaError.value = ''
}

watch(
  () => realtime.activeCall,
  (val, oldVal) => {
    if (val && !oldVal && val.caller_id === auth.user?.id) {
      startOutgoing(val).catch(() => toast.error('Could not initialize WebRTC call.'))
    }
  }
)

watch(
  () => realtime.incomingCall,
  (val) => {
    if (val) {
      status.value = 'ringing'
    }
  }
)

onMounted(() => {
  unsubSignal = realtime.on('call_signal', async (sig) => {
    const cur = visibleCall.value
    if (!cur || sig.call_id !== cur.id || !pc) return
    try {
      if (sig.type === 'offer') {
        await pc.setRemoteDescription(new RTCSessionDescription(sig.payload))
        const answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)
        await api.post(`/calls/${cur.id}/signal`, { type: 'answer', payload: answer })
      } else if (sig.type === 'answer') {
        await pc.setRemoteDescription(new RTCSessionDescription(sig.payload))
        status.value = 'connected'
        startTimer()
      } else if (sig.type === 'ice-candidate' && sig.payload) {
        await pc.addIceCandidate(new RTCIceCandidate(sig.payload))
      }
    } catch {
      // Ignore stale ICE candidates
    }
  })

  unsubStatus = realtime.on('call_status', (st) => {
    const cur = visibleCall.value
    if (!cur || st.id !== cur.id) return
    if (st.status === 'accepted') {
      status.value = 'connecting'
    } else if (['rejected', 'ended', 'missed', 'failed'].includes(st.status)) {
      toast.info(`Call ${st.status}.`)
      cleanup()
    }
  })
})

onBeforeUnmount(() => {
  unsubSignal?.()
  unsubStatus?.()
  cleanup()
})
</script>

<template>
  <router-view />
  <ToastContainer />
</template>

<script setup>
import { onBeforeUnmount, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import ToastContainer from '@/components/ToastContainer.vue'
import { useRealtimeStore } from '@/stores/realtime'

const router = useRouter()
const realtime = useRealtimeStore()

function handleUnauthorized() {
  realtime.disconnect()
  router.push('/login')
}

onMounted(() => {
  window.addEventListener('luvio:unauthorized', handleUnauthorized)
})

onBeforeUnmount(() => {
  window.removeEventListener('luvio:unauthorized', handleUnauthorized)
})
</script>

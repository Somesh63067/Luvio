<template>
  <div
    class="position-fixed top-0 end-0 p-3 d-flex flex-column gap-2"
    style="z-index: 2000; max-width: 360px; pointer-events: none"
  >
    <transition-group name="toast-slide">
      <div
        v-for="t in toast.toasts"
        :key="t.id"
        class="d-flex align-items-start gap-2 rounded-4 px-3 py-2 shadow-lg"
        :class="toastClass(t.type)"
        style="pointer-events: auto; border: 1px solid rgba(255,255,255,0.25)"
        role="alert"
      >
        <i :class="toastIcon(t.type)" class="fs-5 mt-1"></i>
        <div class="flex-grow-1 small fw-medium lh-sm py-1">{{ t.message }}</div>
        <button
          type="button"
          class="btn btn-sm border-0 p-0 opacity-75"
          :class="t.type === 'match' ? 'text-white' : 'text-dark'"
          @click="toast.remove(t.id)"
          aria-label="Close notification"
        >
          <i class="bi bi-x-lg"></i>
        </button>
      </div>
    </transition-group>
  </div>
</template>

<script setup>
import { useToastStore } from '@/stores/toast'

const toast = useToastStore()

function toastClass(type) {
  if (type === 'match') return 'bg-luvio-gradient text-white'
  if (type === 'success') return 'bg-white text-dark border-start border-4 border-success'
  if (type === 'error') return 'bg-white text-dark border-start border-4 border-danger'
  return 'bg-white text-dark border-start border-4 border-primary'
}

function toastIcon(type) {
  if (type === 'match') return 'bi bi-heart-fill text-white'
  if (type === 'success') return 'bi bi-check-circle-fill text-success'
  if (type === 'error') return 'bi bi-exclamation-triangle-fill text-danger'
  return 'bi bi-info-circle-fill text-primary'
}
</script>

<style scoped>
.toast-slide-enter-active,
.toast-slide-leave-active {
  transition: all 0.25s ease;
}
.toast-slide-enter-from,
.toast-slide-leave-to {
  opacity: 0;
  transform: translateX(24px);
}
</style>

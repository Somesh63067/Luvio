<template>
  <span class="d-inline-flex align-items-center gap-2 text-decoration-none user-select-none">
    <svg
      :width="size"
      :height="size"
      viewBox="0 0 64 64"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <linearGradient :id="gradId" x1="6" y1="6" x2="58" y2="58" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FF4D8D" />
          <stop offset="100%" stop-color="#8057E5" />
        </linearGradient>
      </defs>
      <rect width="64" height="64" rx="18" :fill="light ? '#FFFFFF' : `url(#${gradId})`" />
      <path
        d="M32 47.5C32 47.5 14 36.2 14 23.6C14 17.8 18.7 13.5 24 13.5C27.5 13.5 30.6 15.4 32 18.3C33.4 15.4 36.5 13.5 40 13.5C45.3 13.5 50 17.8 50 23.6C50 36.2 32 47.5 32 47.5Z"
        :fill="light ? `url(#${gradId})` : '#FFFFFF'"
      />
      <circle cx="25.5" cy="24.5" r="2.7" :fill="light ? '#FFFFFF' : '#FF4D8D'" />
      <circle cx="38.5" cy="24.5" r="2.7" :fill="light ? '#FFFFFF' : '#8057E5'" />
      <path
        d="M28 24.5H36"
        :stroke="light ? '#FFFFFF' : `url(#${gradId})`"
        stroke-width="2.2"
        stroke-linecap="round"
      />
    </svg>
    <span
      v-if="showText"
      class="font-display fw-bold"
      :class="light ? 'text-white' : 'text-gradient'"
      :style="{ fontSize: textSize + 'px', lineHeight: 1 }"
    >
      Luvio
    </span>
  </span>
</template>

<script setup>
import { computed } from 'vue'

defineProps({
  size: { type: Number, default: 36 },
  textSize: { type: Number, default: 22 },
  showText: { type: Boolean, default: true },
  light: { type: Boolean, default: false },
})

const gradId = computed(() => `luvio-g-${Math.random().toString(36).slice(2, 8)}`)
</script>

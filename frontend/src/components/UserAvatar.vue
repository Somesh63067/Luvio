<template>
  <div class="position-relative d-inline-flex flex-shrink-0" :style="{ width: size + 'px', height: size + 'px' }">
    <img
      v-if="src"
      :src="src"
      :alt="name || 'User avatar'"
      class="avatar-circle w-100 h-100"
      loading="lazy"
    />
    <div
      v-else
      class="avatar-circle w-100 h-100"
      :style="{ background: avatarGradient(seed || name), fontSize: Math.max(12, Math.floor(size * 0.38)) + 'px' }"
    >
      {{ initials(name) }}
    </div>
    <span
      v-if="online"
      class="online-dot position-absolute"
      style="bottom: 1px; right: 1px"
      title="Online now"
    ></span>
  </div>
</template>

<script setup>
import { avatarGradient, initials } from '@/utils/format'

defineProps({
  src: { type: String, default: '' },
  name: { type: String, default: '' },
  seed: { type: String, default: '' },
  size: { type: Number, default: 44 },
  online: { type: Boolean, default: false },
})
</script>

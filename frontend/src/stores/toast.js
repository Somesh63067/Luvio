import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useToastStore = defineStore('toast', () => {
  const toasts = ref([])
  let nextId = 1

  function show(message, type = 'info', duration = 3800) {
    const id = nextId++
    toasts.value.push({ id, message, type })
    if (duration > 0) {
      setTimeout(() => remove(id), duration)
    }
    return id
  }

  function remove(id) {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  const success = (msg) => show(msg, 'success')
  const error = (msg) => show(msg, 'error', 5000)
  const info = (msg) => show(msg, 'info')
  const match = (msg) => show(msg, 'match', 6000)

  return { toasts, show, remove, success, error, info, match }
})

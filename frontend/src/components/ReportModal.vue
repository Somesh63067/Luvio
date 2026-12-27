<template>
  <div v-if="modelValue" class="modal d-block" tabindex="-1" style="background: rgba(37, 32, 51, 0.55)">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0 rounded-4 shadow-lg">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title fw-bold">
            <i class="bi bi-flag-fill text-danger me-2"></i>Report {{ targetType }}
          </h5>
          <button type="button" class="btn-close" @click="close"></button>
        </div>
        <form @submit.prevent="submitReport">
          <div class="modal-body">
            <p class="text-muted small mb-3">
              Help keep Luvio safe. Reports are confidential and reviewed by our moderation team.
            </p>
            <div class="mb-3">
              <label class="form-label fw-semibold small">Reason</label>
              <select v-model="reason" class="form-select luvio-input" required>
                <option value="" disabled>Select a reason...</option>
                <option value="Harassment or hate speech">Harassment or hate speech</option>
                <option value="Inappropriate or explicit content">Inappropriate or explicit content</option>
                <option value="Spam or scam">Spam or scam</option>
                <option value="Fake profile or impersonation">Fake profile or impersonation</option>
                <option value="Underage user concern">Underage user concern</option>
                <option value="Other safety concern">Other safety concern</option>
              </select>
            </div>
            <div class="mb-2">
              <label class="form-label fw-semibold small">Additional details (optional)</label>
              <textarea
                v-model="details"
                class="form-control luvio-input"
                rows="3"
                maxlength="1500"
                placeholder="Share any helpful context for our team..."
              ></textarea>
            </div>
          </div>
          <div class="modal-footer border-0 pt-0">
            <button type="button" class="btn btn-luvio-outline" @click="close">Cancel</button>
            <button type="submit" class="btn btn-danger rounded-pill px-4" :disabled="submitting">
              <span v-if="submitting" class="spinner-border spinner-border-sm me-1"></span>
              Submit Report
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const props = defineProps({
  modelValue: Boolean,
  targetType: { type: String, default: 'user' },
  reportedUserId: { type: String, default: '' },
  reportedMessageId: { type: String, default: '' },
  reportedPhotoId: { type: String, default: '' },
})
const emit = defineEmits(['update:modelValue', 'submitted'])
const toast = useToastStore()

const reason = ref('')
const details = ref('')
const submitting = ref(false)

function close() {
  emit('update:modelValue', false)
  reason.value = ''
  details.value = ''
}

async function submitReport() {
  if (!reason.value) return
  submitting.value = true
  try {
    await api.post('/safety/reports', {
      target_type: props.targetType,
      reason: reason.value,
      details: details.value,
      reported_user_id: props.reportedUserId || undefined,
      reported_message_id: props.reportedMessageId || undefined,
      reported_photo_id: props.reportedPhotoId || undefined,
    })
    toast.success('Report submitted. Thank you for keeping Luvio safe.')
    emit('submitted')
    close()
  } catch (err) {
    toast.error(apiError(err))
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <AppLayout>
    <div class="container-fluid px-0" style="max-width: 1060px">
      <div class="text-center mb-4">
        <span class="luvio-chip mb-2 fw-semibold" style="color: var(--luvio-purple)">
          <i class="bi bi-gem"></i> Membership Plans
        </span>
        <h2 class="fw-bold mb-2">Choose Your Luvio Experience</h2>
        <p class="text-muted small mb-2">Current plan: <strong class="text-uppercase">{{ currentPlan }}</strong></p>
      </div>

      <div v-if="paymentMode !== 'live'" class="alert alert-warning rounded-4 small mb-4">
        <i class="bi bi-exclamation-triangle-fill me-2"></i>
        <strong>TEST MODE:</strong> {{ notice }}
      </div>

      <div class="row g-4">
        <div v-for="plan in plans" :key="plan.id" class="col-md-4">
          <div
            class="luvio-card-elevated p-4 h-100 d-flex flex-column position-relative"
            :style="plan.id === 'plus' ? 'border: 2px solid var(--luvio-pink)' : ''"
          >
            <span v-if="plan.badge" class="badge rounded-pill bg-luvio-gradient position-absolute top-0 end-0 m-3">
              {{ plan.badge }}
            </span>
            <h4 class="fw-bold mb-1">{{ plan.name }}</h4>
            <div class="display-6 fw-bold mb-3">
              ${{ plan.price_monthly_usd }}
              <span class="fs-6 fw-normal text-muted">/mo</span>
            </div>
            <ul class="list-unstyled small d-flex flex-column gap-2 flex-grow-1 mb-4">
              <li v-for="feat in plan.features" :key="feat">
                <i class="bi bi-check-circle-fill text-success me-2"></i>{{ feat }}
              </li>
            </ul>
            <button
              class="btn w-100"
              :class="plan.id === currentPlan ? 'btn-luvio-outline' : 'btn-luvio'"
              :disabled="plan.id === currentPlan"
              @click="selectPlan(plan.id)"
            >
              {{ plan.id === currentPlan ? 'Current Plan' : plan.id === 'free' ? 'Switch to Free' : 'Upgrade (Test Mode)' }}
            </button>
          </div>
        </div>
      </div>

      <div v-if="['plus', 'premium'].includes(currentPlan)" class="luvio-card p-4 mt-4 d-flex justify-content-between align-items-center">
        <div>
          <h6 class="fw-bold mb-1">Profile Boost</h6>
          <p class="small text-muted mb-0">Feature your profile higher in Discover for 1 hour.</p>
        </div>
        <button class="btn btn-luvio btn-sm px-4" @click="boostProfile">Boost Now</button>
      </div>
    </div>
  </AppLayout>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AppLayout from '@/layouts/AppLayout.vue'
import api from '@/services/api'
import { useToastStore } from '@/stores/toast'
import { apiError } from '@/utils/format'

const toast = useToastStore()
const plans = ref([])
const currentPlan = ref('free')
const paymentMode = ref('test')
const notice = ref('')

async function load() {
  const [pRes, mRes] = await Promise.all([api.get('/subscriptions/plans'), api.get('/subscriptions/me')])
  plans.value = pRes.data.plans || []
  paymentMode.value = pRes.data.payment_mode
  notice.value = pRes.data.notice
  currentPlan.value = mRes.data.plan || 'free'
}

async function selectPlan(planId) {
  try {
    const { data } = await api.post('/subscriptions/checkout', { plan: planId })
    toast.success(data.message)
    currentPlan.value = planId
  } catch (err) {
    toast.info(apiError(err))
  }
}

async function boostProfile() {
  try {
    const { data } = await api.post('/subscriptions/boost')
    toast.success(data.message)
  } catch (err) {
    toast.error(apiError(err))
  }
}

onMounted(load)
</script>

<template>
  <PublicLayout>
    <div class="container py-5" style="max-width: 820px">
      <div class="luvio-card-elevated p-4 p-md-5">
        <div class="d-flex flex-wrap gap-2 mb-4">
          <router-link to="/legal/guidelines" class="btn btn-sm" :class="doc === 'guidelines' ? 'btn-luvio' : 'btn-luvio-outline'">Community Guidelines</router-link>
          <router-link to="/legal/terms" class="btn btn-sm" :class="doc === 'terms' ? 'btn-luvio' : 'btn-luvio-outline'">Terms &amp; Conditions</router-link>
          <router-link to="/legal/privacy" class="btn btn-sm" :class="doc === 'privacy' ? 'btn-luvio' : 'btn-luvio-outline'">Privacy Policy</router-link>
        </div>

        <template v-if="doc === 'guidelines'">
          <h2 class="fw-bold mb-3">Community Guidelines</h2>
          <p class="text-muted">Luvio is built on respect, authenticity, and consent.</p>
          <ul class="d-flex flex-column gap-2 text-muted">
            <li><strong>Adults only (18+):</strong> Misrepresenting your age is strictly prohibited and results in immediate removal.</li>
            <li><strong>Be genuine:</strong> Use accurate photos and represent yourself honestly.</li>
            <li><strong>Respect boundaries:</strong> Harassment, hate speech, threats, or unwanted explicit content are not tolerated.</li>
            <li><strong>Protect your privacy:</strong> Never share financial details, passwords, or exact home addresses with strangers.</li>
            <li><strong>Report concerns:</strong> Use in-app block and report buttons on any profile, message, or photo.</li>
          </ul>
        </template>

        <template v-else-if="doc === 'terms'">
          <h2 class="fw-bold mb-3">Terms &amp; Conditions</h2>
          <p class="text-muted">By creating an account on Luvio, you confirm that you are at least 18 years old and agree to follow our Community Guidelines.</p>
          <ul class="d-flex flex-column gap-2 text-muted">
            <li>Accounts found violating safety rules may be suspended or banned by moderation.</li>
            <li>Paid memberships are strictly in test mode until a live payment processor is configured.</li>
            <li>You retain ownership of photos you upload while granting Luvio permission to display them according to your visibility settings.</li>
            <li>You may delete your account at any time from Safety &amp; Settings.</li>
          </ul>
        </template>

        <template v-else>
          <h2 class="fw-bold mb-3">Privacy Policy</h2>
          <p class="text-muted">We collect only the information needed to help you build safe, meaningful connections.</p>
          <ul class="d-flex flex-column gap-2 text-muted">
            <li><strong>Exact locations are never exposed:</strong> Only city, state, and country appear publicly.</li>
            <li><strong>Private messaging:</strong> Conversations are strictly restricted to active mutual matches and enforced server-side and with Row Level Security in Supabase.</li>
            <li><strong>Passwords:</strong> Never stored in plain text (hashed with Werkzeug scrypt locally or managed by Supabase Auth).</li>
            <li><strong>Your controls:</strong> Hide your profile, toggle online/last-seen status, block users, or permanently delete your account at any time.</li>
          </ul>
        </template>
      </div>
    </div>
  </PublicLayout>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import PublicLayout from '@/layouts/PublicLayout.vue'

const route = useRoute()
const doc = computed(() => route.params.doc || 'guidelines')
</script>

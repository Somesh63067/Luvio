<template>
  <div class="d-flex flex-column min-vh-100">
    <nav class="navbar navbar-expand-lg glass-nav sticky-top py-3">
      <div class="container">
        <router-link class="navbar-brand" to="/">
          <LuvioLogo :size="36" :text-size="22" />
        </router-link>

        <button
          class="navbar-toggler border-0 shadow-none"
          type="button"
          @click="navOpen = !navOpen"
          aria-label="Toggle navigation"
        >
          <i class="bi bi-list fs-2 text-dark"></i>
        </button>

        <div class="collapse navbar-collapse" :class="{ show: navOpen }">
          <ul class="navbar-nav mx-auto gap-lg-3 mt-3 mt-lg-0">
            <li class="nav-item"><a class="nav-link fw-medium" href="/#home" @click="navOpen = false">Home</a></li>
            <li class="nav-item"><a class="nav-link fw-medium" href="/#discover" @click="navOpen = false">Discover</a></li>
            <li class="nav-item"><a class="nav-link fw-medium" href="/#how-it-works" @click="navOpen = false">How It Works</a></li>
            <li class="nav-item"><a class="nav-link fw-medium" href="/#safety" @click="navOpen = false">Safety</a></li>
            <li class="nav-item"><a class="nav-link fw-medium" href="/#about" @click="navOpen = false">About</a></li>
          </ul>
          <div class="d-flex align-items-center gap-2 mt-3 mt-lg-0">
            <template v-if="auth.isAuthenticated">
              <router-link to="/app/discover" class="btn btn-luvio">Open Luvio</router-link>
            </template>
            <template v-else>
              <router-link to="/login" class="btn btn-luvio-outline py-2 px-4">Login</router-link>
              <router-link to="/register" class="btn btn-luvio py-2 px-4">Join Luvio</router-link>
            </template>
          </div>
        </div>
      </div>
    </nav>

    <main class="flex-grow-1">
      <slot />
    </main>

    <footer class="bg-white border-top py-5 mt-5">
      <div class="container">
        <div class="row g-4">
          <div class="col-lg-4">
            <LuvioLogo :size="34" :text-size="20" class="mb-3" />
            <p class="text-muted small mb-2">Meet. Connect. Feel.</p>
            <p class="text-muted small">
              A modern platform for adults (18+) to discover genuine friendships, compatible relationships, and meaningful conversations.
            </p>
          </div>
          <div class="col-6 col-lg-2">
            <h6 class="fw-bold mb-3">Platform</h6>
            <ul class="list-unstyled small d-flex flex-column gap-2">
              <li><a href="/#how-it-works" class="text-muted">How It Works</a></li>
              <li><a href="/#discover" class="text-muted">Discover People</a></li>
              <li><a href="/#safety" class="text-muted">Safety & Privacy</a></li>
              <li><router-link to="/app/premium" class="text-muted">Memberships</router-link></li>
            </ul>
          </div>
          <div class="col-6 col-lg-3">
            <h6 class="fw-bold mb-3">Legal & Safety</h6>
            <ul class="list-unstyled small d-flex flex-column gap-2">
              <li><router-link to="/legal/guidelines" class="text-muted">Community Guidelines</router-link></li>
              <li><router-link to="/legal/terms" class="text-muted">Terms & Conditions</router-link></li>
              <li><router-link to="/legal/privacy" class="text-muted">Privacy Policy</router-link></li>
            </ul>
          </div>
          <div class="col-lg-3">
            <h6 class="fw-bold mb-3">System Status</h6>
            <div class="p-3 rounded-4 bg-luvio-soft small">
              <div class="fw-semibold text-dark mb-1">
                <i class="bi bi-database-check me-1 text-success"></i>
                {{ auth.serverHealth?.mode === 'supabase' ? 'Supabase Cloud Mode' : 'Local Dev DB Mode' }}
              </div>
              <div class="text-muted" style="font-size: 0.78rem">
                Payments: {{ auth.serverHealth?.features?.payment_mode === 'live' ? 'Live' : 'Test mode only' }} · 18+ Adults Only
              </div>
            </div>
          </div>
        </div>
        <hr class="my-4 opacity-10" />
        <div class="d-flex flex-wrap justify-content-between align-items-center small text-muted gap-2">
          <span>© {{ new Date().getFullYear() }} Luvio. Built for genuine human connection.</span>
          <span>Meet. Connect. Feel.</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import LuvioLogo from '@/components/LuvioLogo.vue'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const navOpen = ref(false)
</script>
